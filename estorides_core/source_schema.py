"""
estorides_core.source_schema
============================
The one contract for source YAMLs, with errors a non-programmer can act on.

``check_source`` is strict (editor, CLI, tests). ``repair_source`` is for
files already on disk: harmless mistakes get a safe value, never a more
permissive one, and stay listed. Pure module: no I/O, never raises on YAML
or JSON values. See ``spec/source_schema.md``.
"""
from __future__ import annotations

import difflib
import re
import reprlib
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass
from typing import Annotated, Any, Literal, NamedTuple
from urllib.parse import urlsplit

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Discriminator,
    Field,
    Tag,
    ValidationError,
    ValidationInfo,
    field_validator,
)
from pydantic_core import ErrorDetails, PydanticCustomError

from .config import (
    CONTACT_ACTIVE,
    CONTACT_LEVELS,
    DEFAULT_CONTACT,
    SOURCE_KEY_ENV_PREFIX,
    TEMPLATE_ENVS,
    is_allowed_key_env,
)
from .declarative_parser import ParseSpec
from .parsers import PARSERS
from .tool_runner import SHELL_METACHAR_RE

__all__ = [
    "SELECTOR_TYPES", "EntryModel", "SourceCheck", "SourceInvalid", "SourceIssue",
    "check_contact", "check_name", "check_selectors", "check_source", "compact_source", "explain", "repair_source", "source_json_schema",
]

KIND_HTTP = "http_api"
KIND_TOOL = "system_app"
DEFAULT_CATEGORY = "00. Misc"
DEFAULT_PARSER = "raw_text"
DEFAULT_TOOL_TIMEOUT = 300
_MAX_TEXT = 500
_MAX_URL = 2048
_MAX_ITEMS = 64

# What a source may declare in `applies_to`: every type the engine detects,
# the aliases that expand to them, and `any`.
SELECTOR_TYPES: frozenset[str] = frozenset({
    "any", "asn", "btc", "btc_address", "cidr", "coordinates", "cve", "domain", "email", "eth", "eth_address",
    "ghsa", "handle", "hash", "ip", "ipv4", "ipv6", "keyword", "mac", "md5", "org", "person", "phone",
    "phone_e164", "plate", "sha1", "sha256", "url", "user_agent", "username",
})

_PLACEHOLDER_RE = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")
_HTTP_PLACEHOLDERS = frozenset({"query", "api_key", "lat", "lon"}) | {e.lower() for e in TEMPLATE_ENVS}
_TOOL_PLACEHOLDERS = frozenset({"query", "outdir"})
_OUTDIR_PREFIX = "{outdir}/"

_repr = reprlib.Repr()
_repr.maxstring = _repr.maxother = _repr.maxlong = 60
_repr.maxlist = _repr.maxdict = 3


@dataclass(frozen=True)
class SourceIssue:
    """One problem, in words: which field, what is wrong, how to fix it."""

    field: str
    problem: str
    fix: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


class SourceCheck(NamedTuple):
    """`source` is the normalised dict, or None when it cannot be used."""

    source: dict[str, Any] | None
    issues: tuple[SourceIssue, ...]


class SourceInvalid(ValueError):
    """Raised by writers; carries the issues for the interface to show."""

    def __init__(self, issues: Iterable[SourceIssue]) -> None:
        self.issues = tuple(issues)
        super().__init__("; ".join(f"{i.field}: {i.problem}" for i in self.issues))


# ------------------------------------------------------------- validators ----
def _bad(problem: str, fix: str) -> PydanticCustomError:
    return PydanticCustomError("estorides", "{problem}", {"problem": problem, "fix": fix})


def _did_you_mean(value: object, options: Iterable[str]) -> str:
    known = sorted(options)
    close = difflib.get_close_matches(str(value)[:60], known, n=1)
    if close:
        return f"Did you mean {close[0]!r}?"
    return "Use one of: " + ", ".join(known) if len(known) <= 30 else "See the list of known names."


