# static/js

*Community 11 | 2 files | cohesion 1.00*

## Definition

This community groups 2 file(s) rooted at `static/js` with dominant language sh (cohesion 1.00). Central symbols: `api`, `area`, `basics`, `block`, `cell`, `changed`, `check`, `choose`. Core file: `static/js/source_manager.js` (54 symbols). Documented purpose: Bootstrap a venv and install the runtime + optional test dependencies.  Idempotent: re-running on an existing venv is a no-op for the venv step. Tries the full .

## Files

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `install.sh` | sh | utility | 2 | yes |
| `static/js/source_manager.js` | js | utility | 54 | yes |

## Key Symbols

- `install_full` (function, `install.sh:51`) - 3) Two install passes: full first, minimal fallback. We don't want a single Cython build error to le
- `install_minimal` (function, `install.sh:55`)
- `el` (function, `static/js/source_manager.js:44`) - user: 'Made by you.', }; let sources = []; let tools = []; let draft = null; let opened = null;   //
- `api` (function, `static/js/source_manager.js:55`)
- `say` (function, `static/js/source_manager.js:69`)
- `sentence` (function, `static/js/source_manager.js:76`)
- `isLocal` (function, `static/js/source_manager.js:77`)
- `prune` (function, `static/js/source_manager.js:79`)
- `toLines` (function, `static/js/source_manager.js:89`) - const sentence = (issue) => issue.problem + '. ' + issue.fix; const isLocal = () => 'binary' in draf
- `readValue` (function, `static/js/source_manager.js:95`)
- `fromLines` (function, `static/js/source_manager.js:99`)
- `key` (function, `static/js/source_manager.js:103`)
- `listFrom` (function, `static/js/source_manager.js:109`)
- `loadList` (function, `static/js/source_manager.js:112`) - } function fromLines(text, raw) { const out = {}; for (const line of text.split('\n')) { const cut =
- `drawList` (function, `static/js/source_manager.js:127`)
- `leave` (function, `static/js/source_manager.js:156`) - list.append(el('button', { type: 'button', title: source.description, className: 'sm-item' + (source
- `open` (function, `static/js/source_manager.js:158`)
- `strip` (function, `static/js/source_manager.js:165`)
- `create` (function, `static/js/source_manager.js:171`)
- `start` (function, `static/js/source_manager.js:182`)
- `drawHead` (function, `static/js/source_manager.js:198`)
- `changed` (function, `static/js/source_manager.js:207`)
- `check` (function, `static/js/source_manager.js:216`) - $('sm-toggle').textContent = draft.enabled === false ? 'Turn on' : 'Turn off'; $('sm-remove').textCo
- `outgoing` (function, `static/js/source_manager.js:236`)
- `drawIssues` (function, `static/js/source_manager.js:249`)
- `field` (function, `static/js/source_manager.js:270`) - for (const issue of quiet ? [] : issues) { const field = form.querySelector('[data-field="' + CSS.es
- `input` (function, `static/js/source_manager.js:274`)
- `area` (function, `static/js/source_manager.js:280`)
- `choose` (function, `static/js/source_manager.js:284`)
- `section` (function, `static/js/source_manager.js:290`)

## Internal vs External Edges

- Internal resolved imports (EXTRACTED): 2
- Cross-boundary resolved imports (EXTRACTED): 0

## Connections

- No cross-community bridges recorded. This community is self-contained.

## Risks

- No scoped security, taint, cycle, or layer risks.

## Open Questions

- What would break if the most connected file in static/js changed?
- Should static/js be split, given cohesion 1.00?

## Sources

- `install.sh`
- `static/js/source_manager.js`
