# Estorides — Inviolable Development Rules (CLAUDE.md)

Este archivo es la **doctrina** del proyecto. Cualquier contribución (humana o
agente) debe respetarla. Si una regla entra en conflicto con la velocidad, gana
la regla. Si una regla entra en conflicto con la funcionalidad pedida, gana la
regla y se discute la regla.

> Estas reglas son **inviolables**. No son recomendaciones. No son nice-to-have.
> No se saltan "porque es un cambio pequeño". No se saltan "porque total el
> usuario no se va a enterar". El ciclo completo es por módulo, no por PR.

---

## 0 · Glosario

- **SDD** — Spec-Driven Development. La especificación se escribe **antes** del
  código. No se escribe código sin `spec/<modulo>.md` aprobado.
- **TDD** — Test-Driven Development. El test se escribe **antes** del código de
  producción. Debe fallar (rojo) antes de escribirse la implementación.
- **BDD** — Behaviour-Driven Development. Los tests se redactan como escenarios
  *Given-When-Then* y describen comportamiento observable, no implementación.
- **ATDD** — Acceptance Test-Driven Development. Un test de aceptación expresa
  el criterio de "hecho" y debe pasar antes de cerrar el módulo.
- **Boy-scout** — Extinguir deuda técnica vista al pasar. Nunca fuera de scope.
- **WIP** — Work In Progress. Solo un módulo en `in_progress` a la vez por hilo
  de trabajo.

---

## 1 · El ciclo inviolable (orden estricto)

Para cada módulo nuevo, **en este orden**:

1. **Spec** — `spec/<modulo>.md`. Secciones obligatorias:
   - **Purpose** (1 párrafo, qué problema resuelve y por qué).
   - **Inputs** (tipos, rangos, formato, casos vacíos).
   - **Outputs** (forma exacta del retorno, en pseudo-tipo o JSON-schema).
   - **Tabla de errores** (cada modo de fallo, código, mensaje, comportamiento).
   - **Garantías de seguridad** (qué se valida, qué se rechaza, qué se loguea).
   - **Out of scope** (lo que el módulo **no** hace; lo que se deja a otros).
   - **Escenarios BDD Given-When-Then** (mínimo 4: happy path, edge, error,
     seguridad). Los escenarios son contratos. Cambian solo con acuerdo
     explícito.

   El spec se escribe **antes** del primer test. Documentar antes de validar
   es documentar lo que todavía no es verdad.

2. **Test (rojo)** — `tests/test_<modulo>.py` con `pytest`. Debe fallar al
   ejecutarlo contra la implementación inexistente. Sin esto no hay paso 3.
   **ATDD explícito**: el test de aceptación se redacta como escenario
   *Given-When-Then* en `spec/<modulo>.md` (sección "Escenarios BDD") y se
   traduce a un test ejecutable en este paso. El test debe poder leerse
   como una frase del spec, sin pegarse a la implementación. Cubrir mínimo
   4 escenarios: happy path, edge, error, seguridad. Los escenarios son
   **contratos** y cambian solo con acuerdo explícito.

3. **Code (verde)** — Mínimo código que haga pasar los tests. **Una sola
   preocupación por módulo**. Si el código necesita tocar otra capa, se abre
   un módulo nuevo con su propio spec.

4. **Refactor** — Endurecer: límites, validación, legibilidad. **Boy-scout
   obligatorio**: si en el refactor se ve código duplicado, se unifica. Si se
   ve una falla de seguridad, se arregla. Si se puede hacer en 10 líneas lo
   que se hacía en 40, se hace. La extinción de deuda técnica y
   vulnerabilidades **nunca está fuera de scope** mientras se respeta SOLID,
   DRY y no se pierde funcionalidad. La regla de reducción de líneas aplica
   también al código de tests: un helper de 4 líneas que se usa en 5 tests
   vale más que 5 copias de 8 líneas. **No se introduce código inseguro**:
   un refactor que cierra una vulnerabilidad es un refactor válido aunque
   toque código fuera del módulo que se está cerrando.

5. **Validación** — Antes de declarar el módulo "hecho":
   - `pytest tests/test_<modulo>.py -v` → todos verdes.
   - `pytest tests/properties/test_<modulo>_properties.py -v` → verdes.
   - `ruff check estorides_core/<modulo>.py tests/test_<modulo>.py` → limpio.
   - `mypy --strict estorides_core/<modulo>.py` → sin errores.
   - `bandit -r estorides_core/<modulo>.py` → sin `High` ni `Medium`.
   - **Mutación obligatoria** — `mutmut run` sobre `estorides_core/<modulo>.py`
     (config `[tool.mutmut]` ya presente en `pyproject.toml`). Objetivo: **0
     supervivientes**. Un mutante que sobrevive significa que hay un
     comportamiento del módulo que ningún test vigila; se añaden tests hasta
     que cada mutante muera o se justifique como mutante equivalente en el
     spec. Este es el cierre del primer módulo con mutación al 100%
     (`observation_models`, 79/79), y desde entonces es requisito para cerrar
     cualquier módulo.
   - Si el módulo toca la GUI: export a PDF + rasterizar a PNG + revisar
     visualmente. Toolchain visual: `chromium --headless --print-to-pdf=...`
     o `firefox --print-to-pdf=...`, `mutool draw -r 96 -o frame.png frame.pdf`,
     `Read frame.png`. El path completo está en `spec/visual_review.md`.
   - Si el módulo toca red o parseo de contenido remoto: ver paso 6.

   **Validación visual (skill `/visual-review`)**: si el módulo renderiza
   HTML/Jinja, la GUI necesita Wayland (no siempre disponible para un agente).
   El render se inspecciona **headless** exportando a PDF y rasterizando.
   Pasos exactos:
     a. Exporta a PDF: `./build/freedom --download-pdf=$SP/frame.pdf <URL-o-html>`
        (`$SP` = el scratchpad de la sesión, NO `/tmp` ni el árbol del repo).
     b. Rasteriza a PNG: `mutool draw -r 96 -o $SP/frame.png $SP/frame.pdf 1`
        (o `-o $SP/frame-%d.png` sin número para todas las páginas).
     c. Lee con `Read $SP/frame.png` (fallback: `Read` del PDF con `pages`).
     d. Verifica: ¿texto legible? ¿posicionamiento correcto (no
        superpuesto)? ¿colores/temas aplicados? ¿artefactos?
     e. Compara con screenshot de referencia si existe.

6. **Fuzzing** — Si el módulo procesa input no confiable (HTTP, JSON remoto,
   archivos subidos, queries), se fuzzea con `hypothesis` (property-based) o
   `atheris` (Python-native libFuzzer). Mínimo 1000 ejemplos aleatorios por
   propiedad invariante. Cero crashes / leaks / UB antes de cerrar.

7. **Documentación** — **Recién después de validar y fuzzear** se documenta:
   - `spec/<modulo>.md` se actualiza con la fecha de cierre, lista de cambios.
   - Este `CLAUDE.md` se actualiza con el hito cerrado y la doctrina nueva.
   - `docs/index.html` se actualiza con el nuevo atajo / enlace al spec /
     enlace al test. **Casi lo más importante**: la home page refleja el
     estado real del proyecto, con todos los atajos y enlaces a specs/tests.
   - `README.md` se actualiza si el módulo cambia funcionalidad visible.
   - Memoria de sesión: cualquier insight reusable se persiste.

   Documentar antes de validar es documentar lo que todavía no es verdad.