def _one_of(options: Iterable[str]) -> Callable[[str], str]:
    known = frozenset(options)

    def check(value: str) -> str:
        if value not in known:
            raise _bad(f"unknown value {_repr.repr(value)}", _did_you_mean(value, known))
        return value

    return check


def _split_commas(value: object) -> object:
    return [p.strip() for p in value.split(",") if p.strip()] if isinstance(value, str) else value


def _check_placeholders(text: str, allowed: frozenset[str]) -> None:
    for name in _PLACEHOLDER_RE.findall(text):
        if name not in allowed:
            raise _bad(f"unknown placeholder {_repr.repr('{' + name + '}')}",
                       "Use one of: " + ", ".join(f"{{{p}}}" for p in sorted(allowed)))


def _http_value(value: object) -> object:
    for item in value if isinstance(value, list) else [value]:
        if isinstance(item, str):
            _check_placeholders(item, _HTTP_PLACEHOLDERS)
        elif not isinstance(item, (int, float)):
            raise _bad("must be text or a number", "Write a single value, in quotes if it is text.")
    return value


_Names = Annotated[list[str], Field(max_length=_MAX_ITEMS), BeforeValidator(_split_commas)]
_Templates = Annotated[dict[str, Annotated[Any, AfterValidator(_http_value)]], Field(max_length=_MAX_ITEMS)]


