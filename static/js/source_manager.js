/* Sources page. The server validates everything: this file only draws the form,
 * keeps `draft` (the YAML as an object) and shows what the server says.
 * Every text goes through textContent. */
(function () {
  'use strict';

  const $ = (id) => document.getElementById(id);
  const DATA = JSON.parse($('sm-data').textContent);
  const TOKEN = document.querySelector('meta[name="estorides-auth-token"]').content;
  const CONTACTS = [
    ['none', 'Does not touch the target (public data)'],
    ['broker', 'A third party contacts the target'],
    ['active', 'Connects to the target'],
  ];
  const FORMATS = [
    ['', 'Keep the text and look for known data in it'],
    ['lines', 'Lines: keep the ones that match'],
    ['regex', 'Pattern: pieces of each line'],
    ['json', 'JSON'],
    ['jsonl', 'JSON, one object per line'],
    ['csv', 'Table (CSV)'],
    ['xml', 'XML'],
    ['builtin', 'Reader built into Estorides'],
  ];
  const GRADES = [['', 'Not rated'], ['A', 'A: official record'], ['B', 'B: usually right'], ['C', 'C: fairly right'],
    ['D', 'D: often wrong'], ['E', 'E: rarely right'], ['F', 'F: not reliable']];
  const ORIGINS = {
    shipped: 'Comes with Estorides. Saving makes your own copy; the original stays.',
    modified: 'Your copy of a source that comes with Estorides.',
    user: 'Made by you.',
  };

  let sources = [];
  let tools = [];
  let draft = null;
  let opened = null;   // name on disk, null for a new one
  let origin = 'user';
  let issues = [];
  let dirty = false;
  let checkTimer = 0;
  let checkTurn = 0;

  /* ------------------------------------------------------------ helpers */
  function el(tag, props, ...children) {
    const node = document.createElement(tag);
    for (const [key, value] of Object.entries(props || {})) {
      if (key.startsWith('on')) node.addEventListener(key.slice(2), value);
      else if (key in node && key !== 'list') node[key] = value;  // `list` is read-only
      else node.setAttribute(key, value);
    }
    for (const child of children) if (child !== null) node.append(child);
    return node;
  }

  async function api(url, method, body) {
    const response = await fetch(url, {
      method: method || 'GET',
      headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + TOKEN },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
    const data = await response.json().catch(() => ({}));
    if (response.ok) return data;
    const error = new Error(data.message || data.error || 'The server answered ' + response.status);
    error.issues = data.issues || [];
    error.code = data.error || '';
    throw error;
  }

  function say(text, kind) {
    const box = $('sm-message');
    box.textContent = text;
    box.className = 'sm-message' + (kind ? ' is-' + kind : '');
    box.hidden = !text;
  }

  const sentence = (issue) => issue.problem + '. ' + issue.fix;
  const isLocal = () => 'binary' in draft.tool;

  function prune(object) {
    for (const key of Object.keys(object)) {
      const value = object[key];
      if (value === '' || value === null || value === undefined
        || (typeof value === 'object' && Object.keys(value).length === 0)) delete object[key];
    }
    return object;
  }

  /* `name: value` lines. Text that would read as a number keeps its quotes. */
  function toLines(object) {
    return Object.entries(object || {}).map(([key, value]) => {
      const plain = typeof value === 'string' && readValue(value) === value;
      return key + ': ' + (plain ? value : JSON.stringify(value));
    }).join('\n');
  }
  function readValue(text) {
    if (!/^(-?\d|"|\[|true$|false$)/.test(text)) return text;
    try { return JSON.parse(text); } catch (_) { return text; }
  }
  function fromLines(text, raw) {
    const out = {};
    for (const line of text.split('\n')) {
      const cut = line.indexOf(':');
      const key = (cut < 0 ? line : line.slice(0, cut)).trim();
      const value = cut < 0 ? '' : line.slice(cut + 1).trim();
      if (key) out[key] = raw ? value : readValue(value);
    }
    return out;
  }
  const listFrom = (text) => text.split('\n').map((line) => line.trim()).filter(Boolean);

  /* ---------------------------------------------------------------- list */
  async function loadList() {
    const data = await api('/api/sources/yaml');
    sources = data.sources;
    $('sm-count').textContent = data.total + ' sources';
    const box = $('sm-problems');
    box.replaceChildren(el('strong', { textContent: 'Files with problems' }));
    for (const problem of data.problems) {
      for (const issue of problem.issues) {
        box.append(el('p', { textContent: problem.file + ', ' + issue.field + ': ' + sentence(issue) }));
      }
    }
    box.hidden = data.problems.length === 0;
    drawList();
  }

  function drawList() {
    const text = $('sm-filter').value.trim().toLowerCase();
    const which = $('sm-origin').value;
    const shown = sources.filter((s) =>
      (!text || (s.name + ' ' + s.category + ' ' + s.description).toLowerCase().includes(text))
      && (which !== 'mine' || s.origin !== 'shipped') && (which !== 'off' || !s.enabled));
    shown.sort((a, b) => a.category.localeCompare(b.category) || a.name.localeCompare(b.name));
    const list = $('sm-list');
    list.replaceChildren();
    let category = null;
    for (const source of shown) {
      if (source.category !== category) {
        category = source.category;
        list.append(el('div', { className: 'sm-cat', textContent: category }));
      }
      list.append(el('button', {
        type: 'button', title: source.description,
        className: 'sm-item' + (source.name === opened ? ' is-open' : '') + (source.enabled ? '' : ' is-off'),
        onclick: () => open(source),
      },
      el('span', { className: 'sm-item-name', textContent: source.name }),
      source.origin === 'shipped' ? null
        : el('span', { className: 'sm-tag is-mine', textContent: source.origin === 'user' ? 'mine' : 'changed' }),
      source.contact === 'active' ? el('span', { className: 'sm-tag is-active', textContent: 'active' }) : null));
    }
    if (!shown.length) list.append(el('p', { className: 'sm-cat', textContent: 'No source matches.' }));
  }

  /* -------------------------------------------------------------- editor */
  const leave = () => !dirty || window.confirm('Discard the changes you have not saved?');

  function open(source) {
    if (!leave()) return;
    opened = source.name;
    origin = source.origin;
    start(strip(source));
  }

  function strip(source) {
    const copy = JSON.parse(JSON.stringify(source));
    delete copy.origin;
    return prune(copy);
  }

  function create() {
    if (!leave()) return;
    opened = null;
    origin = 'user';
    start({
      name: '', description: '', category: '20. System Tools (Kali)', enabled: true, contact: 'none',
      applies_to: ['domain'], tool: { binary: '', args: ['{query}'] }, parse: { format: 'lines' },
    });
    $('sm-form').querySelector('input').focus();
  }

  function start(source) {
    draft = source;
    draft.tool = draft.tool || {};
    issues = [];
    dirty = false;
    say('');
    $('sm-empty').hidden = true;
    $('sm-editor').hidden = false;
    $('sm-result').replaceChildren();
    $('sm-consent').checked = false;
    drawHead();
    drawForm();
    drawList();
    check(false);
  }

  function drawHead() {
    $('sm-title').textContent = opened || 'New source';
    $('sm-origin-note').textContent = opened ? ORIGINS[origin] : 'Saved only when you press Save.';
    $('sm-toggle').hidden = $('sm-export').hidden = $('sm-remove').hidden = !opened;
    $('sm-toggle').textContent = draft.enabled === false ? 'Turn on' : 'Turn off';
    $('sm-remove').textContent = origin === 'modified' ? 'Restore original' : 'Delete';
    if (origin === 'shipped') $('sm-remove').hidden = true;
  }

  function changed(redraw) {
    dirty = true;
    if ($('sm-message').classList.contains('is-ok')) say('');
    if (redraw) drawForm();
    window.clearTimeout(checkTimer);
    checkTimer = window.setTimeout(() => check(false), 400);
  }

  /* Ask the server; with `fromYaml` the text box is what counts. */
  async function check(fromYaml) {
    const turn = ++checkTurn;
    try {
      const body = fromYaml ? { yaml: $('sm-yaml').value } : outgoing();
      const answer = await api('/api/sources/validate', 'POST', body);
      if (turn !== checkTurn) return;
      issues = answer.issues;
      if (answer.ok && fromYaml) {
        draft = answer.source;
        drawForm();
      } else if (answer.ok) {
        $('sm-yaml').value = answer.yaml;
      }
      drawIssues();
      $('sm-consent-row').hidden = draft.contact !== 'active';
    } catch (error) {
      say(error.message, 'error');
    }
  }

  function outgoing() {
    const out = prune(JSON.parse(JSON.stringify(draft)));
    const main = isLocal() ? 'binary' : 'url';
    out.tool = Object.assign({ [main]: '' }, prune(out.tool || {}));
    if (out.parse) {
      prune(out.parse);
      if (out.parse.format === 'regex' || out.parse.format === 'lines') {
        for (const key of ['each', 'fields', 'delimiter', 'header']) delete out.parse[key];
      }
    }
    return out;
  }

  function drawIssues() {
    const form = $('sm-form');
    form.querySelectorAll('.sm-problem').forEach((node) => node.remove());
    form.querySelectorAll('.has-problem').forEach((node) => node.classList.remove('has-problem'));
    const loose = [];
    // A new form is empty: complain only about what the person touched.
    const quiet = !opened && !dirty;
    for (const issue of quiet ? [] : issues) {
      const field = form.querySelector('[data-field="' + CSS.escape(issue.field) + '"]')
        || form.querySelector('[data-field="' + CSS.escape(issue.field.split('.')[0]) + '"]');
      if (!field) { loose.push(issue.field + ': ' + sentence(issue)); continue; }
      field.classList.add('has-problem');
      field.append(el('span', { className: 'sm-problem', textContent: sentence(issue) }));
    }
    if (loose.length) say(loose.join('\n'), 'error');
    else if ($('sm-message').classList.contains('is-error')) say('');
    $('sm-save').disabled = issues.length > 0;
    $('sm-test').disabled = $('sm-preview').disabled = issues.length > 0;
  }

  /* ---------------------------------------------------------------- form */
  function field(name, label, control, hint) {
    return el('label', { className: 'sm-field', 'data-field': name },
      el('span', { textContent: label }), control, hint ? el('small', { textContent: hint }) : null);
  }
  function input(target, key, props) {
    return el('input', Object.assign({
      type: 'text', value: target[key] === undefined ? '' : target[key], spellcheck: false,
      oninput: (event) => { target[key] = event.target.value; changed(); },
    }, props));
  }
  function area(value, rows, write, placeholder) {
    return el('textarea', { value, rows, spellcheck: false, placeholder: placeholder || '',
      oninput: (event) => { write(event.target.value); changed(); } });
  }
  function choose(options, value, write) {
    const select = el('select', { onchange: (event) => write(event.target.value) });
    for (const [key, text] of options) select.append(el('option', { value: key, textContent: text }));
    select.value = value;
    return select;
  }
  const section = (title, ...children) => el('section', null, el('h3', { textContent: title }), ...children);

  function drawForm() {
    $('sm-form').replaceChildren(basics(), isLocal() ? program() : website(), target(), reading(), trust());
    drawIssues();
    $('sm-consent-row').hidden = draft.contact !== 'active';
  }

  function basics() {
    const kind = choose([['local', 'A program of this computer'], ['web', 'A website or web service']],
      isLocal() ? 'local' : 'web', (value) => {
        draft.tool = value === 'local' ? { binary: '', args: ['{query}'] } : { url: '', method: 'GET' };
        draft.contact = 'none';
        delete draft.kind;
        changed(true);
      });
    const categories = el('datalist', { id: 'sm-categories' });
    DATA.categories.forEach((name) => categories.append(el('option', { value: name })));
    return section('What it is',
      field('kind', 'Type', kind),
      el('div', { className: 'sm-row' },
        field('name', 'Name', input(draft, 'name', { placeholder: 'my_port_scan' }),
          'Lowercase letters, numbers and _.'),
        field('category', 'Group in the list', input(draft, 'category', { list: 'sm-categories' }))),
      categories,
      field('description', 'What it tells you', input(draft, 'description',
        { placeholder: 'Open ports of an address' })));
  }

  function program() {
    const known = tools.map((tool) => [tool.binary,
      tool.binary + (tool.available ? '' : ' (not installed)') + ': ' + tool.description]);
    if (draft.tool.binary && !tools.some((tool) => tool.binary === draft.tool.binary)) {
      known.unshift([draft.tool.binary, draft.tool.binary]);
    }
    const tool = tools.find((item) => item.binary === draft.tool.binary);
    const pick = choose([['', 'Choose one'], ...known], draft.tool.binary, (value) => {
      draft.tool.binary = value;
      const picked = tools.find((item) => item.binary === value);
      if (picked) draft.contact = picked.min_contact;
      changed(true);
    });
    const line = el('div', { className: 'sm-inline' }, pick);
    if (tool && tool.available) {
      line.append(el('button', { type: 'button', className: 'ghost', textContent: 'Its help',
        onclick: () => showHelp(tool.binary) }));
    } else if (tool && tool.installable) {
      line.append(el('button', { type: 'button', className: 'ghost', textContent: 'Install',
        onclick: (event) => install(tool.binary, event.target) }));
    }
    const refused = tool && tool.forbidden_args.length
      ? ' Not allowed: ' + tool.forbidden_args.join(' ') + '.' : '';
    return section('How to run it',
      el('div', { className: 'sm-field', 'data-field': 'tool.binary' },
        el('span', { textContent: 'Program' }), line,
        el('small', { textContent: 'Another program of yours: run “estorides tool trust NAME” in a terminal.' })),
      field('tool.args', 'Arguments, one per line',
        area((draft.tool.args || []).join('\n'), 5, (text) => { draft.tool.args = listFrom(text); },
          '-sV\n--open\n{query}'),
        '{query} is replaced by the target, and {outdir} by a private folder.' + refused),
      draft.tool.report_args ? field('tool.report_args', 'Second call, which prints the results',
        area(draft.tool.report_args.join('\n'), 3, (text) => { draft.tool.report_args = listFrom(text); }),
        'For programs that keep what they find in a database.') : el('span'),
      el('div', { className: 'sm-row' },
        field('tool.output_file', 'File to read, if it writes one', input(draft.tool, 'output_file',
          { placeholder: '{outdir}/result.xml' }), 'Empty: read what it prints.'),
        field('tool.timeout', 'Longest time, in seconds', input(draft.tool, 'timeout', {
          type: 'number', min: 1, max: 3600, placeholder: '300',
          oninput: (event) => {
            draft.tool.timeout = event.target.value === '' ? null : Number(event.target.value);
            changed();
          },
        }))));
  }

  function website() {
    const block = (key, label, hint) => field('tool.' + key, label,
      area(toLines(draft.tool[key]), 3, (text) => { draft.tool[key] = fromLines(text); }, 'name: value'), hint);
    const key = el('input', { type: 'checkbox', checked: !!draft.requires_key, onchange: (event) => {
      draft.requires_key = event.target.checked;
      if (!draft.requires_key) delete draft.key_env;
      changed(true);
    } });
    const extra = el('details', { open: !!(draft.tool.headers || draft.tool.body || draft.tool.params) },
      el('summary', { textContent: 'Parameters, headers and body' }),
      block('params', 'Parameters, one per line', 'What goes after ? in the address.'),
      block('headers', 'Headers, one per line', 'With a key: Authorization: Bearer {api_key}'),
      block('body', 'Body, one per line', 'Only for POST.'));
    return section('How to ask it',
      field('tool.url', 'Address', input(draft.tool, 'url', { placeholder: 'https://api.example.com/{query}' }),
        '{query} is replaced by the target.'),
      el('div', { className: 'sm-row' },
        field('tool.method', 'Method', choose([['GET', 'GET'], ['POST', 'POST'], ['HEAD', 'HEAD']],
          draft.tool.method || 'GET', (value) => { draft.tool.method = value; changed(); })),
        draft.requires_key ? field('key_env', 'Variable with the key',
          input(draft, 'key_env', { placeholder: 'ESTORIDES_SRC_MYSITE' }),
          'The key itself never goes in this form.') : el('span')),
      el('label', { className: 'sm-check' }, key, el('span', { textContent: 'It needs a key (API key)' })),
      extra);
  }

  function target() {
    const chips = el('div', { className: 'sm-chips' });
    for (const type of DATA.types) {
      chips.append(el('label', null, el('input', {
        type: 'checkbox', value: type, checked: (draft.applies_to || []).includes(type),
        onchange: () => {
          draft.applies_to = [...chips.querySelectorAll('input:checked')].map((box) => box.value);
          changed();
        },
      }), type));
    }
    return section('What it accepts',
      el('div', { className: 'sm-field', 'data-field': 'applies_to' },
        el('span', { textContent: 'Types of target' }), chips),
      field('contact', 'Does it touch the target?', choose(CONTACTS, draft.contact || 'none', (value) => {
        draft.contact = value;
        changed();
        $('sm-consent-row').hidden = value !== 'active';
      }), 'A source that connects to the target runs only when you allow it.'),
      el('label', { className: 'sm-check' }, el('input', { type: 'checkbox', checked: !!draft.on_request,
        onchange: (event) => { draft.on_request = event.target.checked; changed(); } }),
      el('span', { textContent: 'Run only when a profile names it (for slow or noisy tools)' })));
  }

  function reading() {
    const builtin = !draft.parse && draft.parser && draft.parser !== 'raw_text';
    const format = draft.parse ? draft.parse.format : builtin ? 'builtin' : '';
    const pick = choose(FORMATS, format, (value) => {
      delete draft.parse;
      delete draft.parser;
      if (value === 'builtin') draft.parser = 'text_lines';
      else if (value) draft.parse = value === 'regex' ? { format: value, match: '(?P<domain>\\S+)' } : { format: value };
      changed(true);
    });
    const parts = [field('parse.format', 'The answer is', pick)];
    const parse = draft.parse;
    if (format === 'builtin') {
      parts.push(field('parser', 'Reader', choose(DATA.parsers.map((name) => [name, name]), draft.parser,
        (value) => { draft.parser = value; changed(); })));
    } else if (format === 'lines') {
      parts.push(
        field('parse.match', 'Keep lines that contain', input(parse, 'match', { placeholder: 'open' }),
          'A regular expression. Empty: all lines.'),
        field('parse.strip', 'Remove from the start, one per line',
          area((parse.strip || []).join('\n'), 2, (text) => { parse.strip = listFrom(text); }, '[+]')));
    } else if (format === 'regex') {
      parts.push(field('parse.match', 'Pattern', input(parse, 'match'),
        'Each (?P<name>...) becomes a column called name.'));
    } else if (format) {
      if (format !== 'csv' && format !== 'jsonl') {
        parts.push(field('parse.each', 'Where each result is', input(parse, 'each',
          { placeholder: format === 'xml' ? './/host' : 'results.*' }),
        format === 'xml' ? 'Path of the element that repeats.' : 'Path with dots; * means all of them.'));
      }
      parts.push(field('parse.fields', 'Columns, one per line',
        area(Object.entries(parse.fields || {}).map(([k, v]) => k + ': ' + v).join('\n'), 5,
          (text) => { parse.fields = fromLines(text, true); },
          format === 'xml' ? 'ipv4: address/@addr\nports: ports/port/@portid' : 'domain: host\nipv4: addresses.*.ip'),
        'Name: where it is inside each result. Names like domain, ipv4, email or username help to recognise '
        + 'the data. Empty: take everything.'));
      parts.push(field('parse.require', 'Skip results without, one per line',
        area((parse.require || []).join('\n'), 2, (text) => { parse.require = listFrom(text); }, 'domain')));
    }
    return section('How to read the answer', ...parts);
  }

  function trust() {
    const put = (key) => (value) => { if (value) draft[key] = value; else delete draft[key]; changed(); };
    return section('How much to trust it', el('div', { className: 'sm-row' },
      field('reliability', 'Reliability', choose(GRADES, draft.reliability || '', put('reliability'))),
      field('source_type', 'Kind of record', choose([['', 'Not said'], ['primary', 'The original record'],
        ['secondary', 'Collects other records'], ['tertiary', 'Guesses or checks names']],
      draft.source_type || '', put('source_type')))));
  }

  /* ------------------------------------------------------------- actions */
  async function guarded(button, work) {
    button.disabled = true;
    try { await work(); } catch (error) {
      if (error.issues && error.issues.length) { issues = error.issues; dirty = true; drawIssues(); }
      say(error.issues && error.issues.length ? error.issues.map((i) => i.field + ': ' + sentence(i)).join('\n')
        : error.message, 'error');
    } finally { button.disabled = false; }
  }

  async function reopen(name, text) {
    dirty = false;
    await loadList();
    const source = sources.find((item) => item.name === name);
    if (source) open(source); else { opened = null; $('sm-editor').hidden = true; $('sm-empty').hidden = false; }
    say(text, 'ok');
  }

  const url = (suffix) => '/api/sources/yaml/' + encodeURIComponent(opened) + (suffix || '');

  function save() {
    return guarded($('sm-save'), async () => {
      const body = outgoing();
      const answer = opened ? await api(url(), 'PUT', body) : await api('/api/sources/yaml', 'POST', body);
      await reopen(answer.source.name, 'Saved. It will be used from the next search.');
    });
  }

  function toggle() {
    const enabled = draft.enabled === false;
    return guarded($('sm-toggle'), async () => {
      if (!leave()) return;
      await api(url('/enabled'), 'POST', { enabled });
      await reopen(opened, enabled ? 'Turned on.' : 'Turned off. It stays in the list.');
    });
  }

  function remove() {
    const restoring = origin === 'modified';
    if (!window.confirm(restoring ? 'Drop your changes and go back to the original?'
      : 'Delete ' + opened + '?')) return undefined;
    return guarded($('sm-remove'), async () => {
      const name = opened;
      await api(url(), 'DELETE');
      await reopen(name, restoring ? 'Original restored.' : 'Deleted.');
    });
  }

  function exportYaml() {
    return guarded($('sm-export'), async () => {
      const response = await fetch(url('/export'), { headers: { Authorization: 'Bearer ' + TOKEN } });
      if (!response.ok) throw new Error('It could not be exported.');
      const link = el('a', { href: URL.createObjectURL(await response.blob()), download: opened + '.yaml' });
      link.click();
      URL.revokeObjectURL(link.href);
    });
  }

  async function importYaml(event) {
    const file = event.target.files[0];
    event.target.value = '';
    if (!file || !leave()) return;
    dirty = false;
    create();
    $('sm-yaml').value = await file.text();
    dirty = true;
    await check(true);
    if (!issues.length) say('Read from ' + file.name + '. Check it and press Save.', 'ok');
  }

  function waiting(text) {
    $('sm-result').replaceChildren(el('p', { className: 'sm-note', textContent: text }));
  }

  function test() {
    return guarded($('sm-test'), async () => {
      waiting('Running…');
      try {
        const body = { source: outgoing(), query: $('sm-target').value, active_consent: $('sm-consent').checked };
        // Only for a private address: these fields open the LAN gate.
        if (!$('sm-lan-row').hidden) {
          body.lan_consent = $('sm-lan').checked;
          body.allow_active = body.active_consent;
          body.requested_contact = body.active_consent ? 'active' : 'none';
        }
        drawTrial(await api('/api/sources/test', 'POST', body));
      } catch (error) {
        $('sm-result').replaceChildren();
        if (!error.issues || error.issues.length) throw error;
        if (error.code.startsWith('lan-')) $('sm-lan-row').hidden = false;
        drawTrial({ error: error.code, message: error.message });
      }
    });
  }

  function preview() {
    return guarded($('sm-preview'), async () => {
      drawTrial(await api('/api/sources/preview', 'POST', { source: outgoing(), sample: $('sm-sample').value }));
    });
  }

  function drawTrial(trial) {
    const box = $('sm-result');
    const parts = [];
    if (trial.error) {
      parts.push(el('p', { className: 'sm-message is-error', textContent: trial.message || trial.error }));
    }
    if (trial.record_count) {
      parts.push(el('h4', { textContent: trial.record_count + (trial.record_count === 1 ? ' result' : ' results') }),
        table(trial.records));
      parts.push(el('h4', { textContent: trial.entities.length
        ? 'Will reach the graph' : 'Nothing in it is recognised as a domain, address, person…' }));
      if (trial.entities.length) parts.push(table(trial.entities));
      if (trial.links.length) parts.push(el('h4', { textContent: 'Connections' }), table(trial.links));
    } else if (!trial.error) {
      parts.push(el('p', { className: 'sm-message', textContent:
        'It answered, but nothing was read. Compare the answer below with “How to read the answer”.' }));
    }
    if (trial.output) {
      parts.push(el('h4', { textContent: 'Answer as it came' }), el('pre', { textContent: trial.output }));
    }
    box.replaceChildren(...parts);
  }

  function table(rows) {
    const shown = rows.map((row) => (row && typeof row === 'object' && !Array.isArray(row) ? row : { text: row }));
    const columns = [...new Set(shown.flatMap(Object.keys))].slice(0, 8);
    const cell = (value) => (value === undefined || value === null ? ''
      : typeof value === 'object' ? (Array.isArray(value) && value.every((v) => typeof v !== 'object')
        ? value.join(', ') : JSON.stringify(value)) : String(value));
    return el('div', { className: 'sm-table-wrap' }, el('table', null,
      el('thead', null, el('tr', null, ...columns.map((name) => el('th', { textContent: name })))),
      el('tbody', null, ...shown.map((row) => el('tr', null,
        ...columns.map((name) => el('td', { textContent: cell(row[name]) })))))));
  }

  async function showHelp(binary) {
    $('sm-help-title').textContent = binary;
    $('sm-help-text').textContent = 'Reading…';
    $('sm-help').showModal();
    try {
      $('sm-help-text').textContent = (await api('/api/tools/' + encodeURIComponent(binary) + '/help')).help
        || 'This program has no help text.';
    } catch (error) { $('sm-help-text').textContent = error.message; }
  }

  function install(binary, button) {
    return guarded(button, async () => {
      const base = '/api/tools/' + encodeURIComponent(binary) + '/install';
      await api(base, 'POST', {});
      say('Installing ' + binary + '. Your desktop may ask for your password.');
      for (let turn = 0; turn < 300; turn += 1) {
        await new Promise((done) => { window.setTimeout(done, 2000); });
        const state = await api(base + '/status');
        if (state.running) continue;
        await loadTools();
        drawForm();
        const ready = tools.some((tool) => tool.binary === binary && tool.available);
        say(ready ? binary + ' is installed.' : (state.result && state.result.error) || 'It could not be installed.', ready ? 'ok' : 'error');
        return;
      }
    });
  }

  async function loadTools() { tools = (await api('/api/tools/catalog')).tools; }

  /* --------------------------------------------------------------- start */
  $('sm-filter').addEventListener('input', drawList);
  $('sm-origin').addEventListener('change', drawList);
  $('sm-new').addEventListener('click', create);
  $('sm-new-2').addEventListener('click', create);
  $('sm-import').addEventListener('click', () => $('sm-import-file').click());
  $('sm-import-file').addEventListener('change', importYaml);
  $('sm-form').addEventListener('submit', (event) => event.preventDefault());
  $('sm-save').addEventListener('click', save);
  $('sm-toggle').addEventListener('click', toggle);
  $('sm-remove').addEventListener('click', remove);
  $('sm-export').addEventListener('click', exportYaml);
  $('sm-test').addEventListener('click', test);
  $('sm-preview').addEventListener('click', preview);
  $('sm-help-close').addEventListener('click', () => $('sm-help').close());
  $('sm-yaml').addEventListener('input', () => {
    dirty = true;
    if ($('sm-message').classList.contains('is-ok')) say('');
    window.clearTimeout(checkTimer);
    checkTimer = window.setTimeout(() => check(true), 600);
  });
  $('sm-target').addEventListener('input', () => {
    $('sm-lan-row').hidden = true;
    $('sm-lan').checked = false;
  });
  window.addEventListener('beforeunload', (event) => { if (dirty) event.preventDefault(); });
  Promise.all([loadTools(), loadList()]).catch((error) => {
    $('sm-list').replaceChildren(el('p', { className: 'sm-cat', textContent: error.message }));
  });
}());