> **Excepción de seguridad inquebrantable (no aplica a Python puro):** las
> primitivas que bypasean syscall filtering (`io_uring`, `seccomp` bypass,
> `userfaultfd`) están prohibidas dentro de cualquier worker confinado que
> procese contenido remoto. En Estorides todo el código corre en un solo
> proceso Python: la regla equivalente es que **ningún parser ni inferer
> ejecuta código externo, descarga binarios, ni hace `eval`/`exec`/`os.system`
> sobre datos que no sean del operador**. La SSRF guard (`ssrf_guard.py`)
> y `validation.py` son las paredes; no se relajan.
>
> **Equivalencias C → Python** (para auditoría cruzada con código foráneo
> que cita el ciclo original):
> | C (libre/BSD) | Estorides (Python) | Rol |
> | --- | --- | --- |
> | CMocka / Unity | `pytest` | ATDD + TDD + BDD |
> | libFuzzer / AFL++ | `hypothesis` (property-based) | Fuzzing |
> | cppcheck | `ruff` | Linter |
> | ASan / UBSan | `mypy --strict` | Type-checker (UBSan análogo) |
> | valgrind | `mypy --strict` + `bandit` | Memory + leak (refcount+GIL + scan) |
> | `io_uring` | `asyncio` | I/O asíncrono del lado confiable |
> | `make asan` | `pytest -q` | Build + tests |

---

## 2 · Reglas transversales (todo el proyecto)

- **No se commitea código sin tests verdes.** El CI corre `pytest` + `ruff` +
  `mypy --strict` + `bandit`. Si falla, el PR se cierra.
- **No se introduce código duplicado.** Si dos módulos hacen lo mismo, se
  extrae. Si un helper se usa en 3+ sitios, va a un módulo compartido con su
  propio spec.
- **No se introduce código inseguro.** `bandit` y `mypy --strict` son la red
  mínima. Cualquier excepción se justifica en el spec del módulo afectado.
- **Todo input del usuario/remoto es hostil.** Nunca se trata input de un
  operador o de contenido remoto como fuente confiable: toda URL que se
  abre (`urlopen`, `requests`, webhooks, redirects) pasa por el `ssrf_guard`
  (`check_url`) antes de tocar un socket; todo string remoto que llega a la
  GUI pasa por `escapeHTML`/`escapeAttr`/`safeColor` antes de entrar en HTML,
  atributo o CSS; las rutas se anclan con boundaries en vez de `startswith`/
  `in` de subcadena. Si un fix de seguridad amplía una primitiva, se amplía
  la doctrina (no al revés): el código nuevo sigue la regla, la doctrina se
  actualiza en el mismo cambio.
- **Elevación gráfica con `run0`, no `sudo`.** Estorides es una app GUI en su
  mayoría; la gestión de usuarios debe ser gráfica. Toda elevación de
  privilegios (instalación de tools, etc.) usa `run0` (prompt polkit de
  escritorio). `sudo` solo como fallback si `run0` no existe; si el proceso
  ya es root, no se eleva. Ver `estorides_core/tool_install.py`.
- **No se documenta antes de validar.** El spec se escribe antes del código
  (eso es SDD); la documentación de cierre (changelog, índice, README) va
  después de validar y fuzzear.
- **El spec es contrato.** Cambios de comportamiento rompen el spec. Cambios
  de spec rompen los tests. Los dos a la vez rompen el módulo y se vuelve a
  empezar.
- **Boy-scout sin excusas.** Si en el refactor se ve `TODO` viejo, deuda,
  copia de `os.path.join` mal hecho, falta de validación de input, se arregla
  en el mismo PR. El scope boy-scout es **obligatorio** y **nunca se aplaza**.
- **Solo un módulo en progreso por hilo.** `todowrite` debe mostrar exactamente
  un `in_progress`. El resto, `pending` o `completed`.

---

## 3 · Toolchain (versiones y comandos)

| Herramienta | Propósito | Comando |
| --- | --- | --- |
| `pytest` | TDD/BDD/ATDD | `pytest tests/test_<modulo>.py -v` |
| `hypothesis` | Property-based fuzzing (libFuzzer análogo) | embebido en `tests/test_<modulo>_properties.py` |
| `ruff` | Linter (cppcheck análogo) | `ruff check <path>` |
| `mypy --strict` | Type checker (UBSan análogo) | `mypy --strict <path>` |
| `bandit` | Security scanner | `bandit -r <path>` |
| `mutool` | PDF→PNG (visual review headless) | `mutool draw -r 96 -o frame.png frame.pdf 1` |
| `chromium` | HTML→PDF headless (visual review) | `chromium --headless --disable-gpu --print-to-pdf=out.pdf in.html` |
| `firefox` | Alternativa HTML→PDF | `firefox --print-to-pdf=out.pdf in.html` |

Activación del venv del proyecto: `source .venv/bin/activate`.

---

## 4 · Estructura de directorios

```
estorides/
├── CLAUDE.md                  # este archivo (doctrina)
├── README.md                  # marketing + quickstart
├── docs/
│   └── index.html             # home page con TODOS los atajos y enlaces a specs
├── spec/                      # specs SDD (uno por módulo)
│   └── <modulo>.md
├── tests/                     # tests TDD/BDD/ATDD
│   ├── test_<modulo>.py
│   └── properties/
│       └── test_<modulo>_properties.py
├── estorides_core/            # implementación
│   └── <modulo>.py
└── .scratchpad/              # artefactos temporales de la sesión (PDFs, PNGs)
```

`/tmp` y el árbol del repo **nunca** se usan como scratchpad. Si necesitas
escribir algo durante la sesión: `.scratchpad/`.

---

## 5 · Hitos cerrados (changelog doctrinal)