def check_name(value: str) -> str:
    """Names double as file names, for sources and profiles."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9_]{0,63}", value):
        slug = re.sub(r"[^a-z0-9]+", "_", value.lower()[:64]).strip("_") or "my_source"
        raise _bad("may only have lowercase letters, numbers and _", f"Write for example: {slug}")
    return value


def check_selectors(value: list[str]) -> list[str]:
    """Target types of an ``applies_to`` list."""
    if not value:
        raise _bad("is empty", "Write the target types, or any")
    return [_one_of(SELECTOR_TYPES)(v) for v in value]


check_contact = _one_of(CONTACT_LEVELS)


class EntryModel(BaseModel):
    """A block of a YAML written by a person: exact types, no unknown fields."""

    model_config = ConfigDict(strict=True, extra="forbid")


class _HttpTool(EntryModel):
    url: str = Field(description="Address to fetch. {query} is replaced by the target.")
    method: Literal["GET", "POST", "HEAD"] = "GET"
    headers: _Templates | None = None
    params: _Templates | None = Field(default=None, description="Values after ? in the URL.")
    body: _Templates | None = Field(default=None, description="JSON sent with POST.")

    @field_validator("url")
    @classmethod
    def _url(cls, value: str) -> str:
        try:
            parts = urlsplit(value)
        except ValueError:
            parts = urlsplit("")
        if parts.scheme not in ("http", "https") or not parts.netloc or len(value) > _MAX_URL:
            raise _bad("is not a web address", "Write it in full, starting with https://")
        _check_placeholders(value, _HTTP_PLACEHOLDERS)
        return value


class _SystemTool(EntryModel):
    binary: str = Field(description="Name of the program, without a path.")
    args: list[str] = Field(default_factory=list, max_length=_MAX_ITEMS, description="One item per argument; {query} is the target.")
    output_file: str | None = Field(default=None, description="File the tool writes, inside {outdir}.")
    report_args: list[str] | None = Field(
        default=None, max_length=_MAX_ITEMS,
        description="Second call to the same program that prints the results, for tools that keep them in a database.")
    timeout: int = Field(default=DEFAULT_TOOL_TIMEOUT, ge=1, le=3600, description="Seconds.")

    @field_validator("binary")
    @classmethod
    def _binary(cls, value: str) -> str:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,63}", value):
            raise _bad("must be a program name without a path", "Write for example: nmap")
        return value

    @field_validator("args", "report_args")
    @classmethod
    def _args(cls, value: list[str]) -> list[str]:
        for arg in value:
            _check_placeholders(arg, _TOOL_PLACEHOLDERS)
            if SHELL_METACHAR_RE.search(arg):
                raise _bad(f"{_repr.repr(arg)} has a character that is not allowed",
                           "Remove ; | ` $ ( ) and line breaks. Commands are not run through a shell.")
        if value and not any("{query}" in arg for arg in value):
            raise _bad("the target is never passed to the tool", 'Add "{query}" where the target goes.')
        return value

    @field_validator("output_file")
    @classmethod
    def _output_file(cls, value: str) -> str:
        _check_placeholders(value, _TOOL_PLACEHOLDERS)
        if not value.startswith(_OUTDIR_PREFIX) or ".." in value.split("/"):
            raise _bad("must be inside the private folder of the run", 'Write for example: "{outdir}/result.xml"')
        return value


class _Pagination(EntryModel):
    strategy: Literal["", "page", "offset", "cursor"] = ""
    param: str = "page"
    page_size: int = Field(default=0, ge=0, le=10_000)
    max_pages: int = Field(default=10, ge=1, le=100)
    cursor_param: str = "cursor"
    cursor_path: str = "next"
    response_list_path: str = ""
    offset_param: str = "offset"
    limit_param: str = "limit"


def _tool_tag(value: object) -> str | None:
    """Pick the tool shape; None (an error) when it is neither or both."""
    if isinstance(value, BaseModel):  # asked again when serialising
        return KIND_HTTP if isinstance(value, _HttpTool) else KIND_TOOL
    if isinstance(value, dict):
        http = any(k in _HttpTool.model_fields for k in value)
        local = any(k in _SystemTool.model_fields for k in value)
        if http != local:
            return KIND_HTTP if http else KIND_TOOL
    return None


class _Source(EntryModel):
    name: str = Field(description="Unique name: lowercase letters, numbers and _.")
    description: str = Field(default="", max_length=_MAX_TEXT)
    category: str = Field(min_length=1, max_length=80, description='Like "20. System Tools (Kali)".')
    os: Annotated[str, AfterValidator(_one_of(("any", "linux", "darwin", "windows")))] = "any"
    tool: Annotated[
        Annotated[_HttpTool, Tag(KIND_HTTP)] | Annotated[_SystemTool, Tag(KIND_TOOL)],
        Discriminator(_tool_tag),
    ] = Field(description="Either a web request (url) or a local program (binary).")
    kind: str = Field(default="", validate_default=True)
    enabled: bool = True
    on_request: bool = Field(default=False, description="Run only when a profile or the operator names it.")
    requires_key: bool = False
    key_env: str | None = Field(
        default=None, validate_default=True,
        description=f"Environment variable with the API key, like {SOURCE_KEY_ENV_PREFIX}MYSITE.")
    contact: Annotated[str, AfterValidator(check_contact)] = Field(
        default=DEFAULT_CONTACT,
        description="none: never touches the target. broker: a third party does. active: it connects to it.")
    logs_queries: bool = False
    parser: Annotated[str, AfterValidator(_one_of(PARSERS))] = DEFAULT_PARSER
    parse: ParseSpec | None = Field(default=None, description="How to read the output, instead of parser.")
    reliability: Literal["A", "B", "C", "D", "E", "F"] | None = Field(
        default=None, description="A: official record ... F: not reliable.")
    source_type: Literal["primary", "secondary", "tertiary"] | None = Field(
        default=None, description="primary: the original record. secondary: collects them. tertiary: the rest.")
    entity_hints: _Names = Field(default_factory=list)
    applies_to: _Names = Field(
        default_factory=lambda: ["any"], validate_default=True, description="Target types this source accepts.")
    pagination: _Pagination | None = None

    _name = field_validator("name")(check_name)
    _applies_to = field_validator("applies_to")(check_selectors)

    @field_validator("applies_to")
    @classmethod
    def _points_only(cls, value: list[str], info: ValidationInfo) -> list[str]:
        tool = info.data.get("tool")
        if isinstance(tool, _HttpTool) and value != ["coordinates"]:
            text = str(tool.model_dump())
            if "{lat}" in text or "{lon}" in text:
                raise _bad("must be only coordinates, because the address uses {lat} or {lon}",
                           "Write applies_to: [coordinates]")
        return value

    @field_validator("kind")
    @classmethod
    def _kind(cls, value: str, info: ValidationInfo) -> str:
        tool = info.data.get("tool")
        if tool is None:  # already reported
            return value
        actual = KIND_TOOL if isinstance(tool, _SystemTool) else KIND_HTTP
        if value not in ("", actual):
            raise _bad(f"{_repr.repr(value)} does not match the tool block", f"Remove this line or write {actual}")
        return actual

    @field_validator("key_env")
    @classmethod
    def _key_env(cls, value: str | None, info: ValidationInfo) -> str | None:
        if value is None:
            if info.data.get("requires_key"):
                raise _bad("is missing, and the source needs a key",
                           f"Name the environment variable, like {SOURCE_KEY_ENV_PREFIX}MYSITE")
        elif not is_allowed_key_env(value):
            raise _bad(f"{_repr.repr(value)} is not a variable sources may read",
                       f"Name it {SOURCE_KEY_ENV_PREFIX}<NAME>")
        return value

    @field_validator("parse")
    @classmethod
    def _one_reader(cls, value: ParseSpec | None, info: ValidationInfo) -> ParseSpec | None:
        if value is not None and info.data.get("parser", DEFAULT_PARSER) != DEFAULT_PARSER:
            raise _bad("cannot be used together with parser", "Keep only one of them.")
        return value


# ------------------------------------------------------------- explaining ----
_FIXES: dict[str, tuple[str, str]] = {
    "missing": ("is missing", "Add this field."),
    "string_type": ("must be text", "Write it in quotes."),
    "string_too_short": ("is empty", "Write a value."),
    "string_too_long": ("is too long", "Shorten it."),
    "bool_type": ("must be true or false", "Write true or false, without quotes."),
    "int_type": ("must be a whole number", "Write a number without quotes."),
    "list_type": ("must be a list", 'Write it like ["a", "b"]'),
    "dict_type": ("must be a block of name: value lines", "Indent the lines under this field."),
    "union_tag_not_found": (
        "must have either url (a web request) or binary (a local program)",
        "Keep only the fields of one of them."),
    "model_type": ("must be a block of name: value lines", "Indent the lines under this field."),
    "model_attributes_type": ("must be a block of name: value lines", "Indent the lines under this field."),
}
_MODELS: dict[str, type[BaseModel]] = {
    KIND_HTTP: _HttpTool, KIND_TOOL: _SystemTool, "pagination": _Pagination, "parse": ParseSpec}
_NOT_A_MAPPING = SourceIssue(
    "(file)", "is not a source", "Start with name: and one field per line.")


def _path(error: ErrorDetails) -> tuple[str, ...]:
    """Field path as written by the user: no union tags, no list positions."""
    out: list[str] = []
    for i, part in enumerate(error["loc"]):
        if isinstance(part, int):
            break
        if not (i == 1 and out == ["tool"] and part in (KIND_HTTP, KIND_TOOL)):
            out.append(part)
    return tuple(out)


def _label(path: tuple[str, ...]) -> str:
    return ".".join(p if re.fullmatch(r"[\w-]{1,64}", p) else _repr.repr(p) for p in path)


def _explain(error: ErrorDetails, root: type[BaseModel]) -> SourceIssue:
    path, kind = _path(error), error["type"]
    if kind == "estorides":
        return SourceIssue(_label(path), error["ctx"]["problem"], error["ctx"]["fix"])
    if kind == "extra_forbidden":
        parent = next((_MODELS[str(p)] for p in reversed(error["loc"][:-1]) if p in _MODELS), root)
        return SourceIssue(_label(path), "is not a known field", _did_you_mean(path[-1], parent.model_fields))
    if kind in _FIXES:
        return SourceIssue(_label(path), *_FIXES[kind])
    # Remaining types (choices, ranges, odd keys) have readable messages of
    # their own, made from the schema and never from the input.
    return SourceIssue(_label(path) or "(file)", "is not valid", error["msg"])


def _drop_blank(raw: dict[Any, Any]) -> dict[Any, Any]:
    """A blank YAML field means "not set", at both levels."""
    return {
        k: {tk: tv for tk, tv in v.items() if tv is not None} if k == "tool" and isinstance(v, dict) else v
        for k, v in raw.items() if v is not None
    }


def _validate(raw: dict[Any, Any]) -> tuple[dict[str, Any] | None, list[ErrorDetails]]:
    try:
        model = _Source.model_validate(_drop_blank(raw))
    except ValidationError as exc:
        return None, exc.errors(include_url=False, include_input=False)
    source = model.model_dump()
    source["tool"] = {k: v for k, v in source["tool"].items() if v is not None}
    source["pagination"] = (
        model.pagination.model_dump(exclude_unset=True) if model.pagination else {})
    source["parse"] = model.parse.model_dump(exclude_unset=True) if model.parse else None
    return source, []


def _issues(errors: Iterable[ErrorDetails], root: type[BaseModel] = _Source) -> tuple[SourceIssue, ...]:
    """One issue per field: several bad items of a list are one mistake."""
    seen: dict[str, SourceIssue] = {}
    for error in errors:
        issue = _explain(error, root)
        seen.setdefault(issue.field, issue)
    return tuple(seen.values())


def explain(exc: ValidationError, model: type[BaseModel]) -> tuple[SourceIssue, ...]:
    """The issues of any other file kind validated with an `EntryModel`."""
    return _issues(exc.errors(include_url=False, include_input=False), model)


# ------------------------------------------------------------- public API ----
def check_source(raw: object) -> SourceCheck:
    """Validate strictly. `source` is set only when there are no issues."""
    if not isinstance(raw, dict):
        return SourceCheck(None, (_NOT_A_MAPPING,))
    source, errors = _validate(raw)
    return SourceCheck(source, _issues(errors))


_SAFE_VALUES: dict[tuple[str, ...], object] = {
    ("category",): DEFAULT_CATEGORY,
    ("contact",): CONTACT_ACTIVE,
    ("kind",): None,
    ("parser",): DEFAULT_PARSER,
    ("tool", "args"): [],
    ("reliability",): None,
    ("source_type",): None,
    ("tool", "output_file"): None,
    ("tool", "report_args"): None,
}


def repair_source(raw: object) -> SourceCheck:
    """Like `check_source`, but known harmless mistakes get a safe value."""
    if not isinstance(raw, dict):
        return SourceCheck(None, (_NOT_A_MAPPING,))
    source, errors = _validate(raw)
    if source is not None:
        return SourceCheck(source, ())
    issues = _issues(errors)
    fixed = _drop_blank(raw)
    for error in errors:
        path = _path(error)
        if path[:1] == ("parse",):  # the generic reader still finds entities
            fixed.pop("parse", None)
            continue
        node = fixed
        for key in path[:-1]:
            node = node[key]
        if path in _SAFE_VALUES:
            node[path[-1]] = _SAFE_VALUES[path]
        elif error["type"] == "extra_forbidden":
            del node[path[-1]]
            # A misspelt `contact` must not leave a target-touching source passive.
            if len(path) == 1 and difflib.get_close_matches(path[0], ["contact"]):
                fixed["contact"] = CONTACT_ACTIVE
        else:
            return SourceCheck(None, issues)
    return SourceCheck(_validate(fixed)[0], issues)


def compact_source(source: dict[str, Any]) -> dict[str, Any]:
    """The YAML a person would write: no field that just repeats a default."""
    always = {"kind", "enabled", "contact", "applies_to"}
    defaults = {n: f.get_default(call_default_factory=True) for n, f in _Source.model_fields.items()
                if not f.is_required()}
    defaults["pagination"] = {}
    return {k: v for k, v in source.items() if k in always or k not in defaults or v != defaults[k]}


def source_json_schema() -> dict[str, Any]:
    """JSON Schema, for autocompletion in editors."""
    return _Source.model_json_schema()
