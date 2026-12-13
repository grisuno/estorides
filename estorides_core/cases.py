"""
estorides_core.cases
====================
Run persistence — every intelligence query becomes a "case" that
survives across sessions.

Why a separate module:
  The orchestrator already writes a JSONL dataset line per run, but
  that format is append-only and has no indexes. We need cheap
  lookups by query, by entity, by date range, and a way to
  reconstruct a previous case (observations + entities + graph +
  analysis) without grepping a file.

Schema:

  cases         (id, query, query_type, created_at, status, notes,
                source_count, obs_count, entity_count, mitre_json,
                analysis_json, kg_path)
  observations  (id, case_id, source, category, parser, parsed_json,
                raw_text, meta_json, ontology_json, mitre_json)
  case_entities (case_id, type, value, source, confidence, sources_json)

`cases` is the parent; observations and case_entities have FK to it
via ON DELETE CASCADE so dropping a case cleans up.

Public surface:

    store = CaseStore()
    case_id = store.create_case(query, query_type)
    store.add_observation(case_id, observation)
    store.add_entities(case_id, entities)
    store.finalise(case_id, analysis, kg_path, status="ok")
    case = store.get_case(case_id)
    rows = store.search_cases(query_substring, limit=20)
"""
from __future__ import annotations

import json
import logging
import sqlite3
import time
import uuid
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from .case_crypto import decrypt_text, encrypt_text
from .config import DATA_DIR
from .sqlite_store import SqliteStore

log = logging.getLogger("estorides.cases")

# DB lives next to the cache: data/estorides_cases.sqlite.
DB_PATH: Path = Path(
    __import__("os").environ.get(
        "ESTORIDES_CASES_DB", str(DATA_DIR / "estorides_cases.sqlite")
    )
)


# ---------------------------------------------------------------------------
# DDL
# ---------------------------------------------------------------------------
_DDL: list[str] = [
    """CREATE TABLE IF NOT EXISTS cases (
        id              TEXT PRIMARY KEY,
        query           TEXT NOT NULL,
        query_type      TEXT,
        created_at      REAL NOT NULL,
        finalised_at    REAL,
        status          TEXT NOT NULL DEFAULT 'pending',
        notes           TEXT,
        source_count    INTEGER DEFAULT 0,
        obs_count       INTEGER DEFAULT 0,
        entity_count    INTEGER DEFAULT 0,
        mitre_json      TEXT,
        analysis_json   TEXT,
        kg_path         TEXT
    )""",
    "CREATE INDEX IF NOT EXISTS idx_cases_created ON cases(created_at DESC)",
    "CREATE INDEX IF NOT EXISTS idx_cases_query ON cases(query)",
    "CREATE INDEX IF NOT EXISTS idx_cases_qtype ON cases(query_type)",
    """CREATE TABLE IF NOT EXISTS observations (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        case_id         TEXT NOT NULL,
        source          TEXT NOT NULL,
        category        TEXT,
        parser          TEXT,
        parsed_json     TEXT,
        raw_excerpt     TEXT,
        meta_json       TEXT,
        ontology_json   TEXT,
        mitre_json      TEXT,
        FOREIGN KEY(case_id) REFERENCES cases(id) ON DELETE CASCADE
    )""",
    "CREATE INDEX IF NOT EXISTS idx_obs_case ON observations(case_id)",
    "CREATE INDEX IF NOT EXISTS idx_obs_source ON observations(source)",
    """CREATE TABLE IF NOT EXISTS case_entities (
        case_id         TEXT NOT NULL,
        type            TEXT NOT NULL,
        value           TEXT NOT NULL,
        source          TEXT,
        confidence      REAL DEFAULT 1.0,
        sources_json    TEXT,
        PRIMARY KEY(case_id, type, value),
        FOREIGN KEY(case_id) REFERENCES cases(id) ON DELETE CASCADE
    )""",
    "CREATE INDEX IF NOT EXISTS idx_ent_value ON case_entities(value)",
    "CREATE INDEX IF NOT EXISTS idx_ent_type_value ON case_entities(type, value)",
]


