# `static/js/source_manager.js`

> Source: [static/js/source_manager.js:1](../../static/js/source_manager.js#L1) | language `js` | coverage 14.5% | [API index](../index.md)

Sources page.

The server validates everything: this file only draws the form,

## Contents

- **Functions:** [`el`](#el), [`api`](#api), [`say`](#say), [`sentence`](#sentence), [`isLocal`](#islocal), [`prune`](#prune), [`toLines`](#tolines), [`readValue`](#readvalue), [`fromLines`](#fromlines), [`key`](#key), [`listFrom`](#listfrom), [`loadList`](#loadlist), [`drawList`](#drawlist), [`leave`](#leave), [`open`](#open), [`strip`](#strip), [`create`](#create), [`start`](#start), [`drawHead`](#drawhead), [`changed`](#changed), [`check`](#check), [`outgoing`](#outgoing), [`drawIssues`](#drawissues), [`field`](#field), [`input`](#input), [`area`](#area), [`choose`](#choose), [`section`](#section), [`drawForm`](#drawform), [`basics`](#basics), [`program`](#program), [`website`](#website), [`block`](#block), [`target`](#target), [`reading`](#reading), [`trust`](#trust), [`put`](#put), [`guarded`](#guarded), [`reopen`](#reopen), [`url`](#url), [`save`](#save), [`toggle`](#toggle), [`remove`](#remove), [`exportYaml`](#exportyaml), [`importYaml`](#importyaml), [`waiting`](#waiting), [`test`](#test), [`preview`](#preview), [`drawTrial`](#drawtrial), [`table`](#table), [`cell`](#cell), [`showHelp`](#showhelp), [`install`](#install), [`loadTools`](#loadtools)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_static_js_source_manager_js__toLines(["toLines"])
    n_static_js_source_manager_js__readValue(["readValue"])
    n_static_js_source_manager_js__fromLines(["fromLines"])
    n_static_js_source_manager_js__loadList(["loadList"])
    n_static_js_source_manager_js__api(["api"])
    n_static_js_source_manager_js__drawList(["drawList"])
    n_static_js_source_manager_js__el(["el"])
    n_static_js_source_manager_js__sentence(["sentence"])
    n_static_js_source_manager_js__open(["open"])
    n_static_js_source_manager_js__leave(["leave"])
    n_static_js_source_manager_js__start(["start"])
    n_static_js_source_manager_js__strip(["strip"])
    n_static_js_source_manager_js__prune(["prune"])
    n_static_js_source_manager_js__create(["create"])
    n_static_js_source_manager_js__check(["check"])
    n_static_js_source_manager_js__drawForm(["drawForm"])
    n_static_js_source_manager_js__drawHead(["drawHead"])
    n_static_js_source_manager_js__say(["say"])
    n_static_js_source_manager_js__changed(["changed"])
    n_static_js_source_manager_js__drawIssues(["drawIssues"])
    n_static_js_source_manager_js__toLines --> n_static_js_source_manager_js__readValue
    n_static_js_source_manager_js__fromLines --> n_static_js_source_manager_js__readValue
    n_static_js_source_manager_js__loadList --> n_static_js_source_manager_js__api
    n_static_js_source_manager_js__loadList --> n_static_js_source_manager_js__drawList
    n_static_js_source_manager_js__loadList --> n_static_js_source_manager_js__el
    n_static_js_source_manager_js__loadList --> n_static_js_source_manager_js__sentence
    n_static_js_source_manager_js__drawList --> n_static_js_source_manager_js__el
    n_static_js_source_manager_js__open --> n_static_js_source_manager_js__leave
    n_static_js_source_manager_js__open --> n_static_js_source_manager_js__start
    n_static_js_source_manager_js__open --> n_static_js_source_manager_js__strip
    n_static_js_source_manager_js__strip --> n_static_js_source_manager_js__prune
    n_static_js_source_manager_js__create --> n_static_js_source_manager_js__leave
    n_static_js_source_manager_js__create --> n_static_js_source_manager_js__start
    n_static_js_source_manager_js__start --> n_static_js_source_manager_js__check
    n_static_js_source_manager_js__start --> n_static_js_source_manager_js__drawForm
    n_static_js_source_manager_js__start --> n_static_js_source_manager_js__drawHead
    n_static_js_source_manager_js__start --> n_static_js_source_manager_js__drawList
    n_static_js_source_manager_js__start --> n_static_js_source_manager_js__say
    n_static_js_source_manager_js__changed --> n_static_js_source_manager_js__check
    n_static_js_source_manager_js__changed --> n_static_js_source_manager_js__drawForm
    n_static_js_source_manager_js__changed --> n_static_js_source_manager_js__say
    n_static_js_source_manager_js__check --> n_static_js_source_manager_js__api
    n_static_js_source_manager_js__check --> n_static_js_source_manager_js__drawForm
    n_static_js_source_manager_js__check --> n_static_js_source_manager_js__drawIssues
```

## Functions

<a id="el"></a>

### `el`

`function` | [static/js/source_manager.js:44](../../static/js/source_manager.js#L44)

```javascript
function el(tag, props, ...children)
```

------------------------------------------------------------ helpers

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `tag` |  |  |  |
| `props` |  |  |  |
| `children` |  |  |  |

*Called by:* [`area`](#area), [`basics`](#basics), [`choose`](#choose), [`drawIssues`](#drawissues), [`drawList`](#drawlist), [`drawTrial`](#drawtrial), [`exportYaml`](#exportyaml), [`field`](#field), [`input`](#input), [`loadList`](#loadlist), [`program`](#program), [`section`](#section) and 5 more

---

<a id="api"></a>

### `api`

`function` `async` | [static/js/source_manager.js:55](../../static/js/source_manager.js#L55)

```javascript
async function api(url, method, body)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `url` |  |  |  |
| `method` |  |  |  |
| `body` |  |  |  |

*Called by:* [`check`](#check), [`install`](#install), [`loadList`](#loadlist), [`preview`](#preview), [`remove`](#remove), [`save`](#save), [`showHelp`](#showhelp), [`test`](#test), [`toggle`](#toggle)

---

<a id="say"></a>

### `say`

`function` | [static/js/source_manager.js:69](../../static/js/source_manager.js#L69)

```javascript
function say(text, kind)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `text` |  |  |  |
| `kind` |  |  |  |

*Called by:* [`changed`](#changed), [`check`](#check), [`drawIssues`](#drawissues), [`guarded`](#guarded), [`importYaml`](#importyaml), [`install`](#install), [`reopen`](#reopen), [`start`](#start)

---

<a id="sentence"></a>

### `sentence`

`function` `const` | [static/js/source_manager.js:76](../../static/js/source_manager.js#L76)

```javascript
const sentence = (issue) => issue.problem + '. ' + issue.fix;
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `issue` |  |  |  |

*Called by:* [`drawIssues`](#drawissues), [`guarded`](#guarded), [`loadList`](#loadlist)

---

<a id="islocal"></a>

### `isLocal`

`function` `const` | [static/js/source_manager.js:77](../../static/js/source_manager.js#L77)

```javascript
const isLocal = () => 'binary' in draft.tool;
```

*Called by:* [`basics`](#basics), [`drawForm`](#drawform), [`outgoing`](#outgoing)

---

<a id="prune"></a>

### `prune`

`function` | [static/js/source_manager.js:79](../../static/js/source_manager.js#L79)

```javascript
function prune(object)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `object` |  |  |  |

*Called by:* [`outgoing`](#outgoing), [`strip`](#strip)

---

<a id="tolines"></a>

### `toLines`

`function` | [static/js/source_manager.js:89](../../static/js/source_manager.js#L89)

```javascript
function toLines(object)
```

`name: value` lines.

Text that would read as a number keeps its quotes.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `object` |  |  |  |

*Calls:* [`readValue`](#readvalue)

*Called by:* [`block`](#block)

---

<a id="readvalue"></a>

### `readValue`

`function` | [static/js/source_manager.js:95](../../static/js/source_manager.js#L95)

```javascript
function readValue(text)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `text` |  |  |  |

*Called by:* [`fromLines`](#fromlines), [`toLines`](#tolines)

---

<a id="fromlines"></a>

### `fromLines`

`function` | [static/js/source_manager.js:99](../../static/js/source_manager.js#L99)

```javascript
function fromLines(text, raw)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `text` |  |  |  |
| `raw` |  |  |  |

*Calls:* [`readValue`](#readvalue)

*Called by:* [`block`](#block), [`reading`](#reading)

---

<a id="key"></a>

### `key`

`function` `const` | [static/js/source_manager.js:103](../../static/js/source_manager.js#L103)

```javascript
const key = (cut < 0 ? line : line.slice(0, cut)).trim();
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `cut < 0 ? line` | `line.slice(0, cut)` |  |  |

*Called by:* [`website`](#website)

---

<a id="listfrom"></a>

### `listFrom`

`function` `const` | [static/js/source_manager.js:109](../../static/js/source_manager.js#L109)

```javascript
const listFrom = (text) => text.split('\n').map((line) => line.trim()).filter(Boolean);
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `text` |  |  |  |

*Called by:* [`program`](#program), [`reading`](#reading)

---

<a id="loadlist"></a>

### `loadList`

`function` `async` | [static/js/source_manager.js:112](../../static/js/source_manager.js#L112)

```javascript
async function loadList()
```

---------------------------------------------------------------- list

*Calls:* [`api`](#api), [`drawList`](#drawlist), [`el`](#el), [`sentence`](#sentence)

*Called by:* [`reopen`](#reopen)

---

<a id="drawlist"></a>

### `drawList`

`function` | [static/js/source_manager.js:127](../../static/js/source_manager.js#L127)

```javascript
function drawList()
```

*Calls:* [`el`](#el)

*Called by:* [`loadList`](#loadlist), [`start`](#start)

---

<a id="leave"></a>

### `leave`

`function` `const` | [static/js/source_manager.js:156](../../static/js/source_manager.js#L156)

```javascript
const leave = () => !dirty || window.confirm('Discard the changes you have not saved?');
```

-------------------------------------------------------------- editor

*Called by:* [`create`](#create), [`importYaml`](#importyaml), [`open`](#open), [`toggle`](#toggle)

---

<a id="open"></a>

### `open`

`function` | [static/js/source_manager.js:158](../../static/js/source_manager.js#L158)

```javascript
function open(source)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` |  |  |  |

*Calls:* [`leave`](#leave), [`start`](#start), [`strip`](#strip)

---

<a id="strip"></a>

### `strip`

`function` | [static/js/source_manager.js:165](../../static/js/source_manager.js#L165)

```javascript
function strip(source)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` |  |  |  |

*Calls:* [`prune`](#prune)

*Called by:* [`open`](#open)

---

<a id="create"></a>

### `create`

`function` | [static/js/source_manager.js:171](../../static/js/source_manager.js#L171)

```javascript
function create()
```

*Calls:* [`leave`](#leave), [`start`](#start)

*Called by:* [`importYaml`](#importyaml)

---

<a id="start"></a>

### `start`

`function` | [static/js/source_manager.js:182](../../static/js/source_manager.js#L182)

```javascript
function start(source)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` |  |  |  |

*Calls:* [`check`](#check), [`drawForm`](#drawform), [`drawHead`](#drawhead), [`drawList`](#drawlist), [`say`](#say)

*Called by:* [`create`](#create), [`open`](#open)

---

<a id="drawhead"></a>

### `drawHead`

`function` | [static/js/source_manager.js:198](../../static/js/source_manager.js#L198)

```javascript
function drawHead()
```

*Called by:* [`start`](#start)

---

<a id="changed"></a>

### `changed`

`function` | [static/js/source_manager.js:207](../../static/js/source_manager.js#L207)

```javascript
function changed(redraw)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `redraw` |  |  |  |

*Calls:* [`check`](#check), [`drawForm`](#drawform), [`say`](#say)

*Called by:* [`area`](#area), [`basics`](#basics), [`input`](#input), [`program`](#program), [`put`](#put), [`reading`](#reading), [`target`](#target), [`website`](#website)

---

<a id="check"></a>

### `check`

`function` `async` | [static/js/source_manager.js:216](../../static/js/source_manager.js#L216)

```javascript
async function check(fromYaml)
```

Ask the server; with `fromYaml` the text box is what counts.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `fromYaml` |  |  |  |

*Calls:* [`api`](#api), [`drawForm`](#drawform), [`drawIssues`](#drawissues), [`outgoing`](#outgoing), [`say`](#say)

*Called by:* [`changed`](#changed), [`importYaml`](#importyaml), [`start`](#start)

---

<a id="outgoing"></a>

### `outgoing`

`function` | [static/js/source_manager.js:236](../../static/js/source_manager.js#L236)

```javascript
function outgoing()
```

*Calls:* [`isLocal`](#islocal), [`prune`](#prune)

*Called by:* [`check`](#check), [`preview`](#preview), [`save`](#save), [`test`](#test)

---

<a id="drawissues"></a>

### `drawIssues`

`function` | [static/js/source_manager.js:249](../../static/js/source_manager.js#L249)

```javascript
function drawIssues()
```

*Calls:* [`el`](#el), [`say`](#say), [`sentence`](#sentence)

*Called by:* [`check`](#check), [`drawForm`](#drawform), [`guarded`](#guarded)

---

<a id="field"></a>

### `field`

`function` | [static/js/source_manager.js:270](../../static/js/source_manager.js#L270)

```javascript
function field(name, label, control, hint)
```

---------------------------------------------------------------- form

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` |  |  |  |
| `label` |  |  |  |
| `control` |  |  |  |
| `hint` |  |  |  |

*Calls:* [`el`](#el)

*Called by:* [`basics`](#basics), [`block`](#block), [`program`](#program), [`reading`](#reading), [`target`](#target), [`trust`](#trust), [`website`](#website)

---

<a id="input"></a>

### `input`

`function` | [static/js/source_manager.js:274](../../static/js/source_manager.js#L274)

```javascript
function input(target, key, props)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `target` |  |  |  |
| `key` |  |  |  |
| `props` |  |  |  |

*Calls:* [`changed`](#changed), [`el`](#el)

---

<a id="area"></a>

### `area`

`function` | [static/js/source_manager.js:280](../../static/js/source_manager.js#L280)

```javascript
function area(value, rows, write, placeholder)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `value` |  |  |  |
| `rows` |  |  |  |
| `write` |  |  |  |
| `placeholder` |  |  |  |

*Calls:* [`changed`](#changed), [`el`](#el)

*Called by:* [`block`](#block), [`program`](#program), [`reading`](#reading)

---

<a id="choose"></a>

### `choose`

`function` | [static/js/source_manager.js:284](../../static/js/source_manager.js#L284)

```javascript
function choose(options, value, write)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `options` |  |  |  |
| `value` |  |  |  |
| `write` |  |  |  |

*Calls:* [`el`](#el)

*Called by:* [`basics`](#basics), [`program`](#program), [`reading`](#reading), [`target`](#target), [`trust`](#trust), [`website`](#website)

---

<a id="section"></a>

### `section`

`function` `const` | [static/js/source_manager.js:290](../../static/js/source_manager.js#L290)

```javascript
const section = (title, ...children) => el('section', null, el('h3', { textContent: title }), ...children);
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `title` |  |  |  |
| `children` |  |  |  |

*Calls:* [`el`](#el)

*Called by:* [`basics`](#basics), [`program`](#program), [`reading`](#reading), [`target`](#target), [`trust`](#trust), [`website`](#website)

---

<a id="drawform"></a>

### `drawForm`

`function` | [static/js/source_manager.js:292](../../static/js/source_manager.js#L292)

```javascript
function drawForm()
```

*Calls:* [`basics`](#basics), [`drawIssues`](#drawissues), [`isLocal`](#islocal), [`program`](#program), [`reading`](#reading), [`target`](#target), [`trust`](#trust), [`website`](#website)

*Called by:* [`changed`](#changed), [`check`](#check), [`install`](#install), [`start`](#start)

---

<a id="basics"></a>

### `basics`

`function` | [static/js/source_manager.js:298](../../static/js/source_manager.js#L298)

```javascript
function basics()
```

*Calls:* [`changed`](#changed), [`choose`](#choose), [`el`](#el), [`field`](#field), [`isLocal`](#islocal), [`section`](#section)

*Called by:* [`drawForm`](#drawform)

---

<a id="program"></a>

### `program`

`function` | [static/js/source_manager.js:319](../../static/js/source_manager.js#L319)

```javascript
function program()
```

*Calls:* [`area`](#area), [`changed`](#changed), [`choose`](#choose), [`el`](#el), [`field`](#field), [`install`](#install), [`listFrom`](#listfrom), [`section`](#section), [`showHelp`](#showhelp)

*Called by:* [`drawForm`](#drawform)

---

<a id="website"></a>

### `website`

`function` | [static/js/source_manager.js:365](../../static/js/source_manager.js#L365)

```javascript
function website()
```

*Calls:* [`block`](#block), [`changed`](#changed), [`choose`](#choose), [`el`](#el), [`field`](#field), [`key`](#key), [`section`](#section)

*Called by:* [`drawForm`](#drawform)

---

<a id="block"></a>

### `block`

`function` `const` | [static/js/source_manager.js:366](../../static/js/source_manager.js#L366)

```javascript
const block = (key, label, hint) => field('tool.' + key, label,
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `key` |  |  |  |
| `label` |  |  |  |
| `hint` |  |  |  |

*Calls:* [`area`](#area), [`field`](#field), [`fromLines`](#fromlines), [`toLines`](#tolines)

*Called by:* [`website`](#website)

---

<a id="target"></a>

### `target`

`function` | [static/js/source_manager.js:391](../../static/js/source_manager.js#L391)

```javascript
function target()
```

*Calls:* [`changed`](#changed), [`choose`](#choose), [`el`](#el), [`field`](#field), [`section`](#section)

*Called by:* [`drawForm`](#drawform)

---

<a id="reading"></a>

### `reading`

`function` | [static/js/source_manager.js:415](../../static/js/source_manager.js#L415)

```javascript
function reading()
```

*Calls:* [`area`](#area), [`changed`](#changed), [`choose`](#choose), [`field`](#field), [`fromLines`](#fromlines), [`listFrom`](#listfrom), [`section`](#section)

*Called by:* [`drawForm`](#drawform)

---

<a id="trust"></a>

### `trust`

`function` | [static/js/source_manager.js:457](../../static/js/source_manager.js#L457)

```javascript
function trust()
```

*Calls:* [`choose`](#choose), [`el`](#el), [`field`](#field), [`put`](#put), [`section`](#section)

*Called by:* [`drawForm`](#drawform)

---

<a id="put"></a>

### `put`

`function` `const` | [static/js/source_manager.js:458](../../static/js/source_manager.js#L458)

```javascript
const put = (key) => (value) => { if (value) draft[key] = value; else delete draft[key]; changed(); };
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `key` |  |  |  |

*Calls:* [`changed`](#changed)

*Called by:* [`trust`](#trust)

---

<a id="guarded"></a>

### `guarded`

`function` `async` | [static/js/source_manager.js:467](../../static/js/source_manager.js#L467)

```javascript
async function guarded(button, work)
```

------------------------------------------------------------- actions

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `button` |  |  |  |
| `work` |  |  |  |

*Calls:* [`drawIssues`](#drawissues), [`say`](#say), [`sentence`](#sentence)

*Called by:* [`exportYaml`](#exportyaml), [`install`](#install), [`preview`](#preview), [`remove`](#remove), [`save`](#save), [`test`](#test), [`toggle`](#toggle)

---

<a id="reopen"></a>

### `reopen`

`function` `async` | [static/js/source_manager.js:476](../../static/js/source_manager.js#L476)

```javascript
async function reopen(name, text)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` |  |  |  |
| `text` |  |  |  |

*Calls:* [`loadList`](#loadlist), [`say`](#say)

*Called by:* [`remove`](#remove), [`save`](#save), [`toggle`](#toggle)

---

<a id="url"></a>

### `url`

`function` `const` | [static/js/source_manager.js:484](../../static/js/source_manager.js#L484)

```javascript
const url = (suffix) => '/api/sources/yaml/' + encodeURIComponent(opened) + (suffix || '');
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `suffix` |  |  |  |

*Called by:* [`exportYaml`](#exportyaml), [`remove`](#remove), [`save`](#save), [`toggle`](#toggle)

---

<a id="save"></a>

### `save`

`function` | [static/js/source_manager.js:486](../../static/js/source_manager.js#L486)

```javascript
function save()
```

*Calls:* [`api`](#api), [`guarded`](#guarded), [`outgoing`](#outgoing), [`reopen`](#reopen), [`url`](#url)

---

<a id="toggle"></a>

### `toggle`

`function` | [static/js/source_manager.js:494](../../static/js/source_manager.js#L494)

```javascript
function toggle()
```

*Calls:* [`api`](#api), [`guarded`](#guarded), [`leave`](#leave), [`reopen`](#reopen), [`url`](#url)

---

<a id="remove"></a>

### `remove`

`function` | [static/js/source_manager.js:503](../../static/js/source_manager.js#L503)

```javascript
function remove()
```

*Calls:* [`api`](#api), [`guarded`](#guarded), [`reopen`](#reopen), [`url`](#url)

---

<a id="exportyaml"></a>

### `exportYaml`

`function` | [static/js/source_manager.js:514](../../static/js/source_manager.js#L514)

```javascript
function exportYaml()
```

*Calls:* [`el`](#el), [`guarded`](#guarded), [`url`](#url)

---

<a id="importyaml"></a>

### `importYaml`

`function` `async` | [static/js/source_manager.js:524](../../static/js/source_manager.js#L524)

```javascript
async function importYaml(event)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `event` |  |  |  |

*Calls:* [`check`](#check), [`create`](#create), [`leave`](#leave), [`say`](#say)

---

<a id="waiting"></a>

### `waiting`

`function` | [static/js/source_manager.js:536](../../static/js/source_manager.js#L536)

```javascript
function waiting(text)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `text` |  |  |  |

*Calls:* [`el`](#el)

*Called by:* [`test`](#test)

---

<a id="test"></a>

### `test`

`function` | [static/js/source_manager.js:540](../../static/js/source_manager.js#L540)

```javascript
function test()
```

*Calls:* [`api`](#api), [`drawTrial`](#drawtrial), [`guarded`](#guarded), [`outgoing`](#outgoing), [`waiting`](#waiting)

---

<a id="preview"></a>

### `preview`

`function` | [static/js/source_manager.js:561](../../static/js/source_manager.js#L561)

```javascript
function preview()
```

*Calls:* [`api`](#api), [`drawTrial`](#drawtrial), [`guarded`](#guarded), [`outgoing`](#outgoing)

---

<a id="drawtrial"></a>

### `drawTrial`

`function` | [static/js/source_manager.js:567](../../static/js/source_manager.js#L567)

```javascript
function drawTrial(trial)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `trial` |  |  |  |

*Calls:* [`el`](#el), [`table`](#table)

*Called by:* [`preview`](#preview), [`test`](#test)

---

<a id="table"></a>

### `table`

`function` | [static/js/source_manager.js:590](../../static/js/source_manager.js#L590)

```javascript
function table(rows)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `rows` |  |  |  |

*Calls:* [`cell`](#cell), [`el`](#el)

*Called by:* [`drawTrial`](#drawtrial)

---

<a id="cell"></a>

### `cell`

`function` `const` | [static/js/source_manager.js:593](../../static/js/source_manager.js#L593)

```javascript
const cell = (value) => (value === undefined || value === null ? ''
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `value` |  |  |  |

*Called by:* [`table`](#table)

---

<a id="showhelp"></a>

### `showHelp`

`function` `async` | [static/js/source_manager.js:602](../../static/js/source_manager.js#L602)

```javascript
async function showHelp(binary)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `binary` |  |  |  |

*Calls:* [`api`](#api)

*Called by:* [`program`](#program)

---

<a id="install"></a>

### `install`

`function` | [static/js/source_manager.js:612](../../static/js/source_manager.js#L612)

```javascript
function install(binary, button)
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `binary` |  |  |  |
| `button` |  |  |  |

*Calls:* [`api`](#api), [`drawForm`](#drawform), [`guarded`](#guarded), [`loadTools`](#loadtools), [`say`](#say)

*Called by:* [`program`](#program)

---

<a id="loadtools"></a>

### `loadTools`

`function` `async` | [static/js/source_manager.js:630](../../static/js/source_manager.js#L630)

```javascript
async function loadTools() { tools = (await api('/api/tools/catalog')).tools; }
```

*Called by:* [`install`](#install)

---
