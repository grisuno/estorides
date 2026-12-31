# `estorides_core.tool_install`

> Source: [estorides_core/tool_install.py:1](../../estorides_core/tool_install.py#L1) | language `py` | coverage 73.3% | [API index](../index.md)

estorides_core.tool_install =========================== One-click installation for missing Kali/OSINT CLI tools, modelled on the LazyOwn lazyaddon mechanism (`lazyaddons/*.yaml`) and wired into the GUI's results section: when a source fails with ``TOOL_NOT_FOUND`` the UI offers an "Install tool" button that calls this module.

Each installable tool has a YAML recipe in ``tool_recipes/<name>.yaml`` with
the same shape as a LazyOwn lazyaddon:

    name: sherlock
    description: ...
    os: any
    apt: sherlock            # optional: Debian/Kali package name
    pipx: sherlock-project   # optional: PyPI package, installed per user
    git:                     # optional: git + install_command, for real builds
      repo_url: https://github.com/org/tool.git
      install_path: tool
      install_command: make build

Install methods (tried in order when the binary is still missing):

  * `[`apt`](#installrecipe-apt)` — ``run0 apt-get update`` + ``run0 apt-get install -y <pkg>``.
  * `[`pipx`](#installrecipe-pipx)` — ``pipx install <package>`` as the operator, never elevated.
  * ``git`` — ``git clone <repo_url> <install_path>`` (as the operator, no
    elevation) then ``<install_command>`` inside the clone (elevated only
    when it performs a system-wide install, e.g. ``make install``).
    ``pip`` is refused there: third-party packages never run as root.

Privilege elevation
-------------------
Estorides is a GUI app; user management should be graphical. The default
elevator is ``run0`` (systemd's polkit-aware runner) which pops a desktop
authentication prompt instead of demanding a terminal ``sudo`` password.
``sudo`` is used only as a fallback when ``run0`` is unavailable; if the
process is already root no elevator is used at all.

Safety (mirrors tool_runner): every subprocess runs as an argument list — the
trusted, operator-invoked `[`install_command`](#installrecipe-install_command)` is shlex-split and executed
with no shell (shell=False), so a mangled recipe can never smuggle a
subcommand; the binary must still pass the allowlist; output is capped;
every run is time-boxed.

## Contents

- **Classes:** [`InstallRecipe`](#installrecipe), [`InstallResult`](#installresult)
- **Functions:** [`is_valid_recipe_name`](#is_valid_recipe_name), [`is_valid_binary`](#is_valid_binary), [`load_recipe`](#load_recipe), [`recipe_available`](#recipe_available), [`tool_available`](#tool_available), [`list_recipes`](#list_recipes), [`install_tool`](#install_tool), [`main`](#main)

## Type Diagram

```mermaid
classDiagram
    direction LR
    class InstallRecipe
    InstallRecipe : str name
    InstallRecipe : str  None apt
    InstallRecipe : str  None pipx
    InstallRecipe : str  None repo_url
    InstallRecipe : str  None install_path
    InstallRecipe : str  None install_command
    InstallRecipe : str description
    InstallRecipe : has_apt()
    InstallRecipe : has_pipx()
    InstallRecipe : has_git()
    class InstallResult
    InstallResult : str tool_name
    InstallResult : bool success
    InstallResult : str  None method
    InstallResult : str output
    InstallResult : str  None error
    InstallResult : float duration_s
    InstallResult : to_dict()
```

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_tool_install_py__load_recipe(["load_recipe"])
    n_estorides_core_tool_install_py__InstallRecipe(["InstallRecipe"])
    n_estorides_core_tool_install_py__InstallRecipe_has_apt(["InstallRecipe.has_apt"])
    n_estorides_core_tool_install_py__InstallRecipe_has_git(["InstallRecipe.has_git"])
    n_estorides_core_tool_install_py__InstallRecipe_has_pipx(["InstallRecipe.has_pipx"])
    n_estorides_core_tool_install_py__list_recipes(["list_recipes"])
    n_estorides_core_tool_install_py__recipe_available(["recipe_available"])
    n_estorides_core_tool_install_py__tool_available(["tool_available"])
    n_estorides_core_tool_install_py__is_valid_binary(["is_valid_binary"])
    n_estorides_core_tool_install_py__install_tool(["install_tool"])
    n_estorides_core_tool_install_py__InstallResult(["InstallResult"])
    n_estorides_core_tool_install_py__is_valid_recipe_name(["is_valid_recipe_name"])
    n_estorides_core_tool_install_py__main(["main"])
    n_estorides_core_tool_catalog_py__find_tool["tool_catalog.find_tool"]
    n_static_js_graph_force_js__fn["graph_force.fn"]
    n_estorides_core_tool_install_py__load_recipe --> n_estorides_core_tool_install_py__InstallRecipe
    n_estorides_core_tool_install_py__load_recipe --> n_estorides_core_tool_install_py__InstallRecipe_has_apt
    n_estorides_core_tool_install_py__load_recipe --> n_estorides_core_tool_install_py__InstallRecipe_has_git
    n_estorides_core_tool_install_py__load_recipe --> n_estorides_core_tool_install_py__InstallRecipe_has_pipx
    n_estorides_core_tool_install_py__load_recipe --> n_estorides_core_tool_install_py__list_recipes
    n_estorides_core_tool_install_py__recipe_available --> n_estorides_core_tool_install_py__load_recipe
    n_estorides_core_tool_install_py__tool_available --> n_estorides_core_tool_install_py__is_valid_binary
    n_estorides_core_tool_install_py__install_tool --> n_estorides_core_tool_install_py__InstallResult
    n_estorides_core_tool_install_py__install_tool --> n_estorides_core_tool_install_py__is_valid_binary
    n_estorides_core_tool_install_py__install_tool --> n_estorides_core_tool_install_py__is_valid_recipe_name
    n_estorides_core_tool_install_py__install_tool --> n_estorides_core_tool_install_py__list_recipes
    n_estorides_core_tool_install_py__install_tool --> n_estorides_core_tool_install_py__load_recipe
    n_estorides_core_tool_install_py__main --> n_estorides_core_tool_install_py__install_tool
    n_estorides_core_tool_install_py__main --> n_estorides_core_tool_install_py__list_recipes
    n_estorides_core_tool_install_py__install_tool -.-> n_estorides_core_tool_catalog_py__find_tool
    n_estorides_core_tool_install_py__install_tool -.-> n_static_js_graph_force_js__fn
```

## Classes

<a id="installrecipe"></a>

### `InstallRecipe`

`class` `dataclass` | [estorides_core/tool_install.py:93](../../estorides_core/tool_install.py#L93)

Decorators: `@dataclass(frozen=True)`

```python
class InstallRecipe
```

One tool's install recipe, loaded from ``tool_recipes/<name>.yaml``.

Mirrors the LazyOwn lazyaddon ``tool`` block. Methods are tried in the
order `[`apt`](#installrecipe-apt)`, `[`pipx`](#installrecipe-pipx)`, ``git``; at least one must be present.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`name`](#installrecipe-name) | `str` |  |  |
| [`apt`](#installrecipe-apt) | `str \| None` | `None` |  |
| [`pipx`](#installrecipe-pipx) | `str \| None` | `None` |  |
| [`repo_url`](#installrecipe-repo_url) | `str \| None` | `None` |  |
| [`install_path`](#installrecipe-install_path) | `str \| None` | `None` |  |
| [`install_command`](#installrecipe-install_command) | `str \| None` | `None` |  |
| [`description`](#installrecipe-description) | `str` | `''` |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`has_apt`](#installrecipe-has_apt) | method |  |
| [`has_pipx`](#installrecipe-has_pipx) | method |  |
| [`has_git`](#installrecipe-has_git) | method |  |

<a id="installrecipe-has_apt"></a>

#### `InstallRecipe.has_apt`

`method` | [estorides_core/tool_install.py:108](../../estorides_core/tool_install.py#L108)

```python
def has_apt(self) -> bool
```

**Returns:** `bool`

*Called by:* [`load_recipe`](#load_recipe)

<a id="installrecipe-has_pipx"></a>

#### `InstallRecipe.has_pipx`

`method` | [estorides_core/tool_install.py:111](../../estorides_core/tool_install.py#L111)

```python
def has_pipx(self) -> bool
```

**Returns:** `bool`

*Called by:* [`load_recipe`](#load_recipe)

<a id="installrecipe-has_git"></a>

#### `InstallRecipe.has_git`

`method` | [estorides_core/tool_install.py:114](../../estorides_core/tool_install.py#L114)

```python
def has_git(self) -> bool
```

**Returns:** `bool`

*Called by:* [`load_recipe`](#load_recipe)

---

<a id="installresult"></a>

### `InstallResult`

`class` `dataclass` | [estorides_core/tool_install.py:119](../../estorides_core/tool_install.py#L119)

Decorators: `@dataclass(frozen=True)`

```python
class InstallResult
```

Outcome of one `[`install_tool`](#install_tool)` invocation.

Failures are values.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`tool_name`](#installresult-tool_name) | `str` |  |  |
| [`success`](#installresult-success) | `bool` |  |  |
| [`method`](#installresult-method) | `str \| None` |  |  |
| [`output`](#installresult-output) | `str` |  |  |
| [`error`](#installresult-error) | `str \| None` | `None` |  |
| [`duration_s`](#installresult-duration_s) | `float` | `0.0` |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`to_dict`](#installresult-to_dict) | method |  |

<a id="installresult-to_dict"></a>

#### `InstallResult.to_dict`

`method` | [estorides_core/tool_install.py:129](../../estorides_core/tool_install.py#L129)

```python
def to_dict(self) -> dict[str, Any]
```

**Returns:** `dict[str, Any]`

---

## Functions

<a id="is_valid_recipe_name"></a>

### `is_valid_recipe_name`

`function` | [estorides_core/tool_install.py:187](../../estorides_core/tool_install.py#L187)

```python
def is_valid_recipe_name(name: object) -> bool
```

True when `[`name`](#installrecipe-name)` is a safe recipe/tool identifier (no separators).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `object` |  |  |

**Returns:** `bool`

*Called by:* [`install_tool`](#install_tool), [`api_tool_install`](estorides_web_tools.py.md#api_tool_install)

---

<a id="is_valid_binary"></a>

### `is_valid_binary`

`function` | [estorides_core/tool_install.py:192](../../estorides_core/tool_install.py#L192)

```python
def is_valid_binary(name: object) -> bool
```

True when `[`name`](#installrecipe-name)` is a plausible bare binary name (no path).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `object` |  |  |

**Returns:** `bool`

*Called by:* [`install_tool`](#install_tool), [`tool_available`](#tool_available), [`api_tool_install`](estorides_web_tools.py.md#api_tool_install)

---

<a id="load_recipe"></a>

### `load_recipe`

`function` | [estorides_core/tool_install.py:241](../../estorides_core/tool_install.py#L241)

```python
def load_recipe(name: str) -> InstallRecipe | None
```

Load a tool recipe from ``tool_recipes/<name>.yaml`` (or ``None``).

A malformed recipe is logged and treated as absent so one bad file can
never break the whole registry. An invalid (traversal) name is likewise
treated as absent so a hostile ``<name>`` URL segment can never cause a
filesystem read outside `[`TOOL_RECIPES_DIR`](estorides_core.config.py.md#tool_recipes_dir)`. Names outside the shipped
recipe allowlist are treated as absent before any path is built
(CodeQL #48/#49/#52): only directory-listed stems ever reach the
filesystem.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `InstallRecipe | None`

*Calls:* [`InstallRecipe`](#installrecipe), [`InstallRecipe.has_apt`](#installrecipe-has_apt), [`InstallRecipe.has_git`](#installrecipe-has_git), [`InstallRecipe.has_pipx`](#installrecipe-has_pipx), [`list_recipes`](#list_recipes)

*Called by:* [`install_tool`](#install_tool), [`recipe_available`](#recipe_available)

---

<a id="recipe_available"></a>

### `recipe_available`

`function` | [estorides_core/tool_install.py:291](../../estorides_core/tool_install.py#L291)

```python
def recipe_available(name: str) -> bool
```

True when a recipe exists for `[`name`](#installrecipe-name)` (the UI gates the button on this).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `bool`

*Calls:* [`load_recipe`](#load_recipe)

*Called by:* [`doctor`](estorides_core.tool_doctor.py.md#doctor), [`api_tool_install`](estorides_web_tools.py.md#api_tool_install), [`api_tools_catalog`](estorides_web_tools.py.md#api_tools_catalog)

---

<a id="tool_available"></a>

### `tool_available`

`function` | [estorides_core/tool_install.py:296](../../estorides_core/tool_install.py#L296)

```python
def tool_available(binary: str) -> bool
```

True when the binary resolves on PATH (mirrors system_app_sources).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `binary` | `str` |  |  |

**Returns:** `bool`

*Calls:* [`is_valid_binary`](#is_valid_binary)

*Called by:* [`doctor`](estorides_core.tool_doctor.py.md#doctor), [`api_tool_help`](estorides_web_tools.py.md#api_tool_help), [`api_tools_catalog`](estorides_web_tools.py.md#api_tools_catalog), [`api_tools_list`](estorides_web_tools.py.md#api_tools_list)

---

<a id="list_recipes"></a>

### `list_recipes`

`function` | [estorides_core/tool_install.py:307](../../estorides_core/tool_install.py#L307)

```python
def list_recipes() -> list[str]
```

Names of all tool recipe files, the operator's included (sorted).

**Returns:** `list[str]`

*Called by:* [`install_tool`](#install_tool), [`load_recipe`](#load_recipe), [`main`](#main), [`api_tools_list`](estorides_web_tools.py.md#api_tools_list)

---

<a id="install_tool"></a>

### `install_tool`

`function` | [estorides_core/tool_install.py:378](../../estorides_core/tool_install.py#L378)

```python
def install_tool(tool_name: str, *, binary: str | None = None, force: bool = False) -> InstallResult
```

Install a missing tool from its recipe (if any).

If `[`binary`](estorides_core.tool_catalog.py.md#toolspec-binary)` is given (the executable name from ``meta.tool_binary``),
the install is skipped when it already resolves on PATH unless ``force``.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `tool_name` | `str` |  |  |
| `binary` | `str \| None` | `None` |  |
| `force` | `bool` | `False` |  |

**Returns:** `InstallResult`

*Calls:* [`find_tool`](estorides_core.tool_catalog.py.md#find_tool), [`InstallResult`](#installresult), [`is_valid_binary`](#is_valid_binary), [`is_valid_recipe_name`](#is_valid_recipe_name), [`list_recipes`](#list_recipes), [`load_recipe`](#load_recipe), [`fn`](static.js.graph_force.js.md#fn)

*Called by:* [`cmd_tool_install`](estorides_cli_catalog.py.md#cmd_tool_install), [`main`](#main), [`api_tool_install`](estorides_web_tools.py.md#api_tool_install)

---

<a id="main"></a>

### `main`

`function` | [estorides_core/tool_install.py:482](../../estorides_core/tool_install.py#L482)

```python
def main(argv: list[str] | None = None) -> int
```

Minimal CLI: ``python -m estorides_core.tool_install <tool> [--force]``.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `argv` | `list[str] \| None` | `None` |  |

**Returns:** `int`

*Calls:* [`install_tool`](#install_tool), [`list_recipes`](#list_recipes)

---