class CaseStore(SqliteStore):
    """Thread-safe SQLite-backed case repository.

    SQLite is plenty for OSINT-sized workloads (a few thousand cases
    per operator per month) and avoids a separate service. The
    underlying file is shared with the cache if you point both env
    vars at the same path; otherwise we live in `estorides_cases.sqlite`
    next to it."""

    _DDL = _DDL
    _DEFAULT_PATH = DB_PATH

    _FTS_DDL = (
        "CREATE VIRTUAL TABLE IF NOT EXISTS observations_fts USING fts5("
        "source, parsed_json, raw_excerpt, content='observations', "
        "content_rowid='id')",
        "CREATE TRIGGER IF NOT EXISTS observations_ai AFTER INSERT ON observations BEGIN "
        "INSERT INTO observations_fts(rowid, source, parsed_json, raw_excerpt) "
        "VALUES (new.id, new.source, new.parsed_json, new.raw_excerpt); END",
        "CREATE TRIGGER IF NOT EXISTS observations_ad AFTER DELETE ON observations BEGIN "
        "INSERT INTO observations_fts(observations_fts, rowid, source, parsed_json, raw_excerpt) "
        "VALUES ('delete', old.id, old.source, old.parsed_json, old.raw_excerpt); END",
    )

    def _init_schema(self) -> None:
        """Create base tables then best effort FTS index."""
        super()._init_schema()
        try:
            with self._lock:
                for stmt in self._FTS_DDL:
                    self._conn.execute(stmt)
            self._fts = True
        except Exception:
            self._fts = False

    def fts_available(self) -> bool:
        """True when the FTS5 index exists and answers queries."""
        return bool(getattr(self, "_fts", False))

    def search_observations_fts(self, query: str, limit: int = 20) -> list[dict[str, object]]:
        """Full text search over observations ordered by rank."""
        text = (query or "").strip()
        if not text or not self.fts_available():
            return []
        try:
            with self._lock:
                rows = self._conn.execute(
                    "SELECT o.id, o.case_id, o.source, "
                    "snippet(observations_fts, 2, '', '', '...', 24) "
                    "FROM observations_fts f JOIN observations o ON o.id = f.rowid "
                    "WHERE observations_fts MATCH ? ORDER BY rank LIMIT ?",
                    (text, max(int(limit), 1)),
                ).fetchall()
        except Exception:
            return []
        out: list[dict[str, object]] = []
        for r in rows:
            out.append({"id": r[0], "case_id": r[1], "source": r[2], "snippet": str(r[3] or "")})
        return out

    # ----------------------------------------------------------- write API
    def create_case(
        self,
        query: str,
        query_type: str = "",
        notes: str = "",
    ) -> str:
        """Open a new case and return its id (8-char slug)."""
        case_id = uuid.uuid4().hex[:8]
        with self._tx() as c:
            c.execute(
                "INSERT INTO cases(id, query, query_type, created_at, status, notes) "
                "VALUES (?, ?, ?, ?, 'pending', ?)",
                (case_id, query, query_type, time.time(), encrypt_text(notes)),
            )
        return case_id

    def add_observation(self, case_id: str, observation: dict[str, Any]) -> None:
        """Persist a single observation row.

        The full parsed/raw payload is JSON-encoded so we can
        reconstruct the run later without re-running the source."""
        parsed = observation.get("parsed")
        raw = observation.get("raw")
        # Truncate raw to keep the DB lean; the parsed view is the
        # useful shape and the raw is just for forensics.
        raw_excerpt: str | None = None
        if raw is not None:
            try:
                raw_excerpt = json.dumps(raw, ensure_ascii=False, default=str)[:4000]
            except (TypeError, ValueError):
                raw_excerpt = str(raw)[:4000]
        with self._tx() as c:
            c.execute(
                "INSERT INTO observations"
                "(case_id, source, category, parser, parsed_json, raw_excerpt, "
                " meta_json, ontology_json, mitre_json) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    case_id,
                    observation.get("source", ""),
                    observation.get("category", ""),
                    observation.get("parser", ""),
                    json.dumps(parsed, ensure_ascii=False, default=str) if parsed is not None else None,
                    raw_excerpt,
                    json.dumps(observation.get("meta") or {}, ensure_ascii=False, default=str),
                    json.dumps(observation.get("ontology") or {}, ensure_ascii=False, default=str),
                    json.dumps(observation.get("mitre") or {}, ensure_ascii=False, default=str),
                ),
            )

    def add_entities(self, case_id: str, entities: Iterable[dict[str, Any]]) -> None:
        """Persist the merged entity list. Duplicate (type, value) rows
        for the same case are silently ignored — the PK is the guard."""
        rows = []
        for e in entities:
            rows.append((
                case_id,
                e.get("type", ""),
                e.get("value", ""),
                e.get("source", ""),
                float(e.get("confidence", 1.0)),
                json.dumps(e.get("sources") or [], ensure_ascii=False),
            ))
        if not rows:
            return
        with self._tx() as c:
            c.executemany(
                "INSERT OR IGNORE INTO case_entities"
                "(case_id, type, value, source, confidence, sources_json) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                rows,
            )

    def finalise(
        self,
        case_id: str,
        analysis: dict[str, Any] | None = None,
        kg_path: str | None = None,
        mitre: dict[str, Any] | None = None,
        source_count: int = 0,
        obs_count: int = 0,
        entity_count: int = 0,
        status: str = "ok",
    ) -> None:
        with self._tx() as c:
            c.execute(
                "UPDATE cases SET finalised_at=?, status=?, "
                "analysis_json=?, kg_path=?, mitre_json=?, "
                "source_count=?, obs_count=?, entity_count=? "
                "WHERE id=?",
                (
                    time.time(),
                    status,
                    encrypt_text(json.dumps(analysis, ensure_ascii=False, default=str)) if analysis is not None else None,
                    kg_path,
                    json.dumps(mitre, ensure_ascii=False, default=str) if mitre is not None else None,
                    source_count,
                    obs_count,
                    entity_count,
                    case_id,
                ),
            )

    def delete_case(self, case_id: str) -> None:
        with self._tx() as c:
            c.execute("DELETE FROM cases WHERE id=?", (case_id,))

    def set_notes(self, case_id: str, notes: str) -> None:
        """Overwrite the free-text `notes` column for a case.

        Used by the UI "save/bookmark" gesture. Kept here (rather than
        reaching into `_lock`/`_conn` from the route) so the store owns
        its own transaction boundary.
        """
        with self._tx() as c:
            c.execute("UPDATE cases SET notes=? WHERE id=?", (encrypt_text(notes), case_id))

    # ----------------------------------------------------------- read API
    def get_case(self, case_id: str) -> dict[str, Any] | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT id, query, query_type, created_at, finalised_at, status, "
                "notes, source_count, obs_count, entity_count, "
                "mitre_json, analysis_json, kg_path "
                "FROM cases WHERE id=?",
                (case_id,),
            ).fetchone()
        if not row:
            return None
        return self._row_to_case(row)

    def list_observations(self, case_id: str) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT id, source, category, parser, parsed_json, raw_excerpt, "
                "meta_json, ontology_json, mitre_json "
                "FROM observations WHERE case_id=? ORDER BY id",
                (case_id,),
            ).fetchall()
        out = []
        for r in rows:
            out.append({
                "id": r[0],
                "source": r[1],
                "category": r[2],
                "parser": r[3],
                "parsed": self._safe_json(r[4]),
                "raw_excerpt": r[5],
                "meta": self._safe_json(r[6]),
                "ontology": self._safe_json(r[7]),
                "mitre": self._safe_json(r[8]),
            })
        return out

    def list_entities(self, case_id: str) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT type, value, source, confidence, sources_json "
                "FROM case_entities WHERE case_id=? ORDER BY type, value",
                (case_id,),
            ).fetchall()
        return [
            {
                "type": r[0], "value": r[1], "source": r[2],
                "confidence": r[3], "sources": self._safe_json(r[4]) or [],
            }
            for r in rows
        ]

    def diff_entities(
        self, case_a: str, case_b: str,
    ) -> dict[str, Any]:
        """Compare two cases by entity (type, value) keys.

        Returns the symmetric difference plus counts and the per-type
        breakdown. The "added" set is what case B learned that A did
        not have; "removed" is the inverse. This is the OSINT analogue
        of `git diff A B` and is the building block for the
        "what's new since last run" UI the analyst wants to see.

        Both cases are looked up in a single connection hold so the
        diff is consistent even if the case store is being written
        to concurrently.
        """
        a = {(e["type"], e["value"]) for e in self.list_entities(case_a)}
        b = {(e["type"], e["value"]) for e in self.list_entities(case_b)}
        added = b - a
        removed = a - b
        common = a & b

        def _per_type(pairs: set[tuple[str, str]]) -> dict[str, int]:
            out: dict[str, int] = {}
            for t, _ in pairs:
                out[t] = out.get(t, 0) + 1
            return out

        def _serialise(pairs: set[tuple[str, str]]) -> list[dict[str, str]]:
            return sorted(
                ({"type": t, "value": v} for t, v in pairs),
                key=lambda x: (x["type"], x["value"]),
            )

        return {
            "case_a": case_a,
            "case_b": case_b,
            "added": _serialise(added),
            "removed": _serialise(removed),
            "common_count": len(common),
            "added_count": len(added),
            "removed_count": len(removed),
            "by_type": {
                "added": _per_type(added),
                "removed": _per_type(removed),
            },
        }

    def search_cases(
        self,
        query_substring: str = "",
        limit: int = 20,
        query_type: str = "",
    ) -> list[dict[str, Any]]:
        """Lightweight case search. LIKE on `query` (not indexed, but
        acceptable for the OSINT scale of a few thousand cases)."""
        sql = (
            "SELECT id, query, query_type, created_at, finalised_at, status, "
            "notes, source_count, obs_count, entity_count, "
            "mitre_json, analysis_json, kg_path "
            "FROM cases"
        )
        clauses: list[str] = []
        params: list[Any] = []
        if query_substring:
            clauses.append("query LIKE ?")
            params.append(f"%{query_substring}%")
        if query_type:
            clauses.append("query_type = ?")
            params.append(query_type)
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY created_at DESC LIMIT ?"
        params.append(int(limit))
        with self._lock:
            rows = self._conn.execute(sql, params).fetchall()
        return [self._row_to_case(r) for r in rows]

    def search_by_entity(
        self,
        ent_type: str,
        value: str,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """Find every case that observed a given entity.

        This is the cross-run memory query — the heart of "have I
        seen this before?"."""
        with self._lock:
            rows = self._conn.execute(
                "SELECT c.id, c.query, c.query_type, c.created_at, c.status, "
                "c.source_count, c.obs_count, c.entity_count "
                "FROM case_entities e JOIN cases c ON c.id = e.case_id "
                "WHERE e.type = ? AND lower(e.value) = lower(?) "
                "ORDER BY c.created_at DESC LIMIT ?",
                (ent_type, value, int(limit)),
            ).fetchall()
        return [
            {
                "case_id": r[0], "query": r[1], "query_type": r[2],
                "created_at": r[3], "status": r[4],
                "source_count": r[5], "obs_count": r[6], "entity_count": r[7],
            }
            for r in rows
        ]

    def stats(self) -> dict[str, Any]:
        with self._lock:
            total = self._conn.execute("SELECT count(*) FROM cases").fetchone()[0]
            ents = self._conn.execute("SELECT count(*) FROM case_entities").fetchone()[0]
            obs = self._conn.execute("SELECT count(*) FROM observations").fetchone()[0]
        return {"cases": total, "entities": ents, "observations": obs, "db": str(self.path)}

    # ----------------------------------------------------------- helpers
    def _row_to_case(self, row: sqlite3.Row) -> dict[str, Any]:
        notes_raw = row[6] if isinstance(row[6], str) else ""
        analysis_raw = row[11] if isinstance(row[11], str) else ""
        notes = decrypt_text(notes_raw) if notes_raw else ""
        if notes == "[decrypt-error]":
            pass
        analysis_text = decrypt_text(analysis_raw) if analysis_raw else ""
        if analysis_text == "[decrypt-error]":
            analysis_text = ""
        return {
            "id": row[0],
            "query": row[1],
            "query_type": row[2],
            "created_at": row[3],
            "finalised_at": row[4],
            "status": row[5],
            "notes": notes,
            "source_count": row[7],
            "obs_count": row[8],
            "entity_count": row[9],
            "mitre": self._safe_json(row[10]),
            "analysis": self._safe_json(analysis_text),
            "kg_path": row[12],
        }

    @staticmethod
    def _safe_json(text: str | None) -> Any:
        if not text:
            return None
        try:
            return json.loads(text)
        except (TypeError, ValueError):
            return None


# Module-level singleton
store = CaseStore()