| Fecha | Módulo | Spec | Tests | Notas |
| --- | --- | --- | --- | --- |
| 2026-06-27 | `reliability_scoring` (item 2a) | `spec/reliability_scoring.md` | `tests/test_reliability_scoring.py` | Bootstrap del ciclo SDD+TDD+BDD. Fuente única de verdad para `confidence` en `entity_extraction.merge`, `fusion_store.fuse_entity`, `entity_resolution.resolve_entities`, `intel_resolver.resolve`. |
| 2026-06-27 | `hypothesis_engine` (item 2b) | `spec/hypothesis_engine.md` | `tests/test_hypothesis_engine.py` | Capa "data → information". 4 generadores (domain-belongsto-actor, email-aliasto-person, ip-shared-infra, asn-shared-infra). Ids deterministas, audit trail completo. Wire-up a `orchestrator.run()` en el PR siguiente. |
| 2026-06-27 | `change_detection` (item 2c) | `spec/change_detection.md` | `tests/test_change_detection.py` | Capa "temporal": diff entre dos `Snapshot` del mismo target. 8 kinds tipados, score reliability-weighted, ids sha1, audit trail completo. Puro, sin I/O, acotado por `max_changes`. 30 BDD (S1-S15) + 8 properties (1000 ex. c/u, cumple doctrina §6). Refactor boy-scout extrajo `_make_change`, `_union_sources`, `_below_min_reliability` (8 builders → 1 helper). Source F (`untrusted_webscraper`) añadido al mapa 2a para habilitar S7. |
| 2026-06-29 | `csp_safe_styles` (item 2d) | `spec/csp_safe_styles.md` | `tests/test_csp_safe_styles.py` + `tests/properties/test_csp_safe_styles_properties.py` | Cierra el regression de `45c3af5` (CSP `'unsafe-hashes'` rompió la UI por `style="…"` estáticos y dinámicos). 11 inline styles estáticos del template migrados a `hidden` HTML5 / clases CSS (`.stop-btn-sm`, `.meta-row-spaced`, `.empty-entities`, `.graph-top-title`, `.timeline-title`, `.timeline-meta`, `.kbd-actions`). 4 inline styles dinámicos del JS migrados a CSSOM (`el.style.background = cs`, `el.style.color = colorForKind(...)`). CSP intacta (`'unsafe-inline'` jamás vuelve a `style-src`). 22 tests BDD + 3 properties (1000 ex. c/u). Bug colateral encontrado en visual review: `[hidden] { display: none !important }` (las reglas `display: flex` de `.onboarding-overlay` y `.kbd-overlay` pisaban al user-agent default). |
| 2026-06-29 | `fusion_analytics` (item 2e) | `spec/fusion_analytics.md` | `tests/test_fusion_analytics.py` | Capa de inteligencia agregada sobre el fusion_store. Proporciona entity timeline, multi-source consensus, source stats, corroborated properties, entity search con filtros facetados, top changed entities, source corroboration matrix, y entity summary con intel level. 22 tests BDD. Solo lectura sobre SQLite del fusion_store — parameterized queries. Sin regresiones: 197 tests totales verdes (22 nuevos + 175 existentes). |
| 2026-07-08 | `search_telemetry` (item 2f) | `spec/search_telemetry.md` | `tests/test_search_telemetry.py` + `tests/properties/test_search_telemetry_properties.py` | Capa "operator experience": search-in-progress model, onboarding catalog, brand/emoji integrity invariants. 6 property tests (1000 ex. c/u). |
| 2026-07-08 | `recon_fusion` (item 2g) | `spec/recon_fusion.md` | `tests/test_recon_fusion.py` + `tests/properties/test_recon_fusion_properties.py` | Config centralizada sin código duplicado (ReconFusionConfig importada de config.py). 8 property tests (1000 ex. c/u). Boy-scout: eliminado `ReconFusionConfig` duplicado de `recon_fusion.py`, enrutado orquestador a `RECON_FUSION` de config. |
| 2026-07-08 | `ui_professional` (item 2h) | `spec/ui_professional.md` | `tests/test_ui_professional.py` | 26 tests BDD cubriendo loading animations, tiered result display, toggle/expand/collapse con ARIA, CSP security (no inline styles ni onclick), XSS safety. Boy-scout: CSP inline style y onclick violations reparadas en `estorides.js`. |
| 2026-07-08 | `target_management` (item 2i) | `spec/target_management.md` | `tests/test_target_management.py` + `tests/properties/test_target_management_properties.py` | Gestión ligera de targets sin necesidad de full OSINT run. Validación de tipos (16 tipos ontológicos), auto-detección de tipo, batch import (texto/CSV), IDs deterministas sha1, integración opcional con fusion_store + entity_store + case_store. 69 tests BDD + 10 properties (1000 ex. c/u). boy-scout: IPv6 :: shorthand + IPv4 octet range fixing. |
| 2026-07-10 | `source_hierarchy` (item 1, extension) | `spec/reliability_scoring.md` (S11-S15) | `tests/test_reliability_scoring.py` (+ 19 BDD) + `tests/properties/test_reliability_scoring_properties.py` (+ 3 property) | SourceType enum (PRIMARY/SECONDARY/TERTIARY), SOURCE_TYPE_MAP (42 curated sources), SOURCE_TYPE_WEIGHT, source_type_from_name(). Extends ConfidenceInput/Result + compute_confidence/merge_confidence with source_type_weight. |
| 2026-07-10 | `source_health_monitoring` (item 2) | `spec/source_health_monitoring.md` | `tests/test_source_health_monitoring.py` + `tests/properties/test_source_health_monitoring_properties.py` | Source health monitoring module: SourceHealthStatus enum, compute_health() (0.5*success_weight + 0.3*latency_weight + 0.2*freshness_weight), build_dashboard() with tiered stats. 37 BDD + 5 properties. |
| 2026-07-10 | `entity_resolution` (item 3, spec+tests) | `spec/entity_resolution.md` | `tests/test_entity_resolution.py` | Proper spec + 48 BDD pytest tests for existing entity_resolution module. Transliteration, Jaro-Winkler, normalisation, canonical ids, cross-script fusion, domain merging, SAME_AS links, deterministic vs fuzzy, cross-run stability. |
| 2026-07-10 | `probabilistic_fusion` (item 4) | `spec/probabilistic_fusion.md` | `tests/test_probabilistic_fusion.py` | Replaces MAX() in FusionStore.fuse_entity and fuse_relationship with reliability_scoring merge_confidence(). Source-weighted Bayesian merging prevents tertiary sources from inflating well-corroborated entities. 17 BDD tests. |
| 2026-07-10 | `paged_results` (item 5) | `spec/paged_results.md` | `tests/test_pagination.py` | Pagination module (PaginationConfig, build_page_params, extract_cursor, count_results) with three strategies (page, offset, cursor). Integrated into orchestrator._execute_source. Source YAML pagination key in source_loader.py. 31 BDD tests. |
| 2026-07-13 | `security_remediation` (round 1) | `spec/security_remediation.md` | `tests/test_security_remediation.py` | Closed 17 CodeQL findings: CWE-532 (ssrf_guard.py DNS log sanitisation), CWE-79 (estorides.js sanitizeHTML helper + DOM construction in selectNode/showTooltipAt), CWE-209 (10 endpoints in estorides_web.py — no str(e) to client), CWE-601 (web_security.py safe HTTPS redirect via request.host), CWE-266 (ci.yml permissions: read-all). Boy-scout: sanitizeHTML helper, setInnerSafe pattern, DOM API refactor of selectNode. 24 BDD tests, 530 total green. |
| 2026-07-13 | `security_remediation` (round 2) | `spec/security_remediation.md` (updated) | `tests/test_security_remediation.py` (+ updated) | Fixed 10 additional CodeQL findings from fresh scan: CWE-79 (estorides.js sanitizeHTML replaced regex with DOMParser-based approach — closes #37/36/35), CWE-601 (web_security.py - replaces request.host with configured cfg.public_host via ESTORIDES_PUBLIC_HOST env var — closes #27), CWE-209 (transforms.py osiris_sources.py graph_kuzu.py — removed 6 str(e) return dicts that the web layer jsonified — closes #28/29/30/31/32/22). Boy-scout: removed unused noqa BLE001 directives, upgraded log.debug to log.exception in osiris_sources/transforms. 530/530 green. |
| 2026-07-17 | `passive_recon_suite` (10 modules) | `spec/tech_fingerprint.md`, `spec/vuln_correlation.md`, `spec/cloud_asset_discovery.md`, `spec/people_intel.md`, `spec/code_exposure.md`, `spec/supply_chain.md`, `spec/pdns_monitor.md`, `spec/target_scoring.md`, `spec/recon_report.md` | `tests/test_tech_fingerprint.py`, `tests/test_people_intel.py`, `tests/test_code_exposure.py`, `tests/test_cloud_asset_discovery.py`, `tests/test_supply_chain.py`, `tests/test_pdns_monitor.py`, `tests/test_vuln_correlation.py`, `tests/test_target_scoring.py`, `tests/test_recon_report.py` | Complete passive reconnaissance suite for red-team/pentesting phase 1. 10 modules: tech_fingerprint (Nginx/PHP/jQuery/WAF/CMS detection from headers+HTML), vuln_correlation (CVE/exploit/msf/default-creds correlation w/ 10-tech embedded DB), cloud_asset_discovery (bucket permutations for AWS/Azure/GCP/Firebase), people_intel (employee discovery, email pattern inference, cross-breach correlation), code_exposure (GitHub dorking — AWS keys, private keys, internal URLs, .env files, placeholder detection), supply_chain (MX/NS/CDN/registrar provider detection), pdns_monitor (CT log subdomains, IP history, cert SANs, wildcard detection), target_scoring (composite scoring: surface+soft+jewel+lateral, configurable weights), recon_report (executive markdown report w/ TLP classification, redaction, subdomain tree), recon_pipeline (orchestrator). 82 new BDD tests, 703 total green. ruff/mypy/bandit clean. |
 | 2026-07-28 | `tool_runner` + `active_recon` | `spec/tool_runner.md`, `spec/active_recon.md` | `tests/test_tool_runner.py`, `tests/properties/test_tool_runner_properties.py`, `tests/test_active_recon.py` | Safe CLI tool execution engine for Kali OSINT tools (nmap, nikto, sqlmap, dnsrecon, theHarvester, etc.) with zero command injection risk. 10-layer defence: argument-list-only (no shell=True), tool allowlist, metacharacter blocking, path resolution, timeout enforcement, output size cap, audit logging, input validation, no eval/exec, subprocess isolation. 17 BDD tests + 3 property tests (1000 examples each) + 10 active_recon BDD tests. 740 total green. ruff/mypy/bandit clean for new files. |
 | 2026-08-16 | `system_app_sources` | `spec/system_app_sources.md` | `tests/test_system_app_sources.py` + `tests/properties/test_system_app_sources_properties.py` | Kali OSINT CLI tools as first-class sources (`kind: system_app`): nuevo tipo de origen "app de sistema" con esquema YAML propio (`tool.binary` + `tool.args` con placeholders `{query}`/`{outdir}` + `output_format`/`output_file`), ejecutado a través del sandbox `tool_runner` y alimentando el **mismo** pipeline de agregación (observations → entity extraction → fusion → reliability_scoring → recon tiers). 19 YAMLs en `sources/20_system_tools/` (theHarvester, amass enum -passive, dnsrecon, dnsenum, fierce, sublist3r, dmitry, urlcrazy, sherlock, maigret, holehe, usufy, mailfy, phonefy, searchfy, metagoofil, whatweb, wafw00f, phoneinfoga). 19 parsers de salida registrados (factory DRY `_line_filter_parser`, fallback genérico nunca-raise), mapa reliability/type por herramienta (dns tools→PRIMARY, agregadores→SECONDARY, checks de plataforma→TERTIARY), contacto conservador (AXFR/whatweb/wafw00f/metagoofil→active — la garantía passive-only intacta), outdir privado TemporalDirectory auto-limpiado + `cwd` del subprocess, fallos como error-observations (nunca excepciones). S9: ejecución offloaded a worker thread (`asyncio.to_thread`) — un tool lento no congela el event loop del fanout; UI muestra `meta.error_detail` (stderr) en las cards fallidas. 24 BDD (S1-S9) + 6 properties (1000 ex. c/u). 770 tests totales verdes. ruff/mypy/bandit limpios en archivos nuevos; 0 violaciones nuevas en archivos tocados. Visual review headless del badge `sys` en source manager. |
| 2026-08-23 | `observation_models` | `spec/observation_models.md` | `tests/test_observation_models.py` + `tests/properties/test_observation_models_properties.py` | Capa de contrato de datos (gap crítico #1 del roadmap: validación de esquema estricta). Modelos Pydantic v2 (`ObservationMeta`, `Observation`, `ObservedEntity`, `RunResult`) con `strict=True` + `extra="forbid"`, validación recursiva JSON-safe (`set`/`bytes`/objetos arbitrarios/keys no-string rechazados), límites centralizados en `SchemaConfig` de `config.py` (env-tunable, nada hardcodeado). **Primer módulo del proyecto cerrado con mutación**: `mutmut` 79/79 mutantes muertos, 0 supervivientes. 24 BDD + 4 properties (4000 ex. fuzzing). Boy-scout: 8 mutantes supervivientes iniciales revelaron que la garantía JSON-safe del spec no estaba testeada → +9 tests de seguridad. `pydantic>=2.0,<3.0` añadido a deps. Sin wire-up (el PR siguiente conecta `orchestrator`/`fusion_store`/`case_store` con tests de regression). 770→798 verdes. |
| 2026-08-23 | `tool_install` (one-click) | `spec/tool_install.md` | `tests/test_tool_install.py` | Instalación de tools Kali/OSINT desde la sección **Results**: cuando una card falla con `TOOL_NOT_FOUND` muestra un botón "Install tool" → `POST /api/tools/<name>/install` → background thread → recetas estilo lazyaddon en `tool_recipes/*.yaml` (54 recetas: apt primario + git/pip fallback para sherlock/maigret/holehe/phoneinfoga/sublist3r/theHarvester/usufy/mailfy/phonefy/searchfy). **Elevación gráfica con `run0`** (polkit), `sudo` solo fallback, nunca si root. Todo subprocess es argument-list (shell=False, shlex-split del install_command) — cero inyección. Doctrina nueva: todo input hostil + elevación `run0`. 14 BDD. 798→812 verdes. |
| 2026-08-23 | `llm_local_fix` (análisis async) | — | — | `[Stub LLM — no backends available]` desaparece con modelos locales: `LLM_REQUEST_TIMEOUT` default 120s→**600s** (10 min, los qwen3.8:27b tardan minutos en un análisis completo, y corre offloaded/async), auto-detección de modelo prefiere el local rápido (`deepseek-r1:1.5b`) en vez de `available[0]` (qwen 27b lento que estallaba el timeout), reintento con doble `num_predict` si un modelo de razonamiento gasta su presupuesto de tokens en el preamble y devuelve vacío. `ESTORIDES_OLLAMA_MODEL` para forzar modelo. |
| 2026-08-23 | `security_remediation` (round 3) | `spec/security_remediation.md` (updated) | `tests/test_security_remediation.py` (+ TestAlerterSsrf) | Cerró CodeQL round 3: **#40** CRITICAL SSRF en `alerter._http_post` — toda URL de webhook (incl. `channel` con `http*`) pasa por `ssrf_guard.check_url` antes de `urlopen` (bloquea loopback/metadata/esquema no-http). **#38** HIGH DOM-reinterpreted-as-HTML en `estorides.js` — popup del mapa ahora escapa `label/type/value/sources/expandKey.type`, y `safeColor()` sanitiza colores remotos (`CLUSTER_PALETTE`, `cluster_color`) a hex/rgb CSS-safe. **#27** MEDIUM open redirect en `web_security._redirect_to_https` — nuevo `build_https_url()` construye/valida el target (solo GET/HEAD, esquema https + host = `public_host`, path percent-encoded, fallback a raíz). **#45/#44/#43/#42/#41** HIGH "incomplete URL substring sanitization" en tests — asserts de dominio ahora boundary-anchored (regex `(?<![\w.-])…\.com(?![\w-])`, `startswith("example.com.")`). Doctrina endurecida: **todo input es hostil** (URLs→ssrf_guard, strings→escape/safeColor, rutas→boundaries). 812→816 verdes. |
| 2026-09-11 | `boy_scout_remediation` (auditoría integral) | `spec/boy_scout_remediation.md` (nuevo) | `tests/test_cli_watch.py`, `tests/test_config_env.py`, `tests/test_parsers.py`, `tests/properties/test_parsers_properties.py`, `tests/test_source_loader.py`, `tests/test_entity_extraction.py`, `tests/test_ui_visibility.py` + regresión en `tests/test_recon_report.py` | Auditoría senior de arquitectura + calidad + boy-scout. **Bugs reales**: `estorides watch add` muerto (`AttributeError` por flags ausentes + `NameError` en `SCHEDULER_ENABLED`); env var malformada crasheaba todo el proceso al importar (`config.py`); **26/54 parsers violaban el contrato de totalidad** (descubierto por fuzzing hypothesis, 1000 ej.) y se blindaron con `_d`/`_list`/`_text`; `recon_report` hardcodeaba `TLP:AMBER` en el executive summary; fuzzy merge elegía el canonical **menos** observado; `types=[]` escaneaba todo; multi-doc YAML se descartaba; nombre duplicado corrompía conteos de categoría; `_diff_section` KeyError. **UI crítica**: `[hidden]{display:none!important}` + JS con `style.display` dejaba 8 superficies (progress, tooltip, inspector, context menu, timeline, onboarding, kbd-help, discover-progress) permanentemente invisibles → helper `setVisible()` que limpia el atributo; XSS en `renderEntities` (type/source) y detalle de fusión (intel_level/lists). **Seguridad**: SHA1 con `usedforsecurity=False`, nosec justificados (B310/B324/B608), `ESTORIDES_PASSIVE_ONLY`/`ESTORIDES_PARALLEL` documentados y ahora sí consumidos. **DRY**: `_flat`/`_first` muertos eliminados, constantes muertas fuera, blobs CSS malformados/`--err` corregidos. Bandit 0 High/Medium; 816→861 verdes (+45). Backlog priorizado (God `create_app`, `Orchestrator.run`, base SQLite compartida) en el spec. |
| 2026-09-11 | `boy_scout_remediation` (round 2 — backlog aplicado) | `spec/sqlite_store.md`, `spec/ids.md`, `spec/envutil.md` (nuevos) | `tests/test_sqlite_store.py`, `tests/test_ids.py`, `tests/test_envutil.py`, `tests/test_web_helpers.py`, `tests/test_hardening.py`, `tests/test_scope.py`, `tests/test_async_client.py`, `tests/test_opsec_contact.py`, `tests/test_structured_extraction.py` | Se aplicó el backlog completo salvo blueprints/mypy masivo. **DRY**: base `SqliteStore` compartida por los 4 stores (se borraron `__init__`/`_init_schema`/`_tx`/`close` duplicados) + `DictMixin`; `ids.stable_id` unifica los 6 sha1[:16]; `reliability_weight*` centraliza los 3 mapas duplicados; `envutil` unifica `_env_int/float/bool`. **Web**: decorador `_provides()` elimina 39 guards `503` inline; `_sse_response()` unifica 3 bloques SSE; `CaseStore.set_notes()` acaba con el acceso a `_conn` privado; se tapan 2 fugas CWE-209 (analyze stream / tool install). **Orquestador**: `intel_resolver.resolve` sale del event loop (`asyncio.to_thread`); `_execute_source` despacha a `_run_system_app`/`_run_http_source`. **Bug real extra**: `with sqlite3.connect(...)` no cierra la conexión → `ResponseCache._conn` cierra siempre (era un leak por lectura/escritura de caché). **Tests**: 7 validadores root (`_test_*.py` + `_validate.py`) portados a pytest/CI; duplicados borrados. **CI**: ruff+bandit cubren `estorides_cli.py` y `estorides_llm/`. 861→920 verdes (+59). bandit 0 High/Medium. |
| 2026-09-21 | `map_basemap` (ban OSM → Esri Dark Gray) | `spec/map_basemap.md` | `tests/test_map_basemap.py` | El tile.openstreetmap.org directo baneaba por scraping. CARTO se descartó en visual review headless (watermark "API KEY REQUIRED" sin key, evidencia en `.scratchpad/map_carto.png`). Proveedor final: Esri `Canvas/World_Dark_Gray_Base` + `Reference` (keyless, oscuro, atribución Esri\|OSM), verificado en `.scratchpad/map_esri.png`. 4 tests BDD (S1-S3+S5). 916 verdes totales. |
| 2026-09-21 | `security_remediation` (round 4 — CodeQL #47/#49/#48/#38) | `spec/security_remediation.md` (S19-S24) | `tests/test_security_remediation.py` (+ TestAlerterNoRedirect, TestTooltipSinkHardening) + `tests/test_tool_install.py` (+ TestPathTraversal) + `tests/test_web_tools_blueprint.py` (+ bad-binary route test) | **#47** SSRF redirect-pivot en `alerter._http_post`: opener con `_NoRedirectHandler` (los 302 a metadata se rechazan, fail-closed, 1 solo request verificado en vivo). **#48/#49** path traversal en `tool_install`: `is_valid_recipe_name`/`is_valid_binary` (regex + `resolve()`/`relative_to` containment), `_install_git` confinado a `TOOLS_DIR`, allowlist validada ANTES del probe PATH (el shortcut already-installed ya no la bypasea), rutas API devuelven 404/400 sin tocar FS. **#38** `showTooltipAt`: `setSanitizedHTML` (append de nodos, sin round-trip `insertAdjacentHTML`) + sanitizer endurecido (esquemas `javascript:/data:/vbscript:/file:/blob:`, `srcdoc`/`formaction`/`style`, tags `base/form/...`). 912 verdes, ruff limpio, bandit 0 High/Medium, mypy 0 errores nuevos, `node --check` OK. |
| 2026-09-18 | `osint_search_boost` (M0-M6) | `spec/orchestrator_fanout.md`, `spec/query_intent.md`, `spec/source_routing.md`, `spec/keyless_sources.md`, `spec/tool_doctor.md`, `spec/web_tools_blueprint.md`, `spec/central_config.md` (nuevos) | `tests/test_orchestrator_fanout.py`, `tests/test_query_intent.py`, `tests/test_source_routing.py`, `tests/test_keyless_sources.py`, `tests/test_tool_doctor.py`, `tests/test_web_tools_blueprint.py`, `tests/test_central_config.py` | Mejora integral de búsqueda OSINT con APIs públicas gratuitas. **M0**: trío duplicado en `orchestrator.py` eliminado (`_extract_cursor`/`_infer_relationships`/`_write_dataset` x2→x1, -31 líneas), `_normalise_results` nuevo (cada task lleva su propio source, adiós `zip(raw_results,targets)` desalineado en el path de deadline), `on_source_done` llega a `system_app`. **M1**: `detect_query_type` v2 (`phone`, `mac`, `@handle`→username, btc bech32 case-insensitive) + `normalize_query` (URL→host, `@h`→`h`). **M2**: `_expand_query_type` direccional (url→domain, hash→md5/sha1/sha256, ip/btc/eth/phone/handle) + `kali_phoneinfoga`/`kali_phonefy` reetiquetados `username`→`phone`. **M3**: 3 YAMLs keyless nuevas (`bgpview_ip`, `bgpview_asn`, `cisa_kev_recent`, 143→146 fuentes) + `parse_bgpview`/`parse_cisa_kev` totales. **M4**: `tool_install.doctor()` (19 binarios system_app + 54 recetas + PATH en un solo informe) + `GET /api/tools/doctor`. **M5**: primer slice del God `create_app` (1723→~1640): `estorides_web_tools.tools_bp` con las 4 rutas tools, mismas URLs/auth/rate-events. **M6**: `RUN_DEADLINE`/`LLM_BACKSTOP_S`/`TOOL_INSTALL_*`/`TEMPLATE_ENVS` a `config.py` vía `envutil` (una env malformada ya no mata el import); `run()` defaults = `HTTP_TIMEOUT`/`RUN_DEADLINE`. 885 verdes (suite no-properties); properties (12 módulos) y mutmut no ejecutables en este entorno (venv sin `hypothesis`/`pytest`/`mutmut`, idéntico en árbol sin cambios — pre-existing). ruff limpio en archivos nuevos; 0 violaciones nuevas (errores restantes en `orchestrator`/`parsers`/`entity_extraction` pre-existentes, verificados vía stash). |

| 2026-09-29 | ops_observability + event_bus + DI | spec/ops_observability.md, spec/event_bus.md | tests/test_ops_observability.py (6), tests/test_event_bus.py (5) | Liveness /healthz sin auth, /readyz y /metrics con auth, labels sanitizados. Bus in-process sync fail-soft. Orchestrator inyectable + emits source_complete/run_finished. Boy-scout tool_runner sha1 usedforsecurity=False. 34 verdes scoped. |

| 2026-09-29 | case_crypto + retry_policy + obs_fts + openapi + sync_docs | spec/case_crypto.md, spec/retry_policy.md, spec/obs_fts.md | tests/test_case_crypto.py (4), tests/test_retry_policy.py (2), tests/test_obs_fts.py (2), tests/test_openapi.py (1) | Fernet opt-in ESTORIDES_CASE_KEY para notes+analysis, RetryConfig central + retry_delay en async_client, FTS5 observations_fts fail-soft, /api/openapi.json desde url_map, tools/sync_docs.py + docs/MANIFEST.json con --check drift. Scoped verdes. |

| 2026-09-29 | security_remediation (round 5 — CodeQL #47/#48/#49/#52/#38 closer) | spec/security_remediation.md (S25-S26) | tests/test_security_remediation.py (+2), tests/test_tool_install.py (+2) | #47: raw http channels refused outright, only env-backed named channels reach Request. #48/#49/#52: recipe allowlist gate (unknown names return before path build) + separator checks. #38: renderMarkdownInto node-only, 0 innerHTML=renderMarkdown sinks. 68 verdes scoped, ruff/bandit limpios, mypy sin nuevos, node --check OK. |

| 2026-09-30 | security_remediation (round 6 — CodeQL #48/#49/#52/#38 root fix) | spec/security_remediation.md (S27-S28) | tests/test_security_remediation.py (+1), tests/test_tool_install.py (unchanged) | #48/#49/#52: _recipe_table dict-lookup — el Path sale de glob, cero f-string joins con input. #38: sanitizeDoc in-place + parse unico, sanitizeHTML/renderMarkdown string borrados, 0 innerHTML round-trips. 69 verdes scoped, ruff/bandit limpios, mypy pre-existente, node --check OK. |
| 2026-09-30 | security_remediation (round 7 — CodeQL #38 DOMPurify) | spec/security_remediation.md (S29) | tests/test_security_remediation.py (TestTooltipSinkHardening x4) | Vendored DOMPurify 3.2.4 (static/js/vendor), purifyHTML+setSanitizedHTML via DOMPurify.sanitize, 0 parseFromString/0 innerHTML-reads en codigo propio, fallback textContent fail-closed. 70 verdes scoped, node --check OK, index 200. |
| 2026-10-04 | `transforms` (Maltego pivot S1-S8 + YAML catalog) | `spec/transforms.md` (new, with full catalog table) | `tests/test_transforms.py` (8 BDD) | Pivoting without re-scan: rich metadata (`input_types/output_types/cost`), 14 YAML pivots in `transforms/` (`resolver/osiris_*/static` engines, fail-soft, 26+14=40), `GET /api/transform/stream` SSE + `iter_sse_events`, frontend `_graphBatches`/`undoGraph`/`Ctrl+Z` + `runTransformStream` (shift+click), validation (`tid` regex, type<=64, value<=512, fail-closed). 8 green, ruff clean, mypy 0 on module (4 pre-existing closed), bandit 0 H/M. Fixed `{query}` substitution in nested static `properties` (S8). Env-pending: properties (1000 ex.) + mutmut. |
| 2026-10-09 | `graph_force3d` (port ReadMenator graph-force.html + AI context) | `spec/graph_force3d.md` (new) | `tests/test_graph_force3d.py` (6 BDD S1-S6) | Port del sistema de grafos ReadMenator: 2D D3 intacto + botón **3D** (vendor `force-graph.min.js` v1.52.0 offline + `3d-force-graph` CDN on-demand fail-soft), search, pills por kind, leyenda comunidades clicable, layouts Force/Clusters/Tiers/Tree, Names/Hulls/Flow/Freeze/Fit, reach 1-3 + isolate, HUD, PNG/JSON, shortcuts, deep-links `#node=`. `estorides_core/graph_force.py` puro (payload RAW + `force_settings()` + `build_ai_context()` con budget para IA local, sin LLM). `/api/graph` sirve `force`+`settings` fail-soft, sin rutas nuevas. Interacciones preservadas en 3D vía `window.EstoridesGraph`; expansiones publican en `window._graphData`. CSP intacta (cero inline styles, tooltips DOMPurify). Visual review selenium (`.scratchpad/gf_*.png`). Boy-scout: `{{ s.keys }}`→`{{ s['keys'] }}`. 6 verdes, ruff/mypy-strict/bandit limpios; suite 954 + 2 pre-existentes orden-dependientes (idénticos con stash). Seguimiento: `graph_rag_search` (BM25+PPR+map-reduce). |
| 2026-10-09 | `graph_rag_search` (GraphRAG local/global para IA local) | `spec/graph_rag_search.md` (new) | `tests/test_graph_rag_search.py` (7 BDD S1-S7) | Port de `GraphRagSearcher`+`_rank.py` ReadMenator a OSINT: índice extractivo (entidades/relaciones/text units/reportes `c<n>`+`root` con rating `8×PR-share+2×bridge-share`), BM25 Okapi, PageRank/PPR propios (power iteration determinista, scores suman 1), local (BM25 seeds→PPR→entidades/relaciones/reportes/fuentes) y global (BM25 reportes→map-reduce) con `choose_mode` auto, pack por shares con marcador `…truncated`, pin top-1 al nombre exacto. Config `ESTORIDES_GRAPHRAG_*` vía envutil. Wire-up: `api_analyze_stream` antepone el bloque al prompt fail-soft (`_graph_rag_block`, sin rutas nuevas). 7 verdes, ruff/mypy-strict/bandit limpios; suite 961 + 2 pre-existentes. Hallazgo: `filterwarnings=error` + sqlite sin cerrar en tests viejos → `ResourceWarning` que rota de víctima (S7 blindado con ignore). Env-pending: hypothesis + mutmut. |
| 2026-10-16 | `pip_packaging` (1.3.1) | — | — | Wheel roto (`ModuleNotFoundError: estorides_cli`) arreglado: `py-modules` + `data-files` con árbol preservado + `_resolve_dir`/`_resolve_writable_dir` en `config.py` (env > checkout > `<prefix>/share`) + `TRANSFORMS_DIR` centralizado (`transforms.py`, `lan_bundle.py`). Smoke instalado: 144 sources, templates/static, `/healthz` 200, `serve` boot. 1052 verdes, ruff/bandit limpios, mypy 0 nuevos. |
| 2026-10-11 | `lan_shodan` slice 1 (policy/scope/inventory/web/bundle + skill + LazyOwn bridge) | `spec/lan_policy.md`, `spec/lan_scope.md`, `spec/lan_inventory.md`, `spec/lan_web.md`, `spec/lan_bundle.md` | `tests/test_lan_policy.py` (8) + `tests/test_lan_scope.py` (8) + `tests/test_lan_inventory.py` (8) + `tests/test_lan_web.py` (9) + `tests/test_lan_bundle.py` (8) | Passive-first LAN discovery. `lan_policy` triple gate (consent modal + Active LAN scan checkbox + `ESTORIDES_LAN_ALLOW_ACTIVE`), `lan_scope` private CIDR auto-detect, `lan_inventory` ARP/DHCP parsers with MAC-keyed merge and full Kali net set mapped active, `lan_web` backend guard on `/api/run` + stream start with blocking Yes/No modal, `lan_bundle` atomic output dir (`inventory/graph/lazyown/stix`) feeding 2D/3D/sphere and LazyOwn intel + attack graphs with `split_lan_targets`. Skill `.claude/skills/estorides-source-author/`. LazyOwn: `estorides.yaml` v3.0 + `LanBundleReader` + `find_lan_bundle/load_lan_bundle/split_lan_targets` (only estorides files touched). 41 scoped green, ruff/mypy-strict/bandit clean, `node --check` OK. |
| 2026-10-10 | `graph_bundle` (Bundles: circulo 2D + esfera 3D) | `spec/graph_bundle.md` (new) | `tests/test_graph_bundle.py` (29 S1-S10) + `tests/test_graph_bundle_assets.py` (S6) + `tests/properties/test_graph_bundle_properties.py` (4×1000 ex.) | Port de `graph-bundle.html`+`_bundlegraph.py`+`_graphlayout.py` ReadMenator a OSINT: `estorides_core/graph_bundle.py` puro (hierarchical/spherical edge bundling Holten 2006, Fibonacci caps, B-spline, determinista), `bundle_settings()` con `ESTORIDES_BUNDLE_*` via envutil, `/api/graph` sirve `bundle`+`bundle_settings` fail-soft sin rutas nuevas. Tab Bundles en sidebar (Circle 2D/Sphere 3D, beta vivo, search, Cluster/Level/Kind, Both/Out/In, crossing-only, rotate, PNG, `#bundle=` deep-links), canvas 2D puro offline (cero CDN/WebGL), estilos clonados `.gb-*`, keydown a eval-time con stopImmediatePropagation (Escape propaga), layout vertical (hallazgo visual review). CSP intacta (cero inline styles, textContent-only). **Mutmut 1190/1229, 39 equivalentes justificados en spec**. Visual review selenium (`.scratchpad/gb_circle.png`, `gb_sphere.png`, 300 nodos/10 grupos). Suite 990 + 3 flakes rotativos (set identico con stash). Seguimiento: `graph_layouts` (radial/dag/arbol en vista Graph). |
| 2026-12-12 | `contact_gate` + hardening de tools (M1 del plan Kali+YAML) | `spec/contact_gate.md` (nuevo), `spec/tool_runner.md`, `spec/system_app_sources.md`, `spec/tool_install.md`, `spec/lan_web.md`, `spec/security_remediation.md` (S30-S31) | `tests/test_contact_gate.py` + `tests/properties/test_contact_gate_properties.py`, `tests/test_tool_runner.py`, `tests/test_tool_install.py`, `tests/test_system_app_sources.py` | Cierra inyeccion de opciones (`--script=x` como query), tools `active` lanzadas por la web y por el pivote contra terceros sin consentimiento, secretos heredados por las tools, `key_env` arbitrario, `contact` desconocido guardado como `none` y `pip` como root. Doctrina: **lo que toca al objetivo exige consentimiento y alcance (`ContactGrant`), y falla cerrado**. Boy-scout: IPs publicas bloqueadas como LAN, recetas osrframework que instalaban sherlock, 4 copias de `ToolErrorResult`, `from_failure` muerto. Mutmut sobre `contact_gate` y `tool_runner`: supervivientes solo equivalentes, listados en el spec. |
| 2026-12-13 | `source_schema` | `spec/source_schema.md` | `tests/test_source_schema.py` + `tests/properties/test_source_schema_properties.py` | Contrato unico Pydantic para todas las YAML (`check_source` estricto, `repair_source` para archivos en disco), con errores campo/problema/solucion. `SourceRegistry.problems` lista archivos rotos en vez de esconderlos en el log y `catalog()` incluye los desactivados. Doctrina: **una reparacion nunca es mas permisiva que lo escrito**. Boy-scout: `_normalise` + `write_source_file` (190 lineas) borrados; parser `pass_through` inexistente en 6 YAML, `{bucket}`/`{lat}` literales, `hunter_email` duplicada. |
| 2026-12-13 | `user_catalog` | `spec/user_catalog.md` | `tests/test_user_catalog.py` + `tests/properties/test_user_catalog_properties.py` | Catalogo en dos capas (fabrica de solo lectura + `~/.config/estorides/sources`), con editar = copia, restaurar, renombrar, desactivar, exportar y validar. CRUD extraido de `create_app` a `estorides_web_sources.py`. Doctrina: **una key compartida solo viaja al host donde el catalogo de fabrica ya la envia** (cierra el resto de S5). Boy-scout: `a-b`/`a_b` pisaban el mismo archivo, borrar eliminaba archivos multi-documento enteros, las fuentes desactivadas desaparecian del gestor, renombrar dejaba la vieja, y recargar dejaba el catalogo vacio un instante. |
| 2026-12-13 | `tool_catalog` | `spec/tool_catalog.md` | `tests/test_tool_catalog.py` + `tests/properties/test_tool_catalog_properties.py` | `tool_recipes/*.yaml` es la unica fuente de verdad (borrado el set `TOOL_ALLOWLIST` de `config.py`): piso de contacto, opciones prohibidas en cualquier grafia, `web_authorable`. `estorides tool trust <bin>` para programas propios. Doctrina: **confiar en un binario es un acto local, ninguna ruta web lo hace**; shells, interpretes y elevadores nunca son una tool. La misma comprobacion corre al guardar y al ejecutar (`ARG_NOT_ALLOWED`). |
| 2026-12-13 | `declarative_parser` | `spec/declarative_parser.md` | `tests/test_declarative_parser.py` + `tests/properties/test_declarative_parser_properties.py` | Bloque `parse:` (lines, regex, json, jsonl, csv, xml) + `reliability`/`source_type` en la YAML: una tool nueva no toca Python. Regex del operador con presupuesto de 2 s (dependencia `regex`), XML con defusedxml. Borrados los 19 parsers de tools, `output_format` (nadie lo leia) y los mapas `kali_*`; equivalencia probada con 64k salidas antes de borrar. Hallazgos: los parsers de maigret y phoneinfoga nunca coincidian con la salida real; `kali_amass` queda desactivada (amass 5 no imprime resultados y deja un motor corriendo). |
| 2026-12-13 | `kali_pack` | `spec/kali_pack.md` | `tests/test_kali_pack.py` | 19 fuentes nuevas de Kali y salida estructurada en whatweb, wafw00f, dnsrecon y urlcrazy; tipos `cidr` y `mac` (solo van a fuentes que los nombran); `tool_doctor.py` con version y opciones que la tool instalada ya no conoce; `estorides tool doctor` e `install`. Doctrina: **un run con proxy no lanza tools locales**, porque ignoran el proxy y delatan la IP real. Borrados `active_recon.py` (359 lineas que solo usaban sus tests) y su spec. Fixtures grabadas de las tools reales. |
| 2026-12-13 | `profiles` | `spec/profiles.md` | `tests/test_profiles.py` | Investigaciones listas en `profiles/*.yaml` + `~/.config/estorides/profiles` (`estorides run X --profile dominio_pasivo`, `profile` en la API). `ToolLimits(wait_s, should_stop)` llega hasta el proceso: el corte o el Stop matan la tool y se conserva lo impreso. `on_request: true` para las fuentes ruidosas (nuclei, nikto, gobuster...). Doctrina: **un perfil nunca concede contacto, solo lo baja**. Boy-scout: `_execute_source` borrado, `Node.js` ya no es un dominio. |
| 2026-12-13 | `source_trial` | `spec/source_trial.md` | `tests/test_source_trial.py` + `tests/properties/test_source_trial_properties.py` | Editor de fuentes para no programadores en `/admin/sources` (programas y webs, YAML real, errores por campo, probar, importar, exportar, apagar, restaurar), selector de perfil en la página principal y `estorides source new\|validate\|test\|list`. Doctrina: **probar una fuente pasa por las mismas puertas que guardarla y que un run**. Boy-scout: una IPv4 de 7+ dígitos se detectaba como teléfono; estilos inline y tipos inventados fuera del gestor; `graph_bundle.js` fallaba al abrir la página. |
| 2026-12-13 | `user_guide` (cierre del plan Kali + YAML) | — | `tests/test_user_guide.py` | `docs/crear_tu_fuente.md`, skill `estorides-source-author` y sus plantillas al día, README con los números reales. Doctrina: **lo que prometen la guía, la skill y el README lo comprueba un test** (ejemplos, plantillas y cantidades). Boy-scout: el aviso de `bash` mandaba a confiar en un programa que siempre se rechaza. |
| 2026-12-31 | `plate_osint` (patentes multi-país + loop autónomo + LazyOwn) | `spec/plate_osint.md` (new) | `tests/test_plate_osint.py` + `tests/properties/test_plate_osint_properties.py` | Patente de Chile u otro país (`parse_plate`/`normalize_plate`: tabla multi-país, prefijo `CC:`, ambiguos `XX`, 3L3D solo explícito). Tipo `plate` en `detect_query_type`/`validate_query`/`SELECTOR_TYPES`/`target_management`/grafo/fusión. Fuentes `sources/22_vehicle/` (`patenteschile_consulta` keyless, `patenteschile_vehicle`, `boostr_vehicle`, `parser: vehicle` total); scrapeo keyless de la publicación pública `/p/<prefijo>.json` (`plate_web.py`) filtrada a la patente; `requires_key` ahora se incluye si su env está definida aunque `include_paid=False`; `tool_recipes/freedom.yaml` registra el navegador headless (sin evadir CAPTCHA/ClaveÚnica/recaptcha). Extracción estructurada de `plate` y propietario/contacto (claves ES/EN). `PIVOT_POLICY_FULL` pivota `plate/person/org/phone/phone_e164/url`; `PivotEngine` pasa el `query_type` real del lead; CLI `estorides pivot` para el loop; UI detecta patente. LazyOwn: `estorides_plate`, `estorides_intel --world-model` persiste sección allowlisted `osint` en `world_model.json` (feedback grafo + mundo). 24 BDD + 2 properties (1000 ex.). ruff/mypy-strict/bandit limpios. Fallos pre-existentes de HEAD en `test_profiles.py` (kali_amass/spiderfoot) ajenos a este cambio. |

<!-- readmenator-agent-kb-link -->
## Project Knowledge Base (MUST read before coding)

Generated offline by [ReadMenator](https://github.com/grisuno/ReadMenator) (zero-token static analysis). Humans: `KNOWLEDGE_BASE.md`.

0. Memory: `cat readmenator-agent/MEMORY.md` (business rules, workflow, constraints, style, done criteria, session log). Record new decisions with `readmenator . remember "<note>" --kind decision`.
1. Freshness: `readmenator . fresh` (exit 1 means stale: run `readmenator . --rebuild`). Without the CLI, compare `git_commit` in `readmenator-agent/MANIFEST.json` with `git log -1`.
2. Orient: `ls *.md readmenator-agent/ readmenator-wiki/`, then read `readmenator-wiki/index.md` (big picture, communities, god nodes).
3. Locate: `grep -n '<keyword>' readmenator-agent/INDEX*.md readmenator-agent/SYMBOLS*.md` before any `glob` over sources; for questions use `readmenator . ask "<question>"` (GraphRAG, `--global` for overviews).
4. Context: `cat readmenator-agent/KB_<subsystem>.md` for the subsystem you touch.
5. Before editing: `grep -n '<file>' readmenator-agent/GOTCHAS.md readmenator-agent/SECURITY.md` (blast radius, cycles, findings).

Also: `API*.md` (public functions, one line each), `ARCHITECTURE*.md` (dependency pairs), `recipes/*.md` (grounded task steps). Large docs are paged as `NAME_p2.md`, so always grep with `NAME*.md`.

    pip install readmenator && readmenator . --rebuild
<!-- /readmenator-agent-kb-link -->
