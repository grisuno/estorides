/* Estorides front-end controller */
(function () {
  'use strict';

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  // Show/hide that respects the HTML5 `hidden` attribute. `[hidden]` is
  // enforced with `!important` (see estorides_ui.css), so toggling inline
  // `style.display` alone can never reveal an element that carries the
  // attribute — the attribute must be cleared too.
  function setVisible(el, show, display) {
    if (!el) return;
    el.hidden = !show;
    if (!show) el.style.removeProperty('display');
    else if (display) el.style.display = display;
  }

  // ---- LAN consent gate: blocking modal plus active-scan checkbox ----
  // Local network runs require explicit permission. The modal blocks with
  // Yes/No, the checkbox governs every active tool, and both travel with
  // every run request body for server-side enforcement in lan_web.guard.
  let _lanConsent = false;
  function isLanQueryLocal(q) {
    const t = (q || '').trim();
    if (!t) return false;
    if (t.indexOf('/') !== -1 && /^[0-9a-fA-F.:]+\/\d{1,3}$/.test(t)) return true;
    if (/^10\./.test(t) || /^192\.168\./.test(t) || /^172\.(1[6-9]|2\d|3[01])\./.test(t)) return true;
    if (/^fd[0-9a-fA-F]{2}:/.test(t) || /^fe80:/i.test(t)) return true;
    if (/^lan$/i.test(t) || /^local network$/i.test(t)) return true;
    return false;
  }
  function lanRunFields(q) {
    const active = !!($('#lan-allow-active') && $('#lan-allow-active').checked);
    // Outside the LAN the server only runs sources that connect to the
    // target (contact_gate) when the operator ticked the authorization box.
    if (!isLanQueryLocal(q)) {
      const consent = $('#active-consent');
      return { active_consent: !!(consent && consent.checked) };
    }
    // requested_contact carries the checkbox intent: the backend triple
    // gate turns it into active only when consent, checkbox, and server
    // policy all agree. Without it the checkbox would govern nothing.
    return {
      lan_consent: _lanConsent,
      allow_active: active,
      scope_cidr: q,
      requested_contact: active ? 'active' : 'none',
    };
  }
  function ensureLanConsent(q) {
    if (!isLanQueryLocal(q)) return Promise.resolve(true);
    if (_lanConsent) return Promise.resolve(true);
    const modal = $('#lan-consent-modal');
    if (!modal) return Promise.resolve(false);
    const active = !!($('#lan-allow-active') && $('#lan-allow-active').checked);
    const modeEl = $('#lan-consent-mode');
    if (modeEl) {
      modeEl.textContent = active
        ? 'Active scanning: ON (passive readers first, active tools only where permitted).'
        : 'Active scanning: OFF (passive readers only).';
    }
    const scopeEl = $('#lan-consent-scope');
    if (scopeEl) {
      const safe = (typeof purifyHTML === 'function')
        ? purifyHTML('Scope: ' + q)
        : null;
      if (safe !== null) setSanitizedHTML(scopeEl, safe);
      else scopeEl.textContent = 'Scope: ' + q;
    }
    setVisible(modal, true, 'flex');
    return new Promise((resolve) => {
      const yes = $('#lan-consent-yes');
      const no = $('#lan-consent-no');
      const done = (val) => {
        _lanConsent = val === true;
        setVisible(modal, false);
        if (yes) yes.removeEventListener('click', onYes);
        if (no) no.removeEventListener('click', onNo);
        resolve(_lanConsent);
      };
      const onYes = () => done(true);
      const onNo = () => done(false);
      if (yes) yes.addEventListener('click', onYes);
      if (no) no.addEventListener('click', onNo);
    });
  }

  // Shared with the standalone Discover/ LAN runners further below,
  // which live outside this IIFE.
  window.EstoridesLan = {
    isLanQueryLocal,
    lanRunFields,
    ensureLanConsent,
  };

  // ---- auth: attach the bearer token to every /api/* call when present ----
  // The token is rendered into <meta name="estorides-auth-token"> in index.html
  // when ESTORIDES_AUTH_TOKEN is set in the operator's environment. When the
  // meta tag is empty, this wrapper is a no-op (local-trust single-user mode).
  (function installAuthFetch() {
    const meta = document.querySelector('meta[name="estorides-auth-token"]');
    const token = meta ? (meta.getAttribute('content') || '').trim() : '';
    if (!token) return;
    const origFetch = window.fetch.bind(window);
    window.fetch = function (input, init) {
      init = init || {};
      init.headers = init.headers || {};
      // Headers may be a Headers instance, an object, or absent.
      const set = (k, v) => {
        if (init.headers instanceof Headers) init.headers.set(k, v);
        else init.headers[k] = v;
      };
      set('Authorization', 'Bearer ' + token);
      return origFetch(input, init);
    };
  })();

  const TELEMETRY = (function readTelemetry() {
    const fallback = { brand: 'Estorides', phases: [], shortcuts: [], tips: [] };
    const node = document.getElementById('estorides-telemetry');
    if (!node) return fallback;
    try {
      const parsed = JSON.parse(node.textContent || '{}');
      return Object.assign(fallback, parsed);
    } catch (e) {
      return fallback;
    }
  })();
  window.ESTORIDES_TELEMETRY = TELEMETRY;

  // ---- UX helpers (v1.4) ----
  function detectQueryTypeLocal(q) {
    q = String(q || '').trim();
    if (/^(\d{1,3}\.){3}\d{1,3}$/.test(q)) return 'ipv4';
    if (/^(([0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}|::1)$/.test(q)) return 'ipv6';
    if (/^CVE-\d{4}-\d{4,}$/i.test(q)) return 'cve';
    if (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(q)) return 'email';
    if (/^1[A-Za-z0-9]{25,34}$/.test(q)) return 'btc_address';
    if (/^0x[a-fA-F0-9]{40}$/.test(q)) return 'eth_address';
    var plate = q.replace(/^(?:plate\s*[:=]\s*)/i, '').replace(/^[A-Za-z]{2}[:\-\s]+/, '');
    if (/^(?:[A-Za-z]{4}\d{2}|[A-Za-z]{2}\d{4}|[A-Za-z]{3}\d[A-Za-z]\d{2}|\d{4}[A-Za-z]{3}|[A-Za-z]{2}\d{2}[A-Za-z]{3}|[A-Za-z]{2}\d{3}[A-Za-z]{2}|[A-Za-z]{2}\d{2}[A-Za-z]{2})$/.test(q)) return 'plate';
    if (/^[A-Za-z]{2}[:\-\s]+[A-Za-z0-9.\- ]{4,12}$/.test(q)) return 'plate';
    if (/^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$/.test(q)) return 'domain';
    return 'unknown';
  }
  function showToast(type, title, body, duration) {
    const stack = document.getElementById('toast-stack');
    if (!stack) return;
    const t = document.createElement('div');
    t.className = 'toast ' + (type || 'info');
    t.innerHTML = '<div class="toast-title">' + escapeHTML(title) + '</div>' +
                  '<div class="toast-body">' + escapeHTML(body) + '</div>';
    stack.appendChild(t);
    setTimeout(() => { t.style.opacity = '0'; setTimeout(() => t.remove(), 250); }, duration || 3500);
  }
  function updateQueryChip(type) {
    const chip = document.getElementById('query-chip');
    if (!chip) return;
    if (type && type !== 'unknown') {
      chip.textContent = type;
      chip.classList.remove('hidden');
    } else {
      chip.classList.add('hidden');
    }
  }
  function setRunProgress(current, total) {
    const wrap = document.getElementById('run-progress');
    const bar = document.getElementById('run-progress-bar');
    const txt = document.getElementById('run-progress-text');
    if (!wrap || !bar || !txt) return;
    if (total > 0) {
      setVisible(wrap, true, 'flex');
      const pct = Math.min(100, Math.round((current / total) * 100));
      bar.style.width = pct + '%';
      txt.textContent = current + ' / ' + total;
      wrap.setAttribute('aria-busy', current < total ? 'true' : 'false');
      wrap.setAttribute('aria-valuenow', String(pct));
      wrap.setAttribute('aria-valuetext', current + ' of ' + total + ' sources, ' + pct + '%');
    } else {
      setVisible(wrap, false);
      bar.style.width = '0%';
      txt.textContent = '0 / 0';
      wrap.setAttribute('aria-busy', 'false');
      wrap.removeAttribute('aria-valuenow');
    }
  }
  function showEmptyState(show) {
    const el = document.getElementById('results-empty');
    const filters = document.getElementById('result-filters');
    setVisible(el, show, 'flex');
    setVisible(filters, !show, 'flex');
  }
  function summariseObservation(obs) {
    const p = obs.parsed;
    if (obs.meta && obs.meta.error) {
      const detail = obs.meta.error_detail ? ': ' + truncate(obs.meta.error_detail, 160) : '';
      return { lines: ['Source returned an error (' + obs.meta.error + ')' + detail], error: true };
    }
    if (p == null) return { lines: ['No structured data returned'], error: false };
    if (Array.isArray(p)) {
      const lines = ['Array with ' + p.length + ' item(s)'];
      p.slice(0, 3).forEach((it, i) => lines.push('  #' + (i + 1) + ': ' + truncate(JSON.stringify(it), 120)));
      return { lines, error: false };
    }
    if (typeof p === 'object') {
      const keys = Object.keys(p).slice(0, 6);
      const lines = keys.map((k) => {
        let v = p[k];
        if (v == null) return k + ': —';
        if (typeof v === 'object') return k + ': ' + (Array.isArray(v) ? '[' + v.length + ']' : '{object}');
        return k + ': ' + truncate(String(v), 120);
      });
      if (Object.keys(p).length > 6) lines.push('... and ' + (Object.keys(p).length - 6) + ' more fields');
      return { lines, error: false };
    }
    return { lines: [String(p)], error: false };
  }
  function buildResultCard(obs) {
    const failed = obs.meta && obs.meta.error;
    const summary = summariseObservation(obs);
    const isToolMissing = obs.meta && obs.meta.error === 'TOOL_NOT_FOUND';
    const toolBinary = (obs.meta && obs.meta.tool_binary) || obs.source || '';
    const div = document.createElement('div');
    div.className = 'result-card' + (failed ? ' failed' : '');
    div.setAttribute('data-source', obs.source || '');
    div.setAttribute('data-category', obs.category || '');
    div.setAttribute('data-status', failed ? 'error' : 'ok');
    const status = (obs.meta && obs.meta.status) || (failed ? 'ERR' : 'OK');
    const dur = obs.meta && obs.meta.cached ? 'cached' : '';
    const bodyId = 'rc-body-' + Math.random().toString(36).slice(2, 9);
    const installBtn = isToolMissing
      ? `<button class="ghost install-btn" type="button" data-tool="${escapeHTML(toolBinary)}">Install tool</button>`
      : '';
    div.innerHTML = `
      <div class="card-head">
        <div>
          <div class="src">${escapeHTML(obs.source)}</div>
          <div class="cat">${escapeHTML(obs.category || '')}</div>
        </div>
        <div class="card-actions">
          <span class="badge">${escapeHTML(String(status))}${dur ? ' · ' + dur : ''}</span>
          ${installBtn}
          <button class="ghost" type="button" data-toggle="${bodyId}">show JSON</button>
        </div>
      </div>
      <div class="card-body" id="${bodyId}">
        <div class="summary">
          ${summary.error ? '<span class="none">' + escapeHTML(summary.lines[0]) + '</span>' :
            '<ul>' + summary.lines.map((l) => '<li>' + escapeHTML(l) + '</li>').join('') + '</ul>'}
        </div>
        <pre>${escapeHTML(truncate(JSON.stringify(obs.parsed, null, 2) || (obs.meta && obs.meta.error) || '', 1800))}</pre>
        <div class="meta-line">
          <span>${escapeHTML(String(status))}</span>
          ${dur ? '<span>' + dur + '</span>' : ''}
          ${obs.meta && obs.meta.attempts ? '<span>' + obs.meta.attempts + ' attempt(s)</span>' : ''}
        </div>
      </div>
    `;
    div.querySelector('.card-head').addEventListener('click', () => div.classList.toggle('open'));
    const toggle = div.querySelector('[data-toggle]');
    if (toggle) {
      toggle.addEventListener('click', (ev) => {
        ev.stopPropagation();
        div.classList.toggle('open');
        toggle.textContent = div.classList.contains('open') ? 'hide JSON' : 'show JSON';
      });
    }
    const installBtnEl = div.querySelector('.install-btn');
    if (installBtnEl) {
      installBtnEl.addEventListener('click', (ev) => {
        ev.stopPropagation();
        requestToolInstall(toolBinary, installBtnEl);
      });
    }
    return div;
  }
  function requestToolInstall(tool, btn) {
    btn.disabled = true;
    btn.textContent = 'Installing…';
    fetch('/api/tools/' + encodeURIComponent(tool) + '/install', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ binary: tool }),
    }).then((r) => {
      if (r.status === 404) {
        btn.disabled = false;
        btn.textContent = 'Install tool';
        showToast('warn', 'No recipe', 'No install recipe for "' + tool + '"', 4000);
        return null;
      }
      return r.json();
    }).then((data) => {
      if (data) pollToolInstall(tool, btn, 0);
    }).catch(() => {
      btn.disabled = false;
      btn.textContent = 'Install tool';
      showToast('error', 'Install failed', 'Could not reach the server', 4000);
    });
  }
  function pollToolInstall(tool, btn, tries) {
    fetch('/api/tools/' + encodeURIComponent(tool) + '/install/status').then((r) => r.json()).then((state) => {
      if (state.status === 'running') {
        if (tries < 600) setTimeout(() => pollToolInstall(tool, btn, tries + 1), 2000);
        return;
      }
      const res = state.result || {};
      btn.disabled = false;
      if (res.success) {
        btn.textContent = 'Installed';
        showToast('ok', 'Tool installed', tool + ' installed successfully — re-run to collect.', 5000);
      } else {
        btn.textContent = 'Install tool';
        const msg = _installErrMsg(tool, res);
        showToast('error', 'Install failed (' + (res.method || 'error') + ')', msg, 7000);
      }
    }).catch(() => {
      btn.disabled = false;
      btn.textContent = 'Install tool';
      showToast('error', 'Install failed', 'The server did not respond to the install status check.', 5000);
    });
  }
  // Turn a failed install result into a meaningful, non-"unknown" message.
  function _installErrMsg(tool, res) {
    const err = res.error || '';
    if (err) return err;
    const out = (res.output || '').toString().replace(/\s+/g, ' ').trim().slice(0, 220);
    if (res.method === 'verify') {
      return tool + ' installed, but the binary is not on PATH. Check the tool\'s install_command and PATH.';
    }
    if (out) return 'No error code returned. Output: ' + out;
    return 'Installation finished without success and without an error message (code: ' + (res.method || 'none') + ').';
  }
  function populateCategoryFilter(categories) {
    const sel = document.getElementById('result-filter-cat');
    if (!sel) return;
    const existing = new Set(Array.from(sel.options).map((o) => o.value));
    categories.forEach((c) => { if (c && !existing.has(c)) { const o = document.createElement('option'); o.value = c; o.textContent = c; sel.appendChild(o); existing.add(c); } });
  }
  function applyResultFilters() {
    const text = (document.getElementById('result-filter-text') && document.getElementById('result-filter-text').value || '').toLowerCase();
    const cat = (document.getElementById('result-filter-cat') && document.getElementById('result-filter-cat').value) || '';
    const status = (document.getElementById('result-filter-status') && document.getElementById('result-filter-status').value) || '';
    const cards = document.querySelectorAll('#results-list .result-card');
    let shown = 0;
    cards.forEach((card) => {
      const matchText = !text || (card.textContent || '').toLowerCase().includes(text);
      const matchCat = !cat || card.getAttribute('data-category') === cat;
      const matchStatus = !status || card.getAttribute('data-status') === status;
      const show = matchText && matchCat && matchStatus;
      card.style.display = show ? '' : 'none';
      if (show) shown++;
    });
    const countEl = document.getElementById('result-filter-count');
    if (countEl) {
      countEl.textContent = text || cat || status
        ? shown + ' / ' + cards.length + (text ? ' match "' + text + '"' : ' shown')
        : '';
    }
  }
  function bindResultFilters() {
    const txt = document.getElementById('result-filter-text');
    const cat = document.getElementById('result-filter-cat');
    const st = document.getElementById('result-filter-status');
    if (txt && !txt.dataset.bound) { txt.addEventListener('input', applyResultFilters); txt.dataset.bound = '1'; }
    if (cat && !cat.dataset.bound) { cat.addEventListener('change', applyResultFilters); cat.dataset.bound = '1'; }
    if (st && !st.dataset.bound) { st.addEventListener('change', applyResultFilters); st.dataset.bound = '1'; }
  }
  function showFriendlyError(message, retryFn) {
    const list = document.getElementById('results-list');
    if (!list) return;
    const div = document.createElement('div');
    div.className = 'friendly-error';
    div.innerHTML = '<span>' + escapeHTML(message) + '</span>';
    const btn = document.createElement('button');
    btn.className = 'retry-btn';
    btn.textContent = 'Retry';
    btn.addEventListener('click', () => { div.remove(); retryFn(); });
    div.appendChild(btn);
    list.appendChild(div);
  }
  function focusGraphNodeByValue(value) {
    const data = window._graphData;
    if (!data || !data.nodes || !data.nodes.length) return false;
    const node = data.nodes.find((n) => n.label === value || n.id === value);
    if (!node || typeof window.focusNode !== 'function') return false;
    window.focusNode(node);
    window.selectNode(node);
    return true;
  }
  function switchSidebarTab(index) {
    const tabs = $$('.tab');
    if (tabs[index]) tabs[index].click();
  }
  function switchCanvasTab(name) {
    const tab = $(`.canvas-tab[data-canvas="${name}"]`);
    if (tab) tab.click();
  }

  // ---- leaflet map ----
  const map = L.map('map', { zoomControl: true, worldCopyJump: true }).setView([20, 0], 2);
  // Basemap: Esri Dark Gray Canvas (no API key, no account). Direct
  // tile.openstreetmap.org usage is banned for heavy use/scraping, and
  // CARTO basemaps now watermark tiles without an API key, so the raster
  // tiles come from server.arcgisonline.com instead (note Esri order
  // {z}/{y}/{x}). See spec/map_basemap.md. Esri attribution is required.
  L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
    maxZoom: 16,
    attribution: 'Powered by Esri | © OpenStreetMap contributors',
  }).addTo(map);
  L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}', {
    maxZoom: 16,
  }).addTo(map);

  let mapMarkers = [];

  function clearMap() {
    mapMarkers.forEach((m) => map.removeLayer(m));
    mapMarkers = [];
  }

  function plotPoints(coords) {
    clearMap();
    if (!coords.length) return;
    const bounds = [];
    coords.forEach((c) => {
      const m = L.circleMarker([c.lat, c.lon], {
        radius: 6,
        color: c.color || '#5fb4ff',
        fillColor: c.color || '#5fb4ff',
        fillOpacity: 0.8,
        weight: 2,
      })
        .bindPopup(
          `<b>${escapeHTML(c.label || '')}</b><br>` +
            `<small>${escapeHTML(c.type || '')}</small><br>` +
            (c.value ? `<code>${escapeHTML(c.value)}</code><br>` : '') +
            (c.sources ? `<i>via: ${escapeHTML(c.sources.join(', '))}</i><br>` : '') +
            // The "expand" button calls the intel resolver for this
            // entity and merges the new nodes into the D3 graph.
            // `c.expandKey` is `{type, value}`; missing for raw
            // observation coords where the type isn't an entity.
            (c.expandKey
              ? `<button class="map-expand" data-type="${escapeAttr(c.expandKey.type)}" data-value="${escapeAttr(c.expandKey.value)}">Resolve & expand</button>`
              : '')
        )
        .addTo(map);
      mapMarkers.push(m);
      bounds.push([c.lat, c.lon]);
    });
    if (bounds.length === 1) {
      map.setView(bounds[0], 6);
    } else {
      map.fitBounds(bounds, { padding: [40, 40] });
    }
    // Wire the resolve buttons (live, not on popup open).
    document.querySelectorAll('.map-expand').forEach((btn) => {
      btn.addEventListener('click', (ev) => {
        ev.preventDefault();
        const t = btn.getAttribute('data-type');
        const v = btn.getAttribute('data-value');
        expandNode(t, v);
      });
    });
  }

  // ---- Estorides Aerospace map layers ----
  // One Leaflet layer per keyless aerospace feed. The panel, class names
  // and storage key are Estorides/Lazy Own branded on purpose: no
  // upstream project branding is exposed in the interface.
  const AERO_FEEDS = [
    { name: 'aircraft', label: 'Aircraft', color: '#4FD1C5', radius: 4 },
    { name: 'military_aircraft', label: 'Military aircraft', color: '#FF9E64', radius: 5 },
    { name: 'aircraft_emergency', label: 'Emergency squawks', color: '#FF4444', radius: 7 },
    { name: 'satellites', label: 'Satellites', color: '#A78BFA', radius: 4 },
    { name: 'rocket_launches', label: 'Rocket launches', color: '#F472B6', radius: 6 },
  ];
  const AERO_STORAGE_KEY = 'estorides.aero.enabled';
  const AERO_DEFAULT = ['aircraft', 'satellites'];
  const aeroLayers = {};
  let aeroEnabled = aeroEnabledSet();
  let aeroFetching = false;

  function aeroEnabledSet() {
    try {
      const raw = window.localStorage.getItem(AERO_STORAGE_KEY);
      if (!raw) return new Set(AERO_DEFAULT);
      const parsed = JSON.parse(raw);
      if (!Array.isArray(parsed)) return new Set(AERO_DEFAULT);
      return new Set(parsed.filter((name) => AERO_FEEDS.some((f) => f.name === name)));
    } catch (err) {
      return new Set(AERO_DEFAULT);
    }
  }

  function aeroPersist() {
    try {
      window.localStorage.setItem(AERO_STORAGE_KEY, JSON.stringify(Array.from(aeroEnabled)));
    } catch (err) {
      // Private mode / quota: toggles stay session-only.
    }
  }

  function aeroStatus(text, isError) {
    const el = $('#estorides-aero-status');
    if (!el) return;
    el.textContent = text;
    el.classList.toggle('is-error', Boolean(isError));
  }

  // Ask for the region the operator is actually looking at. The backend
  // answers a bbox from the regional ADS-B roster (denser, cheaper) and
  // falls back to the worldwide snapshot when the box is too wide, so a
  // wide view is never worse — but we skip the obviously-global case to
  // keep the regional cache from filling with identical entries.
  function aeroBboxParam() {
    try {
      if (!map || typeof map.getBounds !== 'function') return '';
      const b = map.getBounds();
      const west = b.getWest();
      const south = b.getSouth();
      const east = b.getEast();
      const north = b.getNorth();
      const values = [west, south, east, north];
      if (!values.every((v) => Number.isFinite(v))) return '';
      if (east - west > 20 || north - south > 20) return '';
      return '&bbox=' + values.map((v) => v.toFixed(3)).join(',');
    } catch (err) {
      return '';
    }
  }

  function aeroPopup(point) {
    const extra = point.extra || {};
    const rows = ['<div class="estorides-aero-popup">'];
    rows.push('<b>' + escapeHTML(point.label || 'unknown') + '</b>');
    rows.push('<div><small>' + escapeHTML(point.kind || '') + '</small></div>');
    if (extra.icao24) rows.push('ICAO <code>' + escapeHTML(extra.icao24) + '</code>');
    if (extra.callsign && extra.callsign !== point.label) {
      rows.push('Callsign <code>' + escapeHTML(extra.callsign) + '</code>');
    }
    if (extra.country) rows.push('Country ' + escapeHTML(extra.country));
    if (extra.aircraft_class) rows.push('Class ' + escapeHTML(extra.aircraft_class));
    if (extra.type_code) rows.push('Type <code>' + escapeHTML(extra.type_code) + '</code>');
    if (extra.registration) rows.push('Registration <code>' + escapeHTML(extra.registration) + '</code>');
    if (extra.owner) rows.push('Owner ' + escapeHTML(extra.owner));
    if (extra.emergency_phrase) {
      rows.push('<span class="estorides-aero-emergency">' + escapeHTML(extra.emergency_phrase) + '</span>');
    }
    if (extra.altitude_m !== undefined && extra.altitude_m !== null) {
      rows.push('Altitude ' + Math.round(Number(extra.altitude_m)) + ' m');
    }
    if (extra.speed_mps !== undefined && extra.speed_mps !== null) {
      rows.push('Speed ' + Math.round(Number(extra.speed_mps) * 3.6) + ' km/h');
    }
    if (extra.nearest_airport && (extra.nearest_airport.ident || extra.nearest_airport.name)) {
      const field = extra.nearest_airport;
      const code = field.icao || field.ident || '';
      const distance = Number(field.distance_km);
      rows.push('Near ' + escapeHTML(String(code)) +
        (Number.isFinite(distance) ? ' (' + Math.round(distance) + ' km)' : '') +
        (field.name ? ' — ' + escapeHTML(field.name) : ''));
    }
    if (extra.navigation_integrity && extra.navigation_integrity.level) {
      const nav = extra.navigation_integrity;
      const suffix = nav.suspected_jamming ? ' — suspected GNSS interference' : '';
      rows.push('Nav integrity ' + escapeHTML(String(nav.level)) + escapeHTML(suffix));
    }
    if (extra.norad_id !== undefined) {
      rows.push('NORAD <code>' + escapeHTML(String(extra.norad_id)) + '</code>');
    }
    if (extra.group) rows.push('Group ' + escapeHTML(extra.group));
    if (extra.altitude_km !== undefined) {
      rows.push('Altitude ' + Math.round(Number(extra.altitude_km)) + ' km');
    }
    if (extra.propagator) rows.push('Propagator ' + escapeHTML(extra.propagator));
    if (extra.net) rows.push('NET ' + escapeHTML(String(extra.net)));
    if (extra.status) rows.push('Status ' + escapeHTML(String(extra.status)));
    if (extra.provider) rows.push('Provider ' + escapeHTML(String(extra.provider)));
    if (extra.rocket) rows.push('Rocket ' + escapeHTML(String(extra.rocket)));
    if (extra.pad) rows.push('Pad ' + escapeHTML(String(extra.pad)));
    if (extra.source) rows.push('Source ' + escapeHTML(String(extra.source)));
    rows.push('</div>');
    return rows.join('<br>');
  }

  function aeroRenderLayer(name, points) {
    const config = AERO_FEEDS.find((f) => f.name === name);
    const layer = aeroLayers[name];
    if (!config || !layer) return 0;
    layer.clearLayers();
    if (!aeroEnabled.has(name)) return 0;
    let drawn = 0;
    (points || []).forEach((point) => {
      const lat = Number(point.lat);
      const lon = Number(point.lon);
      if (!Number.isFinite(lat) || !Number.isFinite(lon)) return;
      if (Math.abs(lat) > 90 || Math.abs(lon) > 180) return;
      L.circleMarker([lat, lon], {
        radius: config.radius,
        color: config.color,
        fillColor: config.color,
        fillOpacity: 0.75,
        weight: 1,
      }).bindPopup(aeroPopup(point)).addTo(layer);
      drawn += 1;
    });
    return drawn;
  }

  async function loadAeroFeeds(force) {
    if (aeroFetching) return;
    const enabled = AERO_FEEDS.filter((f) => aeroEnabled.has(f.name));
    AERO_FEEDS.forEach((f) => {
      if (!aeroEnabled.has(f.name) && aeroLayers[f.name]) aeroLayers[f.name].clearLayers();
    });
    if (!enabled.length) {
      aeroStatus('no layers enabled');
      return;
    }
    aeroFetching = true;
    aeroStatus('loading...');
    try {
      const url = '/api/feeds?feeds=' + encodeURIComponent(enabled.map((f) => f.name).join(',')) +
        aeroBboxParam() +
        (force ? '&no_cache=1' : '');
      const response = await fetch(url, { headers: { Accept: 'application/json' } });
      if (!response.ok) throw new Error('HTTP ' + response.status);
      const data = await response.json();
      let total = 0;
      enabled.forEach((config) => {
        const points = (data.points && data.points[config.name]) || [];
        total += aeroRenderLayer(config.name, points);
      });
      aeroStatus(total + ' objects · updated ' + new Date().toLocaleTimeString());
    } catch (err) {
      aeroStatus('unavailable — ' + (err && err.message ? err.message : 'feed error'), true);
    } finally {
      aeroFetching = false;
    }
  }

  function initAerospaceLayers() {
    const host = $('#estorides-aero-toggles');
    if (!host) return;
    AERO_FEEDS.forEach((config) => {
      aeroLayers[config.name] = L.layerGroup().addTo(map);
      const row = document.createElement('label');
      row.className = 'estorides-aero-row';
      const input = document.createElement('input');
      input.type = 'checkbox';
      input.checked = aeroEnabled.has(config.name);
      input.setAttribute('data-estorides-aero-feed', config.name);
      const dot = document.createElement('i');
      dot.className = 'estorides-aero-dot';
      dot.style.background = config.color;
      const text = document.createElement('span');
      text.textContent = config.label;
      input.addEventListener('change', () => {
        if (input.checked) aeroEnabled.add(config.name);
        else aeroEnabled.delete(config.name);
        aeroPersist();
        loadAeroFeeds(false);
      });
      row.appendChild(input);
      row.appendChild(dot);
      row.appendChild(text);
      host.appendChild(row);
    });
    const refresh = $('#estorides-aero-refresh');
    if (refresh) refresh.addEventListener('click', () => loadAeroFeeds(true));
    loadAeroFeeds(false);
    window.setInterval(() => {
      if (document.hidden) return;
      const canvas = $('#map');
      if (!canvas || !canvas.classList.contains('active')) return;
      loadAeroFeeds(false);
    }, 90000);
  }

  initAerospaceLayers();

  // ---- tabs ----
  $$('.tab').forEach((t) => {
    t.addEventListener('click', () => {
      $$('.tab').forEach((x) => x.classList.remove('active'));
      $$('.tab-panel').forEach((x) => x.classList.remove('active'));
      t.classList.add('active');
      $('#tab-' + t.dataset.tab).classList.add('active');
    });
  });
  $$('.canvas-tab').forEach((t) => {
    t.addEventListener('click', () => {
      $$('.canvas-tab').forEach((x) => x.classList.remove('active'));
      $$('.map-canvas, .graph-canvas, .bundles-canvas, .timeline-canvas').forEach((x) => x.classList.remove('active'));
      t.classList.add('active');
      // Panels are keyed by the `<name>-canvas` class, not by id (the map panel's
      // id is "map", not "map-canvas"), so select by class to stay consistent.
      const panel = $('.' + t.dataset.canvas + '-canvas');
      if (panel) panel.classList.add('active');
      if (t.dataset.canvas === 'map') map.invalidateSize();
      if (t.dataset.canvas === 'graph') drawGraph();
    });
  });

  // ---- run query ----
  $('#run-btn').addEventListener('click', runQuery);
  const _lanScanBtn = $('#lan-scan-btn');
  if (_lanScanBtn) _lanScanBtn.addEventListener('click', startLanScan);
  $('#query').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') runQuery();
  });
  $('#query').addEventListener('input', () => {
    updateQueryChip(detectQueryTypeLocal($('#query').value));
  });
  $('#clear-btn').addEventListener('click', () => {
    $('#query').value = '';
    clearAll();
  });
  $('#discover-btn').addEventListener('click', startDiscover);
  $('#discover-stop').addEventListener('click', stopDiscover);

  // Live cross-search state. A run streams source results and pivoted
  // selectors over SSE so the panels fill within seconds instead of
  // blocking on the slowest source.
  let _runStream = null;
  let _runJobId = null;
  let _streamSeenSrc = new Set();
  let _streamSeenEnt = new Set();
  let _streamSrcCount = 0;
  let _streamEntCount = 0;
  // Accumulated payloads so the map, timeline and graph can be rebuilt
  // from the full set on every streamed update, exactly as the blocking
  // renderer did from one complete response.
  let _streamObsAll = [];
  let _streamEntsAll = [];
  var _runStartTs = 0;

  // Rebuild the geospatial + temporal views from everything seen so far.
  // plotPoints clears and redraws from the full coord set, so feeding it
  // the accumulated observations makes the map grow as sources resolve.
  function replotStreamData() {
    // generated_at is required by renderTimeline (it builds a Date from it);
    // streamed data has no single timestamp, so stamp "now" in seconds.
    const data = {
      observations: _streamObsAll,
      entities: _streamEntsAll,
      generated_at: Date.now() / 1000,
    };
    plotPoints(buildMapCoords(data));
    renderTimeline(data);
  }

  function stopRunStream() {
    if (_runJobId) {
      fetch('/api/run/stream/stop', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ job_id: _runJobId }),
      }).catch(() => { /* best effort */ });
    }
    if (_runStream) {
      _runStream.close();
      _runStream = null;
    }
    _runJobId = null;
  }

  // Dedicated LAN entry point: resolves the scope (query box when it
  // looks like LAN, otherwise the auto-detected private network), asks
  // permission through the blocking modal, then runs a real local
  // inventory scan. The checkbox only widens the ceiling to active;
  // without it the scan still runs passive. Results render below and
  // the graph views refresh from the fed knowledge graph.
  function renderLanResults(data) {
    showEmptyState(false);
    const mode = data.active_used ? 'passive+active' : 'passive';
    $('#results-meta').textContent =
      data.device_count + ' device(s) · ' + (data.scope_cidr || '') + ' · ' + mode;
    const list = $('#results-list');
    list.innerHTML = '';
    (data.devices || []).forEach((dev) => {
      const div = document.createElement('div');
      div.className = 'result-card';
      const head = document.createElement('div');
      head.className = 'card-head';
      const title = document.createElement('div');
      title.className = 'src';
      title.textContent = dev.mac || ((dev.ips && dev.ips[0]) || dev.device_id);
      head.appendChild(title);
      const badge = document.createElement('span');
      badge.className = 'badge';
      badge.textContent = (dev.ips || []).length + ' ip(s)';
      head.appendChild(badge);
      div.appendChild(head);
      const body = document.createElement('div');
      body.className = 'card-body';
      const lines = [];
      if (dev.ips && dev.ips.length) lines.push('IPs: ' + dev.ips.join(', '));
      if (dev.hostnames && dev.hostnames.length) lines.push('Names: ' + dev.hostnames.join(', '));
      if (dev.sources && dev.sources.length) lines.push('Seen by: ' + dev.sources.join(', '));
      const ul = document.createElement('ul');
      lines.forEach((line) => {
        const li = document.createElement('li');
        li.textContent = line;
        ul.appendChild(li);
      });
      body.appendChild(ul);
      div.appendChild(body);
      list.appendChild(div);
    });
    if (!data.device_count) {
      const empty = document.createElement('div');
      empty.className = 'result-card';
      empty.textContent = 'No devices found in ' + (data.scope_cidr || 'scope') +
        '. Devices appear here as soon as the OS neighbor table or DHCP leases know them.';
      list.appendChild(empty);
    }
    const bundleNames = data.bundle ? Object.keys(data.bundle) : [];
    if (bundleNames.length) {
      const files = document.createElement('div');
      files.className = 'result-card';
      const head = document.createElement('div');
      head.className = 'card-head';
      const title = document.createElement('div');
      title.className = 'src';
      title.textContent = 'Output bundle (machine-readable)';
      head.appendChild(title);
      files.appendChild(head);
      const body = document.createElement('div');
      body.className = 'card-body';
      const ul = document.createElement('ul');
      bundleNames.forEach((fmt) => {
        const li = document.createElement('li');
        li.textContent = fmt + ': ' + data.bundle[fmt];
        ul.appendChild(li);
      });
      body.appendChild(ul);
      files.appendChild(body);
      list.appendChild(files);
    }
  }

  async function startLanScan() {
    let scope = ($('#query').value || '').trim();
    if (!isLanQueryLocal(scope)) {
      try {
        const r = await fetch('/api/lan/scope');
        const data = await r.json();
        scope = (data && data.scope) || '';
      } catch (_) {
        scope = '';
      }
      if (!scope) {
        setStatus('no private LAN detected');
        showFriendlyError(
          'No private local network detected. Type a scope such as 192.168.1.0/24 first.',
          startLanScan,
        );
        return;
      }
      $('#query').value = scope;
    }
    const ok = await ensureLanConsent(scope);
    if (!ok) {
      setStatus('LAN scan cancelled: permission required');
      showToast('error', 'LAN scan blocked', 'Explicit permission is required.');
      return;
    }
    const active = !!($('#lan-allow-active') && $('#lan-allow-active').checked);
    setStatus('scanning LAN ' + scope + '…');
    showWorkingIndicator();
    try {
      const r = await fetch('/api/lan/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          scope_cidr: scope,
          lan_consent: true,
          allow_active: active,
          requested_contact: active ? 'active' : 'none',
        }),
      });
      const data = await r.json();
      if (!r.ok || data.refused || data.error) {
        const msg = (data && data.message) || (data && data.error) || ('HTTP ' + r.status);
        setStatus('error: ' + msg);
        setStatusDot('error');
        showFriendlyError(msg, startLanScan);
        return;
      }
      renderLanResults(data);
      if (data.notice) showToast('warning', 'Active unavailable', data.notice, 6000);
      else showToast('ok', 'LAN scan complete', data.message);
      setStatus(data.message);
      setStatusDot('done');
      try {
        await drawGraph();
      } catch (_) { /* graph refresh is best effort */ }
    } catch (e) {
      setStatusDot('error');
      setStatus('error: ' + e.message);
      showFriendlyError('Network error: ' + e.message, startLanScan);
    } finally {
      hideWorkingIndicator();
    }
  }

  async function runQuery() {
    const q = $('#query').value.trim();
    if (!q) return;
    const ok = await ensureLanConsent(q);
    if (!ok) {
      setStatus('LAN scan cancelled: permission required');
      showToast('error', 'LAN scan blocked', 'Explicit permission is required.');
      return;
    }
    updateQueryChip(detectQueryTypeLocal(q));
    showEmptyState(false);
    setRunProgress(0, window._totalSources || 0);
    showWorkingIndicator();
    bindResultFilters();
    stopRunStream();
    setStatus('starting');
    $('#run-btn').disabled = true;
    // Fresh panels for the streamed run.
    $('#results-list').innerHTML = '';
    $('#entities-list').innerHTML = '';
    $('#analysis-body').textContent = '';
    _streamSeenSrc = new Set();
    _streamSeenEnt = new Set();
    _streamSrcCount = 0;
    _streamEntCount = 0;
    _streamObsAll = [];
    _streamEntsAll = [];
    _lastRun = { query: q || '', observations: [] };
    _runStartTs = Date.now();
    clearMap();

    const profile = $('#run-profile').value;
    let start;
    try {
      const r = await fetch('/api/run/stream/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.assign({ query: q, profile }, lanRunFields(q))),
      });
      start = await r.json();
      // These refusals are final: falling back to the blocking run would
      // fail the same gate, or ignore the profile.
      if (start && typeof start.error === 'string'
          && (start.error.indexOf('lan-') === 0 || start.error === 'profile-unusable')) {
        const msg = start.message || start.error;
        setStatus('error: ' + msg);
        setStatusDot('error');
        showFriendlyError(msg, runQuery);
        $('#run-btn').disabled = false;
        setRunProgress(0, 0);
        hideWorkingIndicator();
        return;
      }
      if (!r.ok || start.error) throw new Error(start.error || ('HTTP ' + r.status));
    } catch (e) {
      if (profile) {
        // The blocking run knows no profiles: it would ask every source.
        setStatus('error: ' + e.message);
        setStatusDot('error');
        showFriendlyError(e.message, runQuery);
        $('#run-btn').disabled = false;
        hideWorkingIndicator();
        return;
      }
      // Streaming layer unavailable — fall back to the blocking run so
      // the feature degrades cleanly rather than failing.
      setStatus('stream unavailable, falling back…');
      return runQueryBlocking(q);
    }

    _runJobId = start.job_id;
    setStatus('streaming');
    _runStream = new EventSource(_sseUrl(start.stream_url));
    _runStream.addEventListener('message', (ev) => {
      let d;
      try { d = JSON.parse(ev.data); } catch (_) { return; }
      if (d && d.type) handleRunStreamEvent(d);
    });
    _runStream.addEventListener('closed', () => {
      var elapsed = '';
      if (_runStartTs) {
        var sec = Math.round((Date.now() - _runStartTs) / 1000);
        elapsed = ' ' + (sec >= 60 ? Math.floor(sec / 60) + 'm ' + (sec % 60) + 's' : sec + 's');
      }
      setStatusDot('done');
      setStatus(_streamSrcCount + ' sources · ' + _streamEntCount + ' entities' + elapsed);
      setRunProgress(window._totalSources || _streamSrcCount, window._totalSources || _streamSrcCount);
      showToast('ok', 'Run complete', _streamSrcCount + ' sources · ' + _streamEntCount + ' entities');
      stopRunStream();
      $('#run-btn').disabled = false;
      hideWorkingIndicator();
      if (typeof loadCases === 'function') setTimeout(loadCases, 800);
    });
    _runStream.onerror = function() {
      setStatusDot('error');
    };
  }

  // Blocking fallback: the original one-shot render path.
  async function runQueryBlocking(q) {
    showWorkingIndicator();
    try {
      const r = await fetch('/api/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.assign({ query: q }, lanRunFields(q))),
      });
      const data = await r.json();
      if (data.error) {
        const msg = data.message || data.error;
        setStatus('error: ' + msg);
        showFriendlyError('Run failed: ' + msg, () => runQueryBlocking(q));
        hideWorkingIndicator();
        return;
      }
      renderResult(data);
      renderTieredResults(data);
      setStatusDot('done');
      setStatus(data.sources_succeeded + '/' + data.sources_queried + ' sources · ' + data.entities.length + ' entities');
      showToast('ok', 'Run complete', data.sources_succeeded + '/' + data.sources_queried + ' sources · ' + data.entities.length + ' entities');
    } catch (e) {
      setStatusDot('error');
      setStatus('error: ' + e.message);
      showFriendlyError('Network error: ' + e.message, () => runQueryBlocking(q));
    } finally {
      $('#run-btn').disabled = false;
      setRunProgress(0, 0);
      hideWorkingIndicator();
    }
  }

  // Deep-search an entity through the full OSINT pipeline without
  // clearing existing data — appends and merges into current state.
  async function searchEntity(entityType, query) {
    if (!query) return;
    const consentOk = await ensureLanConsent(query.trim());
    if (!consentOk) {
      setStatus('LAN scan cancelled: permission required');
      showToast('error', 'LAN scan blocked', 'Explicit permission is required.');
      $('#run-btn').disabled = false;
      hideWorkingIndicator();
      return;
    }
    stopRunStream();
    showWorkingIndicator();
    setStatus('searching ' + query);
    $('#run-btn').disabled = true;
    var q = query.trim();
    try {
      var r = await fetch('/api/run/stream/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.assign({ query: q, max_depth: 0, max_steps: 30 }, lanRunFields(q))),
      });
      var start = await r.json();
      if (!r.ok || start.error) throw new Error(start.error || 'HTTP ' + r.status);
    } catch (e) {
      setStatusDot('error');
      setStatus('search failed: ' + e.message);
      $('#run-btn').disabled = false;
      hideWorkingIndicator();
      return;
    }
    _runJobId = start.job_id;
    setStatus('searching ' + query);
    _runStream = new EventSource(_sseUrl(start.stream_url));
    _runStream.addEventListener('message', function(ev) {
      var d;
      try { d = JSON.parse(ev.data); } catch (_) { return; }
      if (d && d.type) handleRunStreamEvent(d);
    });
    _runStream.addEventListener('closed', function() {
      setStatusDot('done');
      setStatus('done: ' + query + ' (' + _streamSrcCount + ' sources, ' + _streamEntCount + ' entities)');
      showToast('ok', 'Search complete', query + ': ' + _streamSrcCount + ' sources, ' + _streamEntCount + ' entities');
      stopRunStream();
      $('#run-btn').disabled = false;
      hideWorkingIndicator();
    });
    _runStream.onerror = function() {
      setStatusDot('error');
    };
  }

  function handleRunStreamEvent(d) {
    switch (d.type) {
      case 'target_start':
        setStatusDot('busy');
        setStatus('querying');
        break;
      case 'source_tick':
        setStatusDot('busy');
        if (d.source) {
          setStatus('querying ' + d.source);
        }
        break;
      case 'source_result':
        appendStreamObservation(d.observation);
        break;
      case 'entity':
        appendStreamEntity(d.entity, d.from);
        break;
      case 'target_done':
        if (d.analysis && d.analysis.content) {
          // Keep the analysis context in sync with the Results tab. We do NOT
          // overwrite _lastRun.query here — a discovered lead must never
          // replace the user's original query.
          loadAnalysisModels();
          renderAnalysis(d.analysis);
        }
        if (d.graph) renderGraphSummary(d.graph);
        break;
      case 'stopping':
        setStatus('stopping: ' + (d.reason || 'budget exhausted'));
        break;
      case 'fatal':
        setStatusDot('error');
        setStatus('error: ' + (d.error || 'pivot failed'));
        break;
    }
  }

  function appendStreamObservation(obs) {
    if (!obs || !obs.source) return;
    if (_streamSeenSrc.has(obs.source)) return;
    _streamSeenSrc.add(obs.source);
    _streamSrcCount++;
    _streamObsAll.push(obs);
    const card = buildResultCard(obs);
    $('#results-list').appendChild(card);
    populateCategoryFilter([obs.category]);
    applyResultFilters();
    setRunProgress(_streamSrcCount, window._totalSources || 0);
    $('#results-meta').innerHTML =
      `<span class="pill">${_streamSrcCount} sources</span>` +
      `<span class="pill">${_streamEntCount} entities</span>`;
    if (obs.meta && obs.meta.error) {
      showToast('warn', 'Source failed', obs.source + ' returned an error', 2500);
    }
    // Repaint the map/timeline from the full accumulated set so geolocated
    // sources (ipapi, ipinfo, nominatim) drop pins as they resolve.
    replotStreamData();
  }

  function appendStreamEntity(entity, from) {
    if (!entity || !entity.value) return;
    const sig = (entity.type || '') + '|' + (entity.value || '');
    if (_streamSeenEnt.has(sig)) return;
    _streamSeenEnt.add(sig);
    _streamEntCount++;
    _streamEntsAll.push(entity);
    const list = $('#entities-list');
    const div = document.createElement('div');
    div.className = 'entity';
    div.setAttribute('data-sig', sig);
    div.setAttribute('data-type', entity.type);
    div.setAttribute('data-value', entity.value);
    div.innerHTML = `
      <span class="type">${escapeHTML(entity.type || '')}</span>
      <span class="value">${escapeHTML(entity.value)}</span>
      <span class="srcs">via ${escapeHTML((from && from.value) || 'seed')}</span>
    `;
    div.addEventListener('click', () => {
      document.dispatchEvent(new CustomEvent('estorides:expand', {
        detail: { type: entity.type, value: entity.value },
      }));
    });
    list.appendChild(div);
    $('#results-meta').innerHTML =
      `<span class="pill">${_streamSrcCount} sources</span>` +
      `<span class="pill">${_streamEntCount} entities</span>`;
  }

  function clearAll() {
    stopRunStream();
    clearMap();
    $('#results-list').innerHTML = '';
    $('#entities-list').innerHTML = '';
    $('#analysis-body').innerHTML = '';
    $('#graph-top').innerHTML = '';
    $('#results-meta').innerHTML = '';
    $('#analysis-meta').innerHTML = '';
    $('#graph-summary').innerHTML = '';
    if (window._d3svg) window._d3svg.remove();
    if (window._d3sim) window._d3sim.stop();
    window._expansionSeen = null;
    updateQueryChip('');
    setRunProgress(0, 0);
    showEmptyState(true);
    setStatusDot('idle');
    setStatus('idle');
    _streamSeenSrc = new Set();
    _streamSeenEnt = new Set();
    _streamSrcCount = 0;
    _streamEntCount = 0;
    _streamObsAll = [];
    _streamEntsAll = [];
    _lastRun = { query: '', observations: [] };
    _runStartTs = 0;
  }

  function setStatus(s) {
    $('#footer-status').textContent = s;
    $('#last-run').textContent = s;
  }

  // ---- result rendering ----
  function renderResult(data) {
    showEmptyState(false);
    bindResultFilters();
    // Keep the current query + results in sync so re-analysis uses the data
    // actually shown in the Results tab.
    _lastRun = { query: data.query || '', observations: [] };
    _streamObsAll = (data.observations || []).slice();
    // results panel
    const meta = data.sources_queried
      ? `<span class="pill">${data.sources_succeeded}/${data.sources_queried} sources</span>` +
        `<span class="pill">${data.entities.length} entities</span>` +
        `<span class="pill">${data.graph.summary?.node_count || 0} nodes</span>` +
        `<span class="pill">${data.graph.summary?.edge_count || 0} edges</span>`
      : '';
    $('#results-meta').innerHTML = meta;
    const list = $('#results-list');
    list.innerHTML = '';
    const categories = [];
    (data.observations || []).forEach((obs) => {
      list.appendChild(buildResultCard(obs));
      if (obs.category) categories.push(obs.category);
    });
    populateCategoryFilter(categories);
    applyResultFilters();

    // entities
    renderEntities(data.entities || []);

    // analysis
    loadAnalysisModels();
    renderAnalysis(data.analysis || {});

    // graph
    renderGraphSummary(data.graph);

    // map
    plotPoints(buildMapCoords(data));

    // timeline
    renderTimeline(data);
  }

  // ---- analysis: model selector + streaming re-run (with thinking) ----
  let _lastRun = { query: '', observations: [] };
  let _selectedModel = null;
  let _analyzing = false;
  let _analysisAbort = null;

  function loadAnalysisModels() {
    fetch('/api/ollama-status').then((r) => r.json()).then((st) => {
      const models = Array.isArray(st.models) ? st.models : [];
      renderAnalysisModels(models);
    }).catch(() => { /* non-fatal; selector stays empty */ });
  }

  function renderAnalysisModels(models) {
    const bar = $('#analysis-models');
    if (!bar) return;
    bar.innerHTML = '';
    // "auto" mirrors the original ollama/deepseek backend pill: pick the
    // auto-detected fast local model.
    const auto = makeModelPill('auto', 'auto', _selectedModel === null);
    bar.appendChild(auto);
    models.forEach((m) => {
      bar.appendChild(makeModelPill(m, m, m === _selectedModel));
    });
  }
  function makeModelPill(label, model, active) {
    const chip = document.createElement('button');
    chip.type = 'button';
    chip.className = 'model-chip' + (active ? ' active' : '');
    chip.textContent = label;
    chip.title = 'Analyse with ' + label;
    chip.addEventListener('click', () => {
      _selectedModel = (model === 'auto') ? null : model;
      reanalyze();
    });
    return chip;
  }

  function renderAnalysis(a) {
    const meta = $('#analysis-meta');
    if (meta) {
      meta.innerHTML = a.backend
        ? `<span class="pill">${escapeHTML(a.backend)}</span><span class="pill">${escapeHTML(a.model || '')}</span>`
        : '';
    }
    const body = $('#analysis-body');
    if (body) renderMarkdownInto(body, a.content || '(no analysis)');
    setThinkingVisible(false);
  }

  // Node-only Markdown renderer (CodeQL #38). Remote LLM text must never
  // travel as an HTML string into an innerHTML sink: parse, sanitize and
  // append nodes in one step so there is no string round-trip to flag.
  function renderMarkdownInto(el, text) {
    const src = String(text == null ? '' : text);
    let html = '';
    if (typeof window.marked === 'function') {
      try {
        html = window.marked.parse(src);
      } catch (_e) { html = ''; }
    }
    if (!html) {
      el.textContent = src;
      return;
    }
    setSanitizedHTML(el, html);
  }

  function setThinkingVisible(show) {
    const wrap = $('#analysis-thinking-wrap');
    if (wrap) wrap.hidden = !show;
    const pre = $('#analysis-thinking');
    if (pre) pre.hidden = !show;
  }

  function toggleThinking() {
    const pre = $('#analysis-thinking');
    if (pre) pre.hidden = !pre.hidden;
  }

  function reanalyze() {
    if (_analyzing || !_lastRun.query) return;
    _analyzing = true;
    const body = $('#analysis-body');
    const thinking = $('#analysis-thinking');
    const wrap = $('#analysis-thinking-wrap');
    if (body) body.textContent = '';
    if (thinking) thinking.textContent = '';
    if (wrap) {
      wrap.hidden = false;
      thinking.hidden = true;
    }
    const toggle = $('#analysis-thinking-toggle');
    if (toggle) { toggle.textContent = 'Show thinking'; toggle.disabled = false; }
    if (_analysisAbort) _analysisAbort.abort();
    _analysisAbort = new AbortController();

    // The target being assessed = the current query box (if the user typed
    // something) else the last completed run.
    const boxQ = ($('#query') ? $('#query').value.trim() : '') || '';
    const target = boxQ || _lastRun.query;

    const payload = {
      query: target,
      // Analyse the data currently shown in the Results tab.
      observations: _streamObsAll.slice(),
      model: _selectedModel,
      // qwen3.8 runs on CPU/RAM, not VRAM — be generous.
      timeout_s: 900,
    };

    fetch('/api/analyze/stream', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal: _analysisAbort.signal,
    }).then((resp) => {
      if (!resp.ok || !resp.body) throw new Error('HTTP ' + resp.status);
    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let buf = '';
    let acc = '';
    let _renderPending = false;
    const scheduleRender = () => {
      if (_renderPending) return;
      _renderPending = true;
      requestAnimationFrame(() => { _renderPending = false; if (body) renderMarkdownInto(body, acc); });
    };
    const flush = () => {
      const lines = buf.split('\n');
      buf = lines.pop() || '';
      lines.forEach((raw) => {
        const line = raw.trim();
        if (!line || line.startsWith(':')) return;
        if (line.startsWith('data: ')) {
          try {
            const ev = JSON.parse(line.slice(6));
            if (ev.kind === 'thinking') {
              if (thinking) { thinking.textContent += ev.text; thinking.scrollTop = thinking.scrollHeight; }
            } else if (ev.kind === 'content') {
              acc += ev.text;
              scheduleRender();
            } else if (ev.kind === 'error') {
              if (body) body.innerHTML = '<p class="analysis-error">Analysis failed: ' + escapeHTML(ev.text) + '</p>';
            }
          } catch (_e) { /* ignore partial fragments */ }
        }
      });
    };
      const pump = () => {
        return reader.read().then(({ done, value }) => {
          if (done) { flush(); return; }
          buf += decoder.decode(value, { stream: true });
          flush();
          return pump();
        });
      };
      return pump();
    }).catch((err) => {
      if (err && err.name !== 'AbortError' && body) {
        body.textContent = 'Analysis failed: ' + err.message;
      }
    }).finally(() => {
      _analyzing = false;
    });
  }

  // Analyse a single graph/fusion entity: seed the analysis context with the
  // entity's own data (kept in the Results context so re-analysis uses it) and
  // stream an assessment into the Analysis tab.
  function analyseEntity(value, type, node) {
    const obs = {
      source: 'graph',
      category: type || 'entity',
      parsed: { type: type || '', value: value, attributes: (node && node.attributes) || {} },
    };
    _lastRun = { query: value, observations: [] };
    if (!_streamObsAll.some((o) => o.parsed && o.parsed.value === value)) {
      _streamObsAll.push(obs);
    }
    switchSidebarTab(2);
    loadAnalysisModels();
    renderAnalysis({});
    reanalyze();
  }

  // ---- v1.1: click-to-expand ----
  // Called from two places:
  //   1. The "Resolve & expand" button in a Leaflet popup.
  //   2. A click on a row in the Entities tab.
  //   3. A `document` CustomEvent('estorides:expand', {detail:{type,value}})
  //      fired by the v1.2 background discoverer when it streams
  //      a new entity into the panel.
  // Hits /api/intel/resolve?type=...&id=... and merges the
  // returned nodes/links into both the D3 graph AND the map.
  // Cached by the server (24h TTL) so a re-click is instant.
  document.addEventListener('estorides:expand', (ev) => {
    const d = ev.detail || {};
    if (d.type && d.value) {
      expandNode(d.type, d.value);
    }
  });
  let _expanding = false;
  async function expandNode(type, value) {
    if (_expanding) return;
    _expanding = true;
    setStatus(`expanding ${type}:${value}...`);
    let payload;
    try {
      const r = await fetch('/api/intel/resolve?type=' +
        encodeURIComponent(type) + '&id=' + encodeURIComponent(value));
      payload = await r.json();
    } catch (e) {
      setStatus('expand failed: ' + e);
      _expanding = false;
      return;
    }
    if (payload.error) {
      setStatus('expand: ' + payload.error);
      _expanding = false;
      return;
    }
    const added = await mergeExpansionIntoGraph(payload);
    setStatus(`expanded ${type}:${value} → +${added.nodes} nodes, +${added.links} links`);
    _expanding = false;
  }

  // Merge a /api/intel/resolve response into the current D3 graph
  // and Leaflet map. Idempotent: re-clicking the same node won't
  // duplicate edges. Returns {nodes, links} counts of what was
  // actually added.
  // Every merge pushes a batch onto window._graphBatches so Ctrl+Z
  // (window.undoGraph) can pop it and repaint without that batch.
  function mergeExpansionIntoGraph(payload) {
    const nodes = payload.nodes || [];
    const links = payload.links || [];
    // Dedupe by id (so a re-click doesn't pile on duplicates).
    if (!window._expansionSeen) window._expansionSeen = new Set();
    if (!window._graphBatches) window._graphBatches = [];
    const seen = window._expansionSeen;
    const addedNodes = [], addedLinks = [];
    nodes.forEach((n) => {
      if (!n || seen.has(n.id)) return;
      seen.add(n.id);
      addedNodes.push(n);
    });
    links.forEach((l) => {
      const k = (l.source || '') + '|' + (l.target || '') + '|' + (l.relation || '');
      if (seen.has('link:' + k)) return;
      seen.add('link:' + k);
      addedLinks.push(l);
    });
    const newNodes = addedNodes.length, newLinks = addedLinks.length;
    // Repaint D3 with the new nodes/links.
    if (newNodes || newLinks) {
      window._graphBatches.push({ nodes: addedNodes, links: addedLinks });
      if (window._graphBatches.length > 50) window._graphBatches.shift();
      drawGraphWithExtras(nodes, links);
    }
    // For each new node, drop a marker on the map: precise lat/lon when
    // present, otherwise fall back to the country centroid so a resolved
    // country/geo node still enriches the map from a graph click.
    nodes.forEach((n) => {
      const p = n.properties || {};
      const lat = p.lat || p.latitude;
      const lon = p.lon || p.lng || p.longitude;
      let mlat, mlon;
      if (validCoord(parseFloat(lat), parseFloat(lon))) {
        mlat = parseFloat(lat); mlon = parseFloat(lon);
      } else {
        const cc = p.code || p.countryCode || p.country_code;
        if (cc && COUNTRY_CENTROIDS[cc]) { mlon = COUNTRY_CENTROIDS[cc][0]; mlat = COUNTRY_CENTROIDS[cc][1]; }
      }
      if (mlat == null) return;
      L.circleMarker([mlat, mlon], {
        radius: 5,
        color: '#ff9e64',
        fillColor: '#ff9e64',
        fillOpacity: 0.7,
        weight: 1,
        dashArray: '4 3',
      })
        .bindPopup(
          `<b>${escapeHTML(n.label || n.id)}</b><br>` +
          `<small>${escapeHTML(n.type || n.kind || '')}</small><br>` +
          (p.source ? `<i>via: ${escapeHTML(p.source)}</i>` : '')
        )
        .addTo(map);
      mapMarkers.push({ _expansion: true });
    });
    return { nodes: newNodes, links: newLinks };
  }

  // Re-draws the D3 graph with the original nodes/edges PLUS
  // any extras passed in (from a /api/intel/resolve call). The
  // extras are translated to the shape the drawGraph() function
  // already understands (id, label, type, color, size).
  function drawGraphWithExtras(extraNodes, extraLinks) {
    // Fetch the live graph and merge.
    return fetch('/api/graph?limit=300').then((r) => r.json()).then((data) => {
      const seen = new Set();
      const mergedNodes = [];
      (data.nodes || []).forEach((n) => {
        if (seen.has(n.id)) return;
        seen.add(n.id);
        mergedNodes.push(n);
      });
      (extraNodes || []).forEach((n) => {
        if (seen.has(n.id)) return;
        seen.add(n.id);
        // Freshly resolved nodes have no server-side cluster/level yet —
        // they join the rendered surface as un-clustered raw data and get
        // properly classified on the next full /api/graph fetch.
        mergedNodes.push({
          id: n.id, label: n.label || n.id, type: n.type || n.kind || 'entity',
          color: '#ff9e64', cluster_color: '#ff9e64', size: 6,
          cluster: -1, level: 'data', properties: n.properties || {},
        });
      });
      const mergedLinks = [];
      const seenLink = new Set();
      function pushLink(src, tgt, rel, inter) {
        const k = src + '|' + tgt + '|' + (rel || '');
        if (seenLink.has(k)) return;
        seenLink.add(k);
        mergedLinks.push({ source: src, target: tgt, relation: rel, inter_cluster: !!inter });
      }
      (data.edges || []).forEach((e) => pushLink(e.source, e.target, e.relation, e.inter_cluster));
      (extraLinks || []).forEach((e) => pushLink(e.source, e.target, e.relation));
      // graph_force3d: publish the merged set as the source of truth so the
      // 3D engine (and the filters) see resolver/transform expansions.
      window._graphData = {
        nodes: mergedNodes, edges: mergedLinks,
        clusters: data.clusters || deriveClusters(mergedNodes),
      };
      // Exclusive render: while the 3D engine owns the canvas, updating
      // window._graphData is enough (graph_force.js sync loop reloads the
      // 3D scene). Repainting the D3 SVG here would stack it on top of 3D.
      if (is3DActive()) return;
      renderGraphCore(mergedNodes, mergedLinks, data.clusters || deriveClusters(mergedNodes));
    });
  }

  // True while the force-graph module owns the canvas in 3D mode.
  function is3DActive() {
    try {
      return !!(window.GF && window.GF.state && window.GF.state.engine === '3d');
    } catch (e) { return false; }
  }

  // =====================================================================
  // v1.3 — interactive graph intelligence (node expand + pivot transforms)
  // =====================================================================
  // Node colour = cluster, ring = intelligence tier. Left-click expands
  // (resolver + VT relationships) and selects; right-click opens the
  // transform menu; clicking a dashed inter-cluster link shows the
  // cross-referenced bridge tooltip.

  const LEVEL_COLORS = {
    data: '#6b7280', information: '#5fb4ff',
    intelligence: '#f6bd16', counter_intelligence: '#ff5c5c',
  };
  const LEVEL_STROKE = {
    data: 1, information: 2, intelligence: 3, counter_intelligence: 3.5,
  };
  const CLUSTER_PALETTE = (TELEMETRY.cluster_palette || [
    '#5B8FF9', '#5AD8A6', '#F6BD16', '#E8684A', '#6DC8EC',
    '#9270CA', '#FF9D4D', '#269A99', '#FF99C3', '#A0D911',
    '#FF6B6B', '#36CFC9', '#B37FEB', '#FFC53D', '#7CB305',
  ]);

  // Map a graph node's type/kind onto a resolver/transform entity type.
  function resolverTypeFor(node) {
    const t = String(node.type || node.kind || '').toLowerCase();
    return ({
      ipv4: 'ip', ipv6: 'ip', ip: 'ip', domain: 'domain', email: 'email',
      cve: 'cve', btc_address: 'btc_address', eth_address: 'eth_address',
      md5: 'file', sha1: 'file', sha256: 'file', hash: 'file', file: 'file',
      person: 'person', company: 'company', org: 'company',
      country: 'country', username: 'username',
    }[t]) || t;
  }

  // ---- per-user intel-level overrides (persisted in localStorage) ----
  const LEVEL_STORE_KEY = 'estorides.levelOverrides';
  let _levelOverrides = {};
  try { _levelOverrides = JSON.parse(localStorage.getItem(LEVEL_STORE_KEY) || '{}'); }
  catch (_) { _levelOverrides = {}; }
  function saveLevelOverrides() {
    try { localStorage.setItem(LEVEL_STORE_KEY, JSON.stringify(_levelOverrides)); }
    catch (_) { /* storage may be unavailable; non-fatal */ }
  }
  function levelOf(node) {
    return _levelOverrides[node.id] || node.level || 'data';
  }

  function clusterColor(cid, clusters) {
    if (cid == null || cid < 0) return '#888';
    const c = (clusters || []).find((x) => x.id === cid);
    return safeColor((c && c.color) || CLUSTER_PALETTE[cid % CLUSTER_PALETTE.length]);
  }

  // Cluster colors come from remote data (TELEMETRY.cluster_palette and
  // per-cluster `color`). Treat them as hostile: only accept a CSS-safe hex
  // or rgb() colour, else fall back to a neutral grey. This keeps a
  // tampered value from ever carrying CSS/HTML into the graph overlays.
  function safeColor(v) {
    const s = String(v || '').trim();
    if (/^#[0-9a-fA-F]{3,8}$/.test(s)) return s;
    if (/^rgba?\(\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3}(?:\s*,\s*[\d.]+)?\s*\)$/.test(s)) return s;
    return '#888';
  }

  // Build a clusters[] summary from a flat node list (used after a merge
  // when the server-side clusters array isn't carried along).
  function deriveClusters(nodes) {
    const agg = {};
    nodes.forEach((n) => {
      const cid = (n.cluster == null) ? -1 : n.cluster;
      if (cid < 0) return;
      const a = agg[cid] || (agg[cid] = { id: cid, size: 0, color: safeColor(n.cluster_color) || clusterColor(cid), label: '' });
      a.size++;
      if (!a.label) a.label = n.label || n.type || '';
    });
    return Object.values(agg);
  }

  // ---- floating overlays (tooltip + context menu) ----
  function hideTooltip() {
    setVisible($('#graph-tooltip'), false);
  }
  // Central sanitizer (CodeQL #38). DOMPurify is the sanitizer CodeQL
  // models, so remote markup reaches the sink only through
  // DOMPurify.sanitize: no custom-sanitizer blind spot. Policy forbids
  // executable elements (script/iframe/object/...) and active attributes
  // (on*/style/srcdoc/formaction); DOMPurify's default URI filter already
  // drops javascript:/data:/vbscript:/file:/blob: URLs. When the vendored
  // library is unavailable the caller fails closed to plain text.
  var PURIFY_FORBID_TAGS = ['script', 'iframe', 'object', 'embed', 'style',
    'link', 'meta', 'base', 'form', 'button', 'input', 'select', 'textarea',
    'option', 'frame', 'frameset', 'applet', 'marquee'];
  var PURIFY_FORBID_ATTR = ['style', 'srcdoc', 'formaction'];
  function purifyHTML(html) {
    if (window.DOMPurify && typeof window.DOMPurify.sanitize === 'function') {
      return window.DOMPurify.sanitize(String(html || ''), {
        FORBID_TAGS: PURIFY_FORBID_TAGS,
        FORBID_ATTR: PURIFY_FORBID_ATTR,
      });
    }
    return null;
  }
  // Append hostile markup: sanitize with DOMPurify, assign once. When the
  // library is missing, fall back to inert plain text (fail-closed).
  function setSanitizedHTML(el, html) {
    const clean = purifyHTML(html);
    el.textContent = '';
    if (clean === null) {
      el.textContent = String(html == null ? '' : html);
      return;
    }
    el.innerHTML = clean;
  }
  function showTooltipAt(ev, html, paint) {
    const el = $('#graph-tooltip');
    if (!el) return;
    const host = $('#graph-canvas').getBoundingClientRect();
    setSanitizedHTML(el, html);
    if (typeof paint === 'function') paint(el);
    setVisible(el, true, 'block');
    el.style.left = (ev.clientX - host.left + 12) + 'px';
    el.style.top = (ev.clientY - host.top + 12) + 'px';
  }
  function hideContextMenu() {
    setVisible($('#graph-context-menu'), false);
  }

  // Cross-referenced tooltip for an inter-cluster (bridge) link.
  function showBridgeTooltip(ev, d, clusters) {
    const s = d.source, t = d.target;
    const cs = clusterColor(s.cluster, clusters), ct = clusterColor(t.cluster, clusters);
    const labelFor = (cid) => {
      const c = (clusters || []).find((x) => x.id === cid);
      return c ? (c.label || ('cluster ' + cid)) : ('cluster ' + cid);
    };
    showTooltipAt(ev, `
      <div class="tt-title">Cross-reference</div>
      <div class="tt-row"><span class="tt-chip" data-cluster-color></span>
        <span class="tt-rel">${escapeHTML(d.relation || 'related')}</span>
        <span class="tt-chip" data-cluster-color></span></div>
      <div class="tt-row"><b>${escapeHTML(s.label || s.id)}</b> <small>${escapeHTML(s.type || '')}</small></div>
      <div class="tt-row"><b>${escapeHTML(t.label || t.id)}</b> <small>${escapeHTML(t.type || '')}</small></div>
      <div class="tt-foot">bridges ${escapeHTML(labelFor(s.cluster))} ↔ ${escapeHTML(labelFor(t.cluster))}</div>
    `, (root) => {
      // CSP-safe: dynamic per-cluster colour goes through the CSSOM,
      // not an inline `style="background:…"` attribute. `style-src`
      // only governs attribute parsing, not property assignment.
      const chips = root.querySelectorAll('.tt-chip');
      if (chips[0]) chips[0].style.background = cs;
      if (chips[1]) chips[1].style.background = ct;
      // The labels were dropped to keep the template literal
      // attribute-free; restore them now via textContent.
      if (chips[0]) chips[0].textContent = labelFor(s.cluster);
      if (chips[1]) chips[1].textContent = labelFor(t.cluster);
    });
  }

  function showNodeTooltip(ev, d) {
    showTooltipAt(ev, `
      <div class="tt-title">${escapeHTML(d.label || d.id)}</div>
      <div class="tt-row"><small>${escapeHTML(d.type || '')}</small></div>
      <div class="tt-row"><span class="lvl-dot lvl-${levelOf(d)}"></span>${levelOf(d).replace('_', '-')}</div>
      <button class="tt-analyse" type="button">Analyse entity</button>
    `, (root) => {
      const btn = root.querySelector('.tt-analyse');
      if (btn) {
        btn.addEventListener('click', (ev2) => {
          ev2.stopPropagation();
          hideTooltip();
          analyseEntity(d.label || d.id, d.type || '', d);
        });
      }
    });
  }

  // ---- context menu: transforms grouped by intel tier ----
  function showContextMenu(ev, d) {
    const menu = $('#graph-context-menu');
    if (!menu) return;
    const type = resolverTypeFor(d);
    const value = d.label || d.id;
    const host = $('#graph-canvas').getBoundingClientRect();
    menu.innerHTML = '<div class="ctx-head">' + escapeHTML(value) +
      ' <small>' + escapeHTML(type) + '</small></div>' +
      '<div class="ctx-item" data-act="expand">⤴ Expand (resolve)</div>' +
      '<div class="ctx-item" data-act="deepsearch">∘ Deep search</div>' +
      '<div class="ctx-item" data-act="focus">⊙ Focus</div>' +
      '<div class="ctx-item" data-act="analyse">Analyse entity</div>' +
      '<div class="ctx-sub">Set intel level</div>' +
      ['data', 'information', 'intelligence', 'counter_intelligence'].map((lv) =>
        '<div class="ctx-item ctx-level" data-level="' + lv + '"><span class="lvl-dot lvl-' + lv + '"></span>' +
        lv.replace('_', '-') + '</div>').join('') +
      '<div class="ctx-loading">loading transforms…</div>';
    setVisible(menu, true, 'block');
    menu.style.left = (ev.clientX - host.left) + 'px';
    menu.style.top = (ev.clientY - host.top) + 'px';

    menu.querySelector('[data-act="expand"]').onclick = () => {
      hideContextMenu();
      const rt = resolverTypeFor(d);
      if (rt) expandNode(rt, value);
    };
    menu.querySelector('[data-act="deepsearch"]').onclick = () => {
      hideContextMenu();
      var q = value;
      // For known types, use the raw query format the orchestrator expects
      if (type === 'ip' || type === 'domain' || type === 'email' || type === 'cve') {
        q = value;
      }
      searchEntity(type, q);
    };
    menu.querySelector('[data-act="focus"]').onclick = () => { hideContextMenu(); focusNode(d); };
    menu.querySelector('[data-act="analyse"]').onclick = () => {
      hideContextMenu();
      analyseEntity(value, type, d);
    };
    menu.querySelectorAll('.ctx-level').forEach((el) => {
      el.onclick = () => { setNodeLevel(d, el.getAttribute('data-level')); hideContextMenu(); };
    });

    // Lazy-load the type's transforms and append them grouped by tier.
    fetch('/api/transforms?type=' + encodeURIComponent(type))
      .then((r) => r.json())
      .then((j) => {
        const loading = menu.querySelector('.ctx-loading');
        if (loading) loading.remove();
        const tr = (j && j.transforms) || [];
        if (!tr.length) { menu.insertAdjacentHTML('beforeend', '<div class="ctx-empty">no transforms</div>'); return; }
        let lastTier = '';
        tr.forEach((t) => {
          if (t.tier !== lastTier) {
            lastTier = t.tier;
            menu.insertAdjacentHTML('beforeend',
              '<div class="ctx-sub ctx-tier-' + t.tier + '">' + t.tier.replace('_', '-') + '</div>');
          }
          const item = document.createElement('div');
          item.className = 'ctx-item ctx-transform';
          item.title = t.description || '';
          item.textContent = t.label;
          item.title = (t.description || '') + ' (shift+click: live stream)';
          item.onclick = (ev) => {
            hideContextMenu();
            if (ev && ev.shiftKey) runTransformStream(t.id, type, value);
            else runTransform(t.id, type, value);
          };
          menu.appendChild(item);
        });
      })
      .catch(() => { /* menu still usable for expand/focus/level */ });
  }

  function setNodeLevel(d, level) {
    _levelOverrides[d.id] = level;
    saveLevelOverrides();
    d.level = level;
    applyLevelStyles();
    if (window._selectedNodeId === d.id) selectNode(d);
  }

  // Re-apply level rings to every rendered node circle.
  function applyLevelStyles() {
    if (!window._nodeSel) return;
    window._nodeSel.select('circle.node')
      .attr('stroke', (d) => LEVEL_COLORS[levelOf(d)])
      .attr('stroke-width', (d) => LEVEL_STROKE[levelOf(d)])
      .attr('stroke-dasharray', (d) => levelOf(d) === 'counter_intelligence' ? '2 2' : null);
  }

  function focusNode(d) {
    if (!window._d3svg || d.x == null) return;
    const container = $('#graph-canvas');
    const bar = $('#gf-toolbar');
    const barH = (bar && !bar.hidden) ? bar.offsetHeight : 0;
    const W = container.clientWidth, H = Math.max(50, container.clientHeight - barH);
    const t = d3.zoomIdentity.translate(W / 2 - d.x * 1.4, H / 2 - d.y * 1.4).scale(1.4);
    window._d3svg.transition().duration(400).call(d3.zoom().on('zoom', (e) => {
      window._d3svg.select('g').attr('transform', e.transform);
    }).transform, t);
  }
  window.focusNode = focusNode;

  // Run a graph pivot transform and merge the result into the graph+map.
  async function runTransform(transformId, type, value) {
    setStatus(`transform ${transformId}…`);
    try {
      const r = await fetch('/api/transform/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ transform_id: transformId, type, value }),
      });
      const payload = await r.json();
      if (payload.error) { setStatus('transform: ' + payload.error); return; }
      const added = await mergeExpansionIntoGraph(payload);
      setStatus(`transform ${transformId} → +${added.nodes} nodes, +${added.links} links (Ctrl+Z undo)`);
    } catch (e) {
      setStatus('transform failed: ' + e);
    }
  }

  // Stream a transform over SSE so the graph "explodes" progressively.
  // Shift+click on a context-menu transform uses this path; plain click
  // keeps the single-POST path above. Both merge through the same dedupe
  // (_expansionSeen) and history (_graphBatches) machinery.
  async function runTransformStream(transformId, type, value) {
    setStatus(`transform ${transformId} (stream)…`);
    const url = '/api/transform/stream?transform_id=' + encodeURIComponent(transformId) +
      '&type=' + encodeURIComponent(type) + '&value=' + encodeURIComponent(value);
    const buf = { nodes: [], links: [] };
    let tick = 0;
    const flush = () => {
      if (!buf.nodes.length && !buf.links.length) return;
      mergeExpansionIntoGraph({ nodes: buf.nodes.splice(0), links: buf.links.splice(0) });
    };
    try {
      const r = await fetch(url, { headers: { Accept: 'text/event-stream' } });
      if (!r.ok || !r.body) { setStatus('transform stream: HTTP ' + r.status); return; }
      const reader = r.body.getReader();
      const dec = new TextDecoder();
      let text = '', evName = '';
      for (;;) {
        const { done, value: chunk } = await reader.read();
        if (done) break;
        text += dec.decode(chunk, { stream: true });
        let idx;
        while ((idx = text.indexOf('\n\n')) >= 0) {
          const frame = text.slice(0, idx);
          text = text.slice(idx + 2);
          let ev = 'message', data = '';
          frame.split('\n').forEach((line) => {
            if (line.startsWith('event:')) ev = line.slice(6).trim();
            else if (line.startsWith('data:')) data += line.slice(5).trim();
          });
          evName = ev;
          if (ev === 'node') {
            try { buf.nodes.push(JSON.parse(data)); } catch (_) { /* skip */ }
          } else if (ev === 'link') {
            try { buf.links.push(JSON.parse(data)); } catch (_) { /* skip */ }
          } else if (ev === 'done') {
            flush();
            setStatus(`transform ${transformId} (stream) → merged (Ctrl+Z undo)`);
            return;
          } else if (ev === 'error') {
            setStatus('transform stream: ' + data);
            return;
          }
          if (++tick % 10 === 0) {
            flush();
            setStatus(`transform ${transformId} (stream)… +${buf.nodes.length}n +${buf.links.length}l`);
          }
        }
      }
      flush();
      void evName;
      setStatus(`transform ${transformId} (stream) → merged (Ctrl+Z undo)`);
    } catch (e) {
      setStatus('transform stream failed: ' + e);
    }
  }
  window.runTransformStream = runTransformStream;

  // Undo the last graph expansion (transform / resolve). Rebuilds the
  // dedupe set from the surviving batches and repaints the base graph
  // plus those extras — the popped batch vanishes from the canvas.
  function undoGraph() {
    const batches = window._graphBatches || [];
    if (!batches.length) { setStatus('nothing to undo'); return false; }
    batches.pop();
    const seen = new Set();
    const allNodes = [], allLinks = [];
    batches.forEach((b) => {
      (b.nodes || []).forEach((n) => {
        if (seen.has(n.id)) return;
        seen.add(n.id);
        allNodes.push(n);
      });
      (b.links || []).forEach((l) => {
        const k = (l.source || '') + '|' + (l.target || '') + '|' + (l.relation || '');
        if (seen.has('link:' + k)) return;
        seen.add('link:' + k);
        allLinks.push(l);
      });
    });
    window._expansionSeen = seen;
    drawGraphWithExtras(allNodes, allLinks);
    setStatus(`undo → ${batches.length} expansion(s) left`);
    return true;
  }
  window.undoGraph = undoGraph;
  document.addEventListener('keydown', (ev) => {
    const t = ev.target;
    const typing = t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable);
    if ((ev.ctrlKey || ev.metaKey) && !ev.shiftKey && (ev.key === 'z' || ev.key === 'Z') && !typing) {
      ev.preventDefault();
      undoGraph();
    }
  });

  // ---- side inspector panel ----
  function selectNode(d) {
    window._selectedNodeId = d.id;
    const panel = $('#graph-inspector');
    if (!panel) return;
    setVisible(panel, true, 'block');
    $('#inspector-title').textContent = d.label || d.id;
    const type = resolverTypeFor(d);
    const value = d.label || d.id;
    const props = d.properties || {};
    const body = $('#inspector-body');
    body.textContent = '';
    function add(container, tag, className) {
      const el = document.createElement(tag);
      if (className) el.className = className;
      container.appendChild(el);
      return el;
    }
    function addText(container, tag, className, text) {
      const el = add(container, tag, className);
      el.textContent = text;
      return el;
    }
    const meta = add(body, 'div', 'insp-meta');
    addText(meta, 'span', 'pill', d.type || '');
    const lvlPill = add(meta, 'span', 'pill');
    const dot = add(lvlPill, 'span', 'lvl-dot lvl-' + levelOf(d));
    lvlPill.appendChild(document.createTextNode(levelOf(d).replace('_', '-')));
    if (d.cluster >= 0) {
      addText(meta, 'span', 'pill', 'cluster ' + d.cluster);
    }
    const intelSec = add(body, 'div', 'insp-section');
    intelSec.textContent = 'Intel level';
    const sel = add(intelSec, 'select');
    sel.id = 'insp-level';
    ['data', 'information', 'intelligence', 'counter_intelligence'].forEach(function (lv) {
      const opt = document.createElement('option');
      opt.value = lv;
      if (levelOf(d) === lv) opt.selected = true;
      opt.textContent = lv.replace('_', '-');
      sel.appendChild(opt);
    });
    sel.onchange = function (e) { setNodeLevel(d, e.target.value); };
    const propSec = add(body, 'div', 'insp-section');
    propSec.textContent = 'Properties';
    const propKeys = Object.keys(props).filter(function (k) {
      return props[k] != null && props[k] !== '';
    }).slice(0, 12);
    if (propKeys.length === 0) {
      addText(body, 'div', 'insp-empty', 'no properties');
    } else {
      propKeys.forEach(function (k) {
        const row = add(body, 'div', 'insp-prop');
        addText(row, 'span', null, k);
        const code = add(row, 'code', null);
        code.textContent = String(props[k]);
      });
    }
    const transfSec = add(body, 'div', 'insp-section');
    transfSec.textContent = 'Transforms';
    const transfBox = add(body, 'div', 'insp-transforms');
    transfBox.id = 'insp-transforms';
    transfBox.textContent = 'loading...';
    $('#insp-level').onchange = (e) => setNodeLevel(d, e.target.value);
    fetch('/api/transforms?type=' + encodeURIComponent(type))
      .then((r) => r.json())
      .then((j) => {
        const box = $('#insp-transforms');
        if (!box) return;
        const tr = (j && j.transforms) || [];
        if (!tr.length) { box.innerHTML = '<div class="insp-empty">none for this type</div>'; return; }
        box.innerHTML = '';
        let lastTier = '';
        tr.forEach((t) => {
          if (t.tier !== lastTier) {
            lastTier = t.tier;
            box.insertAdjacentHTML('beforeend',
              `<div class="insp-tier ctx-tier-${t.tier}">${t.tier.replace('_', '-')}</div>`);
          }
          const b = document.createElement('button');
          b.className = 'insp-tbtn';
          b.title = t.description || '';
          b.textContent = t.label;
          b.onclick = (ev) => {
            if (ev && ev.shiftKey) runTransformStream(t.id, type, value);
            else runTransform(t.id, type, value);
          };
          box.appendChild(b);
        });
      })
      .catch(() => { const box = $('#insp-transforms'); if (box) box.innerHTML = '<div class="insp-empty">unavailable</div>'; });
  }
  window.selectNode = selectNode;
  // Bridge for the force-graph module (graph_force3d): static/js/graph_force.js
  // runs in its own IIFE and reuses these renderer-agnostic helpers so the
  // 3D view keeps expand/transform/inspector behaviour identical to 2D.
  window.EstoridesGraph = {
    selectNode, expandNode, showContextMenu, showNodeTooltip,
    hideTooltip, hideContextMenu, showBridgeTooltip, focusNode,
    resolverTypeFor, safeColor, clusterColor, colorForKind, levelOf,
    LEVEL_COLORS, escapeHTML, setVisible, analyseEntity, deriveClusters,
    redraw2D: function (n, e, c) { renderGraphCore(n, e, c); },
  };

  // ---- unified force-graph renderer (clusters + rings + interactions) ----
  function renderGraphCore(nodes, edges, clusters) {
    if (window._d3svg) window._d3svg.remove();
    hideContextMenu();
    hideTooltip();
    // /api/graph emits edges with embedded node objects as endpoints; the
    // simulation needs plain id strings so links resolve to live nodes.
    edges = (edges || []).map(function (e) {
      if (!e) return null;
      return {
        source: (e.source && e.source.id) || e.source,
        target: (e.target && e.target.id) || e.target,
        relation: e.relation, inter_cluster: e.inter_cluster,
      };
    }).filter(function (e) { return e && e.source != null && e.target != null; });
    const container = $('#graph-canvas');
    // The GF toolbar sits in normal flow above the drawing area. Size the
    // SVG for the free space below it so node positions and pointer events
    // share the same coordinate frame (no selection offset).
    const bar = $('#gf-toolbar');
    const barH = (bar && !bar.hidden) ? bar.offsetHeight : 0;
    const W = container.clientWidth, H = Math.max(50, container.clientHeight - barH);
    const svg = d3.select(container).append('svg').attr('width', W).attr('height', H);
    // Exclusive render, second half: a repaint requested while 3D owns the
    // canvas stays hidden until the user switches back to 2D.
    if (is3DActive()) svg.classed('gf-hide', true);
    window._d3svg = svg;
    const g = svg.append('g');
    svg.call(d3.zoom().scaleExtent([0.15, 5]).on('zoom', (e) => g.attr('transform', e.transform)));
    svg.on('click', () => { hideContextMenu(); hideTooltip(); });

    const hullLayer = g.append('g').attr('class', 'hull-layer');
    const linkLayer = g.append('g').attr('class', 'link-layer');
    const nodeLayer = g.append('g').attr('class', 'node-layer');
    const labelLayer = g.append('g').attr('class', 'label-layer');

    const sim = d3.forceSimulation(nodes)
      .force('link', d3.forceLink(edges).id((d) => d.id)
        .distance((d) => d.inter_cluster ? 130 : 55)
        .strength((d) => d.inter_cluster ? 0.12 : 0.5))
      .force('charge', d3.forceManyBody().strength(-150))
      .force('center', d3.forceCenter(W / 2, H / 2))
      .force('collide', d3.forceCollide(14));

    const link = linkLayer.selectAll('line').data(edges).enter().append('line')
      .attr('class', (d) => 'link' + (d.inter_cluster ? ' inter' : ''))
      .attr('stroke', (d) => d.inter_cluster ? '#ff9e64' : '#3a4a63')
      .attr('stroke-opacity', (d) => d.inter_cluster ? 0.9 : 0.35)
      .attr('stroke-width', (d) => d.inter_cluster ? 2 : 0.7)
      .attr('stroke-dasharray', (d) => d.inter_cluster ? '5 4' : null)
      .style('cursor', (d) => d.inter_cluster ? 'pointer' : 'default')
      .on('click', (ev, d) => { if (d.inter_cluster) { ev.stopPropagation(); showBridgeTooltip(ev, d, clusters); } });

    let _dragMoved = false;
    const node = nodeLayer.selectAll('g.node').data(nodes).enter().append('g')
      .attr('class', 'node')
      .style('cursor', 'pointer')
      .call(d3.drag()
        .on('start', (e, d) => { _dragMoved = false; if (!e.active) sim.alphaTarget(0.3).restart(); d.fx = d.x; d.fy = d.y; })
        .on('drag', (e, d) => { _dragMoved = true; d.fx = e.x; d.fy = e.y; })
        .on('end', (e, d) => { if (!e.active) sim.alphaTarget(0); d.fx = null; d.fy = null; }));
    window._nodeSel = node;

    node.append('circle')
      .attr('class', 'node')
      .attr('r', (d) => d.size || 6)
      .attr('fill', (d) => safeColor(d.cluster_color || d.color) || '#5fb4ff')
      .attr('stroke', (d) => LEVEL_COLORS[levelOf(d)])
      .attr('stroke-width', (d) => LEVEL_STROKE[levelOf(d)])
      .attr('stroke-dasharray', (d) => levelOf(d) === 'counter_intelligence' ? '2 2' : null);

    node
      .on('click', (ev, d) => {
        ev.stopPropagation();
        if (_dragMoved) return;
        selectNode(d);
        const rt = resolverTypeFor(d);
        if (rt) expandNode(rt, d.label || d.id);
      })
      .on('dblclick', (ev, d) => { ev.stopPropagation(); focusNode(d); })
      .on('contextmenu', (ev, d) => { ev.preventDefault(); ev.stopPropagation(); hideTooltip(); showContextMenu(ev, d); })
      .on('mouseover', (ev, d) => showNodeTooltip(ev, d))
      .on('mouseout', hideTooltip);

    const label = labelLayer.selectAll('text').data(nodes).enter().append('text')
      .attr('class', 'node-label')
      .attr('dx', 9).attr('dy', 4)
      .text((d) => d.label);

    function drawHulls() {
      const groups = {};
      nodes.forEach((n) => {
        if (n.cluster == null || n.cluster < 0 || n.x == null) return;
        (groups[n.cluster] = groups[n.cluster] || []).push([n.x, n.y]);
      });
      const data = Object.keys(groups).map((k) => {
        if (groups[k].length < 3) return null;
        const h = d3.polygonHull(groups[k]);
        return h ? { cluster: +k, hull: h } : null;
      }).filter(Boolean);
      const sel = hullLayer.selectAll('path').data(data, (d) => d.cluster);
      sel.enter().append('path').attr('class', 'hull')
        .merge(sel)
        .attr('d', (d) => 'M' + d.hull.join('L') + 'Z')
        .attr('fill', (d) => clusterColor(d.cluster, clusters))
        .attr('stroke', (d) => clusterColor(d.cluster, clusters));
      sel.exit().remove();
    }

    sim.on('tick', () => {
      link
        .attr('x1', (d) => d.source.x).attr('y1', (d) => d.source.y)
        .attr('x2', (d) => d.target.x).attr('y2', (d) => d.target.y);
      node.attr('transform', (d) => `translate(${d.x},${d.y})`);
      label.attr('x', (d) => d.x).attr('y', (d) => d.y);
      drawHulls();
    });
  }

  // Low-level D3 redraw given a flat nodes/links list (back-compat shim).
  function _redrawGraph(nodes, edges) {
    renderGraphCore(nodes, edges, deriveClusters(nodes));
  }

  // ---- Professional UI enhancements (relevance tiers, loading) ----

  function setStatusDot(state) {
    var el = $('#status-indicator');
    if (!el) return;
    el.className = 'status-dot ' + state;
  }

  function showWorkingIndicator() {
    setStatusDot('busy');
    $('#footer-status').classList.add('status-text-busy');
  }

  function hideWorkingIndicator() {
    setStatusDot('idle');
    $('#footer-status').classList.remove('status-text-busy');
  }

  function toggleTierSection(key, header) {
    const body = document.getElementById('tier-body-' + key);
    if (!body) return;
    const expanded = body.style.display !== 'none';
    body.style.display = expanded ? 'none' : 'block';
    header.setAttribute('aria-expanded', String(!expanded));
  }

  function renderTieredResults(data) {
    const list = $('#results-list');
    if (!list) return;
    const tiers = data.tiers;
    if (!tiers || typeof tiers !== 'object') return;
    var hasTiers = Object.keys(tiers).some(function(k) { return (tiers[k] || []).length > 0; });
    if (!hasTiers) return;
    var fragment = document.createDocumentFragment();
    var tierSummary = document.createElement('div');
    tierSummary.className = 'tier-summary';
    var tierLabels = {
      critical: { label: 'Critical', color: '#f43f5e', expanded: true },
      high: { label: 'High', color: '#f59e0b', expanded: true },
      medium: { label: 'Medium', color: '#eab308', expanded: false },
      low: { label: 'Low', color: '#6b7280', expanded: false },
      noise: { label: 'Noise', color: '#374151', expanded: false },
    };
    ['critical', 'high', 'medium', 'low', 'noise'].forEach(function(key) {
      var groups = tiers[key] || [];
      if (groups.length === 0) return;
      var cfg = tierLabels[key] || { label: key, color: '#888', expanded: false };
      var section = document.createElement('section');
      section.className = 'tier-section tier-' + key;
      var header = document.createElement('div');
      header.className = 'tier-header';
      header.setAttribute('role', 'button');
      header.setAttribute('tabindex', '0');
      header.setAttribute('aria-expanded', String(cfg.expanded));
      header.setAttribute('aria-controls', 'tier-body-' + key);
      var badge = document.createElement('span');
      badge.className = 'tier-badge';
      badge.textContent = String(groups.length);
      header.appendChild(document.createTextNode(''));
      var label = document.createElement('span');
      label.className = 'tier-label';
      label.textContent = cfg.label;
      header.appendChild(label);
      header.appendChild(badge);
      header.addEventListener('click', function() { toggleTierSection(key, header); });
      header.addEventListener('keydown', function(e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggleTierSection(key, header); } });
      section.appendChild(header);
      var body = document.createElement('div');
      body.id = 'tier-body-' + key;
      body.className = 'tier-body fade-in';
      body.style.display = cfg.expanded ? 'block' : 'none';
      groups.forEach(function(group) {
        var card = document.createElement('div');
        card.className = 'tier-group';
        card.innerHTML = '<div class="tier-group-head">' +
          '<span class="tier-group-type">' + escapeHTML(group.type) + '</span>' +
          '<span class="tier-group-value">' + escapeHTML(group.value) + '</span>' +
          '<span class="tier-group-score">' + (group.relevance_score * 100).toFixed(0) + '%</span>' +
          '<span class="tier-group-sources">' + group.source_count + ' src</span>' +
          '</div>' +
          (group.key_findings && group.key_findings.length
            ? '<div class="tier-group-findings">' + group.key_findings.map(function(f) { return '<span class="finding">' + escapeHTML(f) + '</span>'; }).join('') + '</div>'
            : '') +
          (group.direct_match ? '<span class="tier-group-match">direct</span>' : '');
        body.appendChild(card);
      });
      section.appendChild(body);
      fragment.appendChild(section);
    });
    list.insertBefore(fragment, list.firstChild);
  }

  function escapeAttr(s) {
    return String(s || '').replace(/"/g, '&quot;').replace(/</g, '&lt;');
  }

  // v1.1 — small country centroid table so we can drop entities
  // that only carry a country code (not a precise lat/lon) onto
  // the map. The list is intentionally short — the resolver
  // returns the precise coords for fresh lookups.
  const COUNTRY_CENTROIDS = {
    US: [-98.5795, 39.8283], GB: [-3.4360, 55.3781], DE: [10.4515, 51.1657],
    FR: [2.2137, 46.2276], RU: [105.3188, 61.5240], CN: [104.1954, 35.8617],
    JP: [138.2529, 36.2048], BR: [-51.9253, -14.2350], IN: [78.9629, 20.5937],
    AU: [133.7751, -25.2744], CA: [-106.3468, 56.1304], UA: [31.1656, 48.3794],
    MX: [-102.5528, 23.6345], ES: [-3.7492, 40.4637], IT: [12.5674, 41.8719],
    NL: [5.2913, 52.1326], SE: [18.6435, 60.1282], PL: [19.1451, 51.9194],
    TR: [35.2433, 38.9637], IR: [53.6880, 32.4279], IL: [34.8516, 31.0461],
    SA: [45.0792, 23.8859], AR: [-63.6167, -38.4161], ZA: [22.9375, -30.5595],
    KR: [127.7669, 35.9078], KP: [127.5101, 40.3399], TW: [120.9605, 23.6978],
    HK: [114.1694, 22.3193], SG: [103.8198, 1.3521], ID: [113.9213, -0.7893],
    NG: [8.6753, 9.0820], EG: [30.8025, 26.8206], KE: [37.9062, -0.0236],
    VE: [-66.5897, 6.4238], CL: [-71.5430, -35.6751], PE: [-75.0152, -9.1900],
    CO: [-74.2973, 4.5709], CU: [-77.7812, 21.5218], BO: [-64.9912, -16.2902],
    DO: [-70.1627, 18.7357], GT: [-90.2308, 15.7835], HN: [-86.2419, 15.1999],
    SV: [-88.8965, 13.7942], NI: [-85.2072, 12.8654], CR: [-83.7534, 9.7489],
    PA: [-80.7821, 8.5380], CH: [8.2275, 46.8182],
    AT: [14.5501, 47.5162], BE: [4.4699, 50.5039], DK: [9.5018, 56.2639],
    FI: [25.7482, 61.9241], NO: [8.4689, 60.4720], IE: [-7.6921, 53.1424],
    CZ: [15.4730, 49.8175], GR: [21.8243, 39.0742], PT: [-8.2245, 39.3999],
    HU: [19.5033, 47.1625], RO: [24.9668, 45.9432], BG: [25.4858, 42.7339],
    RS: [21.0059, 44.0165], HR: [15.2, 45.1], SK: [19.6990, 48.6690],
    SI: [14.9955, 46.1512], BA: [17.6791, 43.9159], AL: [20.1683, 41.1533],
    MK: [21.7453, 41.6086], MD: [28.3699, 47.4116], LT: [23.8813, 55.1694],
    LV: [24.6032, 56.8796], EE: [25.0136, 58.5953], IS: [-19.0208, 64.9631],
    LU: [6.1296, 49.8153], MT: [14.3754, 35.9375], CY: [33.4299, 35.1264],
  };

  function buildMapCoords(data) {
    const coords = [];
    // Geolocated observations (ipapi, nominatim, etc.).
    (data.observations || []).forEach((obs) => {
      const p = obs.parsed;
      if (!p) return;
      // Many parsers yield {lat, lon}
      if (typeof p.lat === 'string' || typeof p.lat === 'number') {
        if (validCoord(p.lat, p.lon)) {
          coords.push({
            lat: parseFloat(p.lat), lon: parseFloat(p.lon),
            label: obs.source, value: p.ip || p.query || obs.source,
            type: obs.category, sources: [obs.source],
            color: colorFor(obs.category),
            // No expandKey here — the marker is the source itself,
            // not an entity. The user can click on a matching entity
            // in the Entities tab to expand.
          });
        }
      }
      // Nominatim returns list
      if (Array.isArray(p)) {
        p.forEach((h) => {
          if (validCoord(h.lat, h.lon)) {
            coords.push({
              lat: parseFloat(h.lat), lon: parseFloat(h.lon),
              label: h.display_name || obs.source,
              type: obs.category, sources: [obs.source],
              color: colorFor(obs.category),
            });
          }
        });
      }
      // ipinfo.loc "lat,lon"
      if (p.loc && typeof p.loc === 'string') {
        const [la, lo] = p.loc.split(',').map(parseFloat);
        if (validCoord(la, lo)) {
          coords.push({
            lat: la, lon: lo, label: p.ip || obs.source,
            value: p.org, type: obs.category, sources: [obs.source],
            color: colorFor(obs.category),
            // ipinfo yields an ipv4 entity — make it expandable so
            // a click pulls the org/ASN/country from the resolver.
            expandKey: (p.ip && p.ip.match(/^(\d+\.){3}\d+$/))
              ? { type: 'ip', value: p.ip } : null,
          });
        }
      }
    });

    // Geolocated entities (parsed.lat / parsed.lon) AND country codes.
    // Many parsers stash coords on the entity itself (e.g. abuseipdb
    // has a "countryCode" field). The whole point of v1.1 is to
    // make entities first-class on the map, not just observations.
    (data.entities || []).forEach((e) => {
      // Already had lat/lon in the parser output?
      const lat = e.attributes && (e.attributes.lat || e.attributes.latitude);
      const lon = e.attributes && (e.attributes.lon || e.attributes.lng || e.attributes.longitude);
      if (validCoord(parseFloat(lat), parseFloat(lon))) {
        coords.push({
          lat: parseFloat(lat),
          lon: parseFloat(lon),
          label: e.value,
          value: e.value,
          type: e.type,
          sources: (e.sources && e.sources.length) ? e.sources : [e.source],
          color: colorForKind(
            ({domain:'domain',ipv4:'ip',ipv6:'ip',email:'person',cve:'vulnerability',
              btc_address:'crypto',eth_address:'crypto',asn:'infrastructure'}[e.type]) || e.type
          ),
          expandKey: { type: e.type, value: e.value },
        });
        return;
      }
      // Country code: stamp at the country centroid so the entity
      // shows up even if no lat/lng was reported. Cheap, deterministic.
      const cc = e.attributes && (e.attributes.countryCode || e.attributes.country_code);
      if (cc && COUNTRY_CENTROIDS[cc]) {
        const [lng, clat] = COUNTRY_CENTROIDS[cc];
        coords.push({
          lat: clat, lon: lng,
          label: e.value,
          value: e.value,
          type: e.type,
          sources: (e.sources && e.sources.length) ? e.sources : [e.source],
          color: colorForKind(
            ({domain:'domain',ipv4:'ip',ipv6:'ip',email:'person',cve:'vulnerability',
              btc_address:'crypto',eth_address:'crypto',asn:'infrastructure'}[e.type]) || e.type
          ),
          expandKey: { type: e.type, value: e.value },
        });
      }
    });
    return coords;
  }

  function validCoord(lat, lon) {
    return Number.isFinite(lat) && Number.isFinite(lon) && Math.abs(lat) <= 90 && Math.abs(lon) <= 180;
  }

  function colorFor(category) {
    const map = {
      '01. DNS Intelligence': '#5B8FF9',
      '02. IP & Infrastructure': '#F6BD16',
      '03. Web Intelligence': '#5AD8A6',
      '04. Social Media': '#E8684A',
      '05. Threat Intelligence': '#FF6B6B',
      '06. Breach Intelligence': '#9270CA',
      '07. Geolocation': '#6DC8EC',
      '08. Knowledge': '#FF99C3',
      '09. Wireless': '#269A99',
      '10. Blockchain': '#F99F80',
      '11. Paste & Leaks': '#C25B5B',
      '12. Visual': '#9FB40F',
      '13. Reputation': '#FF5C5C',
    };
    return map[category] || '#5fb4ff';
  }

  function renderEntities(entities) {
    const filterEl = $('#entity-filter');
    filterEl._entities = entities;
    if (!filterEl.dataset.bound) {
      filterEl.addEventListener('input', () => renderEntities(filterEl._entities || []));
      filterEl.dataset.bound = '1';
    }
    const f = filterEl.value.trim().toLowerCase();
    const list = $('#entities-list');
    list.innerHTML = '';
    const filtered = entities.filter((e) =>
      !f || String(e.type || '').toLowerCase().includes(f)
         || String(e.value || '').toLowerCase().includes(f)
    );
    filtered.slice(0, 800).forEach((e) => {
      const div = document.createElement('div');
      div.className = 'entity';
      // v1.1: make every entity clickable. The "Resolve & expand"
      // button on the right is just a visual cue that the row
      // is interactive. Click anywhere on the row to expand.
      div.setAttribute('data-type', e.type);
      div.setAttribute('data-value', e.value);
      div.innerHTML = `
        <span class="type">${escapeHTML(e.type)}</span>
        <span class="value">${escapeHTML(e.value)}</span>
        <span class="srcs">${escapeHTML(e.source)}</span>
        <button class="entity-expand" type="button" title="Resolve and add to graph">⤴</button>
      `;
      // Click anywhere on the row → expand
      div.addEventListener('click', (ev) => {
        ev.preventDefault();
        $$('.entity').forEach((x) => x.classList.remove('highlight'));
        div.classList.add('highlight');
        expandNode(e.type, e.value);
        // If the graph already has this value, focus it.
        setTimeout(() => focusGraphNodeByValue(e.value), 120);
      });
      // Don't fire the row click when the button itself is pressed
      // (avoids double-handling and gives the button its own
      // affordance: focus / keyboard activation).
      const btn = div.querySelector('.entity-expand');
      if (btn) {
        btn.addEventListener('click', (ev) => {
          ev.stopPropagation();
          expandNode(e.type, e.value);
        });
      }
      list.appendChild(div);
    });
    if (!filtered.length) list.innerHTML = '<div class="empty-entities">no entities</div>';
  }

  function renderGraphSummary(g) {
    const s = g.summary || {};
    $('#graph-summary').innerHTML = `
      <span class="pill">${s.node_count || 0} nodes</span>
      <span class="pill">${s.edge_count || 0} edges</span>
      <span class="pill">${s.components || 0} components</span>
      <span class="pill">density ${(s.density || 0).toFixed(4)}</span>
    `;
    const list = $('#graph-top');
    list.innerHTML = '<h4 class="graph-top-title">Top entities (degree)</h4>';
    (g.top_entities || []).slice(0, 30).forEach((e) => {
      const row = document.createElement('div');
      row.className = 'row';
      // CSP-safe: dynamic per-kind colour via CSSOM (style.color =),
      // not via an inline `style="…"` attribute that style-src would block.
      const kindEl = document.createElement('span');
      kindEl.style.color = colorForKind(e.kind);
      kindEl.textContent = e.type || '';
      const valEl = document.createElement('span');
      valEl.className = 'v';
      valEl.textContent = e.value || '';
      const scoreEl = document.createElement('span');
      scoreEl.className = 'score';
      scoreEl.textContent = (e.score || 0).toFixed(1);
      row.append(kindEl, valEl, scoreEl);
      list.appendChild(row);
    });
  }

  function colorForKind(k) {
    return ({
      domain: '#5B8FF9', ip: '#F6BD16', person: '#9270CA',
      vulnerability: '#FF6B6B', crypto: '#F99F80',
      hash: '#C25B5B', infrastructure: '#FF99C3',
    }[k]) || '#9CA3AF';
  }

  function renderTimeline(data) {
    var tl = $('#timeline');
    var eventsContainer = $('#timeline-events');
    if (!tl) return;
    var obs = (data.observations || []).slice();
    if (obs.length === 0) {
      eventsContainer.innerHTML = '<div class="empty-state" style="padding:24px;text-align:center"><p>No timeline data yet — run a query to populate.</p></div>';
      return;
    }
    // Assign observed_at if missing (backward compat for old runs)
    var now = Date.now() / 1000;
    obs.forEach(function(o, i) {
      if (!o.observed_at) {
        // Stagger by index so they don't all collapse to one second
        o.observed_at = (data.generated_at || now) + i * 0.001;
      }
    });
    obs.sort(function(a, b) { return a.observed_at - b.observed_at; });
    var minTs = obs[0].observed_at;
    var maxTs = obs[obs.length - 1].observed_at;
    var range = maxTs - minTs || 1;

    // Calculate which timestamp maps to which fractional position for events
    var slider = document.getElementById('timeline-slider');
    var minLabel = document.getElementById('timeline-min-label');
    var maxLabel = document.getElementById('timeline-max-label');
    var playBtn = document.getElementById('timeline-play-btn');
    var controls = document.getElementById('timeline-controls');

    // Build event DOM nodes
    eventsContainer.innerHTML = '';
    obs.forEach(function(o) {
      var ev = document.createElement('div');
      ev.className = 'timeline-event';
      var ts = o.observed_at;
      var d = new Date(ts * 1000);
      var timeStr = d.toISOString().replace('T', ' ').replace('Z', '');
      var frac = ((ts - minTs) / range);
      ev.setAttribute('data-t', String(ts));
      ev.setAttribute('data-frac', String(frac));
      ev.innerHTML =
        '<div class="when">' + timeStr + '</div>' +
        '<div class="what"><b>' + escapeHTML(o.source) + '</b> · <span class="timeline-meta">' + escapeHTML(o.category) + '</span><br>' +
        '  <small class="timeline-meta">' + escapeHTML(truncate(JSON.stringify(o.parsed || o.meta?.error || ''), 200)) + '</small>' +
        '</div>';
      eventsContainer.appendChild(ev);
    });

    // Show controls and set up slider
    setVisible(controls, true);
    function fmtTime(ts) {
      var d2 = new Date(ts * 1000);
      return d2.toISOString().replace('T', ' ').substring(0, 19);
    }
    minLabel.textContent = fmtTime(minTs);
    maxLabel.textContent = fmtTime(maxTs);

    // Filter events by slider position
    var _timelinePlaying = false;
    var _timelineInterval = null;

    function filterTimeline(fracVal) {
      var cutoff = minTs + fracVal * range;
      var all = eventsContainer.querySelectorAll('.timeline-event');
      var visible = 0;
      all.forEach(function(el) {
        var t = parseFloat(el.getAttribute('data-t'));
        if (t <= cutoff) {
          el.classList.remove('filtered-out');
          visible++;
        } else {
          el.classList.add('filtered-out');
        }
      });
      // Update label to show "N / M visible"
    }

    slider.oninput = function() {
      var fracVal = parseInt(this.value, 10) / 100;
      filterTimeline(fracVal);
    };
    slider.value = '100';
    // Show all by default

    playBtn.onclick = function() {
      if (_timelinePlaying) {
        _timelinePlaying = false;
        clearInterval(_timelineInterval);
        playBtn.textContent = '\u25B6';
        return;
      }
      _timelinePlaying = true;
      playBtn.textContent = '\u23F8';
      slider.value = '0';
      filterTimeline(0);
      _timelineInterval = setInterval(function() {
        var cur = parseInt(slider.value, 10);
        if (cur >= 100) {
          clearInterval(_timelineInterval);
          _timelinePlaying = false;
          playBtn.textContent = '\u25B6';
          return;
        }
        slider.value = String(Math.min(100, cur + 2));
        filterTimeline(cur + 2);
      }, 200);
    };
  }

  // ---- D3 graph view ----
  async function drawGraph() {
    const r = await fetch('/api/graph?limit=300');
    const data = await r.json();
    if (!data.nodes || !data.nodes.length) return;
    window._graphData = { nodes: data.nodes, edges: data.edges, clusters: data.clusters || [] };
    renderGraphCore(data.nodes, data.edges, data.clusters || []);
  }

  // Inspector close + global dismiss of the floating overlays.
  (function wireGraphOverlays() {
    const close = $('#inspector-close');
    if (close) close.addEventListener('click', () => {
      setVisible($('#graph-inspector'), false);
      window._selectedNodeId = null;
    });
    document.addEventListener('click', (ev) => {
      const menu = $('#graph-context-menu');
      if (menu && !menu.hidden && !menu.contains(ev.target)) hideContextMenu();
    });
    document.addEventListener('keydown', (ev) => {
      if (ev.key === 'Escape') { hideContextMenu(); hideTooltip(); }
    });
  })();

  // ---- v1.1: Cases tab ----
  const caseSearch = $('#case-search');
  if (caseSearch) {
    caseSearch.addEventListener('input', debounce(loadCases, 250));
    loadProfiles();
    loadCases();
  }
  async function loadProfiles() {
    try {
      const data = await (await fetch('/api/profiles')).json();
      (data.profiles || []).forEach(function(profile) {
        const option = document.createElement('option');
        option.value = profile.name;
        option.textContent = profile.name.replace(/_/g, ' ');
        option.title = profile.description;
        $('#run-profile').append(option);
      });
    } catch (_) { /* without profiles the search still works */ }
  }

  function loadCases() {
    const q = (caseSearch && caseSearch.value) || '';
    const list = $('#cases-list');
    if (!list) return;
    fetch('/api/cases?q=' + encodeURIComponent(q) + '&limit=50')
      .then((r) => r.json())
      .then((data) => {
        const cases = data.cases || [];
        if (!cases.length) {
          list.innerHTML = '<div class="empty">No cases yet — run a query to create one.</div>';
          return;
        }
        list.innerHTML = cases.map(renderCaseItem).join('');
        list.querySelectorAll('.case-item').forEach((el) => {
          el.addEventListener('click', () => {
            const id = el.getAttribute('data-id');
            fetch('/api/cases/' + id + '?full=1')
              .then((r) => r.json())
              .then((c) => openCaseDetail(c));
          });
        });
      });
  }
  // Rich case modal: loads the saved DB record (query, entities,
  // observations) and offers Analyse (re-run on the case data) and
  // "Load in workspace" (restore entities into the tabs).
  function openCaseDetail(c) {
    const entities = (c.entities || []).slice(0, 40);
    const obs = (c.observations || []).slice(0, 30);
    const entList = entities.length
      ? '<ul class="case-ent-list">' + entities.map((e) =>
          '<li><span class="pill">' + escapeHTML(e.type || '') + '</span> ' +
          '<code>' + escapeHTML(e.value || '') + '</code>' +
          (e.attributes && e.attributes.organization ? ' · ' + escapeHTML(e.attributes.organization) : '') +
          '</li>').join('') + '</ul>'
      : '<p class="muted">no entities stored</p>';
    const obsList = obs.length
      ? '<ul class="case-obs-list">' + obs.map((o) =>
          '<li><span class="pill">' + escapeHTML(o.source || '') + '</span> ' +
          escapeHTML((o.meta && o.meta.status) || 'ok') +
          (o.meta && o.meta.error ? ' <span class="pill err">' + escapeHTML(o.meta.error) + '</span>' : '') +
          '</li>').join('') + '</ul>'
      : '<p class="muted">no observations stored</p>';
    const ts = new Date((c.created_at || 0) * 1000).toISOString().slice(0, 16).replace('T', ' ');
    const modal = openModal({
      title: 'Case · ' + (c.query || c.id),
      onClose: () => {},
      actions: [
        { label: 'Analyse', onClick: () => {
            _lastRun = { query: c.query || '', observations: [] };
            _streamObsAll = (c.observations || []).slice();
            switchSidebarTab(2); // analysis tab
            loadAnalysisModels();
            renderAnalysis({});
            reanalyze();
            return false; // keep modal? close after triggering
          } },
        { label: 'Load in workspace', onClick: () => {
            restoreCaseToWorkspace(c);
            return false;
          } },
      ],
    });
    const box = modal.querySelector('.estorides-modal-content');
    if (box) {
      box.innerHTML =
        '<div class="case-detail-meta">' +
          '<span class="pill">' + escapeHTML(c.query_type || 'unknown') + '</span>' +
          '<span class="pill">' + escapeHTML(c.status || '') + '</span>' +
          '<span class="pill">' + (c.entity_count || 0) + ' ents</span>' +
          '<span class="pill">' + (c.obs_count || 0) + ' obs</span>' +
          '<span>' + escapeHTML(ts) + '</span>' +
        '</div>' +
        (c.notes ? '<p class="case-detail-notes">' + escapeHTML(c.notes) + '</p>' : '') +
        '<h4>Entities (' + (c.entity_count || 0) + ')</h4>' + entList +
        '<h4>Observations (' + (c.obs_count || 0) + ')</h4>' + obsList +
        '<p class="muted">Tip: "Analyse" runs a fresh intelligence assessment over this case\u2019s saved data; "Load in workspace" restores the entities into the Results/Graph/Map tabs.</p>';
    }
  }
  // Restore a case's saved entities into the workspace tabs (entities
  // list, graph summary, map, timeline) without re-running collection.
  function restoreCaseToWorkspace(c) {
    const entities = c.entities || [];
    showEmptyState(false);
    renderEntities(entities);
    // Rebuild the graph from the saved entities.
    const nodes = entities.map((e, i) => ({
      id: e.value || String(i), label: e.value || '', type: e.type || '',
      size: 6, cluster: 0, cluster_color: '#5fb4ff',
      attributes: e.attributes || {},
    }));
    renderGraphSummary({ nodes: nodes, edges: [], summary: { node_count: nodes.length, edge_count: 0 } });
    // Rebuild the map from any entity carrying coordinates (same key
    // resolution as buildMapCoords) or a country code.
    const coords = buildCaseMapCoords(entities);
    if (coords.length) plotPoints(coords);
    renderTimeline({ observations: c.observations || [], entities: entities });
    showToast('ok', 'Case loaded', (c.query || c.id) + ' restored to workspace', 3500);
  }
  // Build map coords from a case's saved entities, reusing the same
  // latitude/longitude resolution and country-centroid fallback as the
  // normal run renderer so a case without explicit lat/lon still drops pins.
  function buildCaseMapCoords(entities) {
    const coords = [];
    (entities || []).forEach((e) => {
      const a = e.attributes || {};
      const lat = parseFloat(a.lat || a.latitude);
      const lon = parseFloat(a.lon || a.lng || a.longitude);
      if (validCoord(lat, lon)) {
        coords.push({ lat: lat, lon: lon, label: e.value, value: e.value, type: e.type || '', sources: [e.source || 'case'], color: colorForKind(e.type) });
        return;
      }
      // Fall back to country centroids (same table buildMapCoords uses).
      const cc = String(a.country_code || a.countryCode || a.country || '').toUpperCase();
      if (cc && COUNTRY_CENTROIDS[cc]) {
        coords.push({ lat: COUNTRY_CENTROIDS[cc][0], lon: COUNTRY_CENTROIDS[cc][1], label: e.value, value: e.value, type: e.type || '', sources: [e.source || 'case'], color: colorForKind(e.type) });
      }
    });
    return coords;
  }
  function renderCaseItem(c) {
    const ts = new Date((c.created_at || 0) * 1000).toISOString().slice(0, 16).replace('T', ' ');
    // Saved cases get a visible bookmark pill so the operator can
    // scan the list for "things I came back to" at a glance.
    const saved = (c.notes || '').indexOf('[saved]') === 0;
    return (
      '<div class="case-item" data-id="' + escapeHTML(c.id) + '">' +
        '<div class="case-query">' + escapeHTML(truncate(c.query, 60)) + '</div>' +
        '<div class="case-meta">' +
          '<span class="pill">' + escapeHTML(c.query_type || 'unknown') + '</span>' +
          '<span class="pill">' + escapeHTML(c.status || '') + '</span>' +
          '<span class="pill">' + (c.entity_count || 0) + ' ents</span>' +
          '<span class="pill">' + (c.obs_count || 0) + ' obs</span>' +
          (saved ? '<span class="pill saved">saved</span>' : '') +
          '<span>' + escapeHTML(ts) + '</span>' +
        '</div>' +
        '<div class="case-actions">' +
          '<button class="ghost" data-action="save" data-id="' + escapeHTML(c.id) + '" type="button">' +
            (saved ? 'edit note' : 'save') +
          '</button>' +
          '<button class="ghost" data-action="diff" data-id="' + escapeHTML(c.id) + '" type="button">diff with...</button>' +
          '<button class="ghost" data-action="report" data-id="' + escapeHTML(c.id) + '" type="button">report</button>' +
        '</div>' +
      '</div>'
    );
  }
  function debounce(fn, ms) {
    let t;
    return function () {
      clearTimeout(t);
      t = setTimeout(() => fn.apply(null, arguments), ms);
    };
  }

  // ---- v1.1: Intel tab ----
  const intelBtn = $('#intel-resolve-btn');
  if (intelBtn) {
    intelBtn.addEventListener('click', () => {
      const t = $('#intel-type').value;
      const id = $('#intel-id').value.trim();
      const out = $('#intel-out');
      if (!id) { out.textContent = 'enter a value to resolve'; return; }
      out.textContent = 'resolving...';
      fetch('/api/intel/resolve?type=' + encodeURIComponent(t) + '&id=' + encodeURIComponent(id))
        .then((r) => r.json())
        .then((data) => {
          out.textContent = JSON.stringify(data, null, 2);
        })
        .catch((e) => { out.textContent = 'error: ' + e; });
    });
  }
  // Osiris probes
  document.querySelectorAll('.osiris-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const name = btn.getAttribute('data-osiris');
      let args = {};
      try { args = JSON.parse(btn.getAttribute('data-args') || '{}'); } catch (e) {}
      // Allow the user to override the placeholder value via prompt
      // for one-shot probes (e.g. "try your own number").
      const firstKey = Object.keys(args)[0];
      const current = firstKey ? args[firstKey] : '';
      promptModal({ title: 'Value for ' + name, label: firstKey, value: current }).then((v) => {
        if (v === null) return;
        if (firstKey) args[firstKey] = v;
        const out = $('#osiris-out');
        out.textContent = 'querying ' + name + '...';
        const params = new URLSearchParams(args);
        fetch('/api/osiris/' + name + '?' + params.toString())
          .then((r) => r.json())
          .then((data) => { out.textContent = JSON.stringify(data, null, 2); })
          .catch((e) => { out.textContent = 'error: ' + e; });
      });
    });
  });

  // ---- utils ----
  function escapeHTML(s) {
    return String(s || '')
      .replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function truncate(s, n) {
    s = String(s || '');
    return s.length > n ? s.slice(0, n) + '…' : s;
  }

  // ---- v1.3: case actions (save / diff / report) ----
  // Wire the per-case buttons rendered by renderCaseItem(). One
  // delegated listener so we don't rebind on every reload.
  const casesList = $('#cases-list');
  if (casesList) {
    casesList.addEventListener('click', (ev) => {
      const btn = ev.target.closest('button[data-action]');
      if (!btn) return;
      const id = btn.getAttribute('data-id');
      const action = btn.getAttribute('data-action');
      if (action === 'save')  return caseActionSave(id, btn);
      if (action === 'diff')  return caseActionDiff(id);
      if (action === 'report') return caseActionReport(id);
    });
  }

  // Bookmark a case. The endpoint prefixes the notes column with
  // "[saved]" so the bookmarked case surfaces in the list at a glance.
  function caseActionSave(id, btn) {
    promptModal({ title: 'Note for this case', label: 'Optional note', value: '' }).then((note) => {
      if (note === null) return;
      btn.disabled = true;
      fetch('/api/cases/' + encodeURIComponent(id) + '/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ note: note }),
      })
        .then((r) => r.json().then((j) => ({ ok: r.ok, j })))
        .then(({ ok, j }) => {
          if (!ok) throw new Error(j.error || 'save failed');
          btn.textContent = 'saved';
          loadCases();
        })
        .catch((e) => { showToast('error', 'Save failed', e.message, 4000); btn.disabled = false; });
    });
  }

  // Compare this case to another. The user picks the baseline; the
  // response is rendered inline in a diff panel under the case.
  function caseActionDiff(id) {
    promptModal({
      title: 'Compare with a baseline case',
      label: 'Baseline case id (older case)',
      value: '',
    }).then((baseline) => {
      if (!baseline) return;
      fetch('/api/cases/diff?a=' + encodeURIComponent(baseline) +
            '&b=' + encodeURIComponent(id))
        .then((r) => r.json().then((j) => ({ ok: r.ok, j })))
        .then(({ ok, j }) => {
          if (!ok) throw new Error(j.error || 'diff failed');
          renderCaseDiffPanel(id, j);
        })
        .catch((e) => showToast('error', 'Diff failed', e.message, 4000));
    });
  }

  // Render the diff result below the case. The panel survives until
  // the user reloads the cases list (or opens another diff).
  function renderCaseDiffPanel(caseId, diff) {
    let panel = document.getElementById('case-diff-panel');
    if (!panel) {
      panel = document.createElement('div');
      panel.id = 'case-diff-panel';
      panel.className = 'case-diff-panel';
      casesList.parentElement.appendChild(panel);
    }
    const rows = (diff.added || []).slice(0, 25).map((e) =>
      `<li><span class="pill">${escapeHTML(e.type)}</span> <code>${escapeHTML(e.value)}</code></li>`
    ).join('');
    const removed = (diff.removed || []).slice(0, 10).map((e) =>
      `<li><span class="pill">${escapeHTML(e.type)}</span> <code>${escapeHTML(e.value)}</code></li>`
    ).join('') || '<li class="muted">none</li>';
    panel.innerHTML = `
      <div class="case-diff-head">
        <strong>Diff</strong> ${escapeHTML(diff.case_a)} → ${escapeHTML(diff.case_b)}
        <button class="ghost" id="case-diff-close" type="button">close</button>
      </div>
      <div class="case-diff-meta">
        +${diff.added_count} new · -${diff.removed_count} dropped · ${diff.common_count} common
      </div>
      <div class="case-diff-cols">
        <div>
          <h4>Added (${diff.added_count})</h4>
          <ul>${rows || '<li class="muted">none</li>'}</ul>
        </div>
        <div>
          <h4>Removed (${diff.removed_count})</h4>
          <ul>${removed}</ul>
        </div>
      </div>
    `;
    document.getElementById('case-diff-close').addEventListener('click', () => {
      panel.remove();
    });
  }

  // Render the Markdown report. We just dump the text into a modal
  // overlay — keeping it in-browser is enough; the CLI command produces
  // a file copy for sharing.
  function caseActionReport(id) {
    fetch('/api/cases/' + encodeURIComponent(id) + '?full=1')
      .then((r) => r.json())
      .then((c) => {
        const lines = [];
        lines.push('# ' + (c.query || 'unknown') + ' — case report');
        lines.push('');
        lines.push('Case id: `' + c.id + '` · status: `' + (c.status || '?') +
                   '` · entities: ' + (c.entity_count || 0) +
                   ' · observations: ' + (c.obs_count || 0));
        if (c.notes) lines.push('Notes: ' + c.notes);
        lines.push('');
        const byType = {};
        (c.entities || []).forEach((e) => {
          byType[e.type] = (byType[e.type] || 0) + 1;
        });
        lines.push('## Top entity types');
        Object.entries(byType).sort((a, b) => b[1] - a[1]).slice(0, 8).forEach(([t, n]) => {
          lines.push('- ' + t + ': ' + n);
        });
        lines.push('');
        // Use the CLI command as the canonical export — copy/paste ready.
        lines.push('## Export to file');
        lines.push('');
        lines.push('```');
        lines.push('estorides report ' + c.id + ' --out ' + c.id + '.md');
        if (c.notes && c.notes.indexOf('[saved]') === 0) {
          lines.push('# or compare against an older case:');
          lines.push('estorides report ' + c.id + ' --diff <older_case_id> --out ' + c.id + '.md');
        }
        lines.push('```');
        showReportModal(lines.join('\n'));
      })
      .catch((e) => showToast('error', 'Report failed', e.message, 4000));
  }

  function showReportModal(text) {
    let modal = document.getElementById('estorides-modal');
    if (modal) modal.remove();
    modal = document.createElement('div');
    modal.id = 'estorides-modal';
    modal.className = 'estorides-modal';
    modal.innerHTML = `
      <div class="estorides-modal-body">
        <div class="estorides-modal-head">
          <strong>Case report (Markdown)</strong>
          <button class="ghost" id="estorides-modal-close" type="button">close</button>
        </div>
        <pre class="estorides-modal-pre">${escapeHTML(text)}</pre>
      </div>
    `;
    document.body.appendChild(modal);
    document.getElementById('estorides-modal-close').addEventListener('click', () => modal.remove());
    modal.addEventListener('click', (ev) => {
      if (ev.target === modal) modal.remove();
    });
  }

  // ---- generic modal helpers (replace alert/prompt/confirm) ----
  // User input collected here is treated as hostile: coerced to a string
  // and stripped of control chars before it goes into any request/HTML.
  function _sanitizeInput(v) {
    return String(v == null ? '' : v).replace(/[\u0000-\u001F\u007F]/g, '');
  }
  function openModal(opts) {
    let modal = document.getElementById('estorides-modal');
    if (modal) modal.remove();
    modal = document.createElement('div');
    modal.id = 'estorides-modal';
    modal.className = 'estorides-modal';
    const actions = (opts.actions || []).map((a, i) =>
      `<button class="ghost" data-modal-act="${i}" type="button">${escapeHTML(a.label)}</button>`
    ).join('');
    modal.innerHTML = `
      <div class="estorides-modal-body">
        <div class="estorides-modal-head">
          <strong>${escapeHTML(opts.title || '')}</strong>
          <button class="ghost" data-modal-close type="button">close</button>
        </div>
        <div class="estorides-modal-content">${opts.bodyHTML || ''}</div>
        ${actions ? '<div class="estorides-modal-actions">' + actions + '</div>' : ''}
      </div>
    `;
    document.body.appendChild(modal);
    const close = () => { modal.remove(); if (opts.onClose) opts.onClose(); };
    modal.querySelector('[data-modal-close]').addEventListener('click', close);
    modal.addEventListener('click', (ev) => { if (ev.target === modal) close(); });
    if (opts.actions) {
      modal.querySelectorAll('[data-modal-act]').forEach((b) => {
        b.addEventListener('click', () => {
          const i = Number(b.getAttribute('data-modal-act'));
          const act = opts.actions[i];
          if (act && act.onClick) { const keep = act.onClick(); if (keep !== false) close(); }
        });
      });
    }
    return modal;
  }
  // Promise-style text prompt. Resolves with a sanitized string or null.
  function promptModal(opts) {
    return new Promise((resolve) => {
      const modal = openModal({
        title: opts.title || 'Input',
        bodyHTML:
          '<label class="modal-field">' + escapeHTML(opts.label || '') + '</label>' +
          '<input id="modal-prompt-input" type="text" class="modal-input" ' +
            'value="' + escapeHTML(_sanitizeInput(opts.value || '')) + '" />',
        onClose: () => resolve(null),
        actions: [
          { label: 'Cancel', onClick: () => { resolve(null); } },
          { label: 'OK', onClick: () => {
              const v = $('#modal-prompt-input');
              resolve(_sanitizeInput(v ? v.value : ''));
            } },
        ],
      });
      const inp = modal.querySelector('#modal-prompt-input');
      if (inp) {
        inp.addEventListener('keydown', (ev) => { if (ev.key === 'Enter') { resolve(_sanitizeInput(inp.value)); modal.remove(); } });
        setTimeout(() => inp.focus(), 0);
      }
    });
  }
  function confirmModal(opts) {
    return new Promise((resolve) => {
      openModal({
        title: opts.title || 'Confirm',
        bodyHTML: '<p class="modal-message">' + escapeHTML(opts.message || '') + '</p>',
        onClose: () => resolve(false),
        actions: [
          { label: 'Cancel', onClick: () => { resolve(false); } },
          { label: opts.okLabel || 'OK', onClick: () => { resolve(true); } },
        ],
      });
    });
  }


  // ---- startup ----
  showEmptyState(true);
  // Load the "analyse with <model>" pills immediately so the user can always
  // re-run an assessment with any available model, without waiting for a run.
  loadAnalysisModels();
  // The result filters/search are authored with the `hidden` attribute for
  // CSP safety, but we surface them at runtime so the search box is always
  // visible once the tab has content.
  var _filters = document.getElementById('result-filters');
  if (_filters) _filters.hidden = false;
  bindResultFilters();

  // Example chips in the empty state fill the query box.
  document.querySelectorAll('.example-chip').forEach((chip) => {
    chip.addEventListener('click', () => {
      $('#query').value = chip.textContent;
      updateQueryChip(detectQueryTypeLocal(chip.textContent));
      $('#query').focus();
    });
  });

  // Onboarding: show once per browser.
  document.addEventListener('DOMContentLoaded', function() {
    var splash = document.getElementById('splash-screen');
    if (splash) {
      setTimeout(function() { splash.classList.add('hidden'); }, 1500);
    }
  });

  (function initOnboarding() {
    const seen = localStorage.getItem('estorides.onboarding');
    const overlay = document.getElementById('onboarding');
    if (!seen && overlay) {
      setVisible(overlay, true, 'flex');
      document.getElementById('onboarding-start').addEventListener('click', () => {
        localStorage.setItem('estorides.onboarding', '1');
        setVisible(overlay, false);
      });
      document.getElementById('onboarding-skip').addEventListener('click', () => {
        localStorage.setItem('estorides.onboarding', '1');
        setVisible(overlay, false);
      });
    }
  })();

  // Keyboard shortcuts.
  document.addEventListener('keydown', (ev) => {
    const tag = (ev.target && ev.target.tagName) || '';
    const typing = tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT';
    if (ev.key === '/' && !typing) { ev.preventDefault(); $('#query').focus(); }
    if (ev.key === '?' && !typing) { ev.preventDefault(); setVisible(document.getElementById('kbd-help'), true, 'flex'); }
    if (ev.key === 'Escape') {
      const kbd = document.getElementById('kbd-help');
      const onboard = document.getElementById('onboarding');
      if (kbd && !kbd.hidden) { setVisible(kbd, false); return; }
      if (onboard && !onboard.hidden) { setVisible(onboard, false); return; }
      if (!typing) clearAll();
    }
    if (ev.ctrlKey && ev.key === 'Enter') { ev.preventDefault(); runQuery(); }
    if (!typing) {
      if (ev.key >= '1' && ev.key <= '6') {
        ev.preventDefault();
        switchSidebarTab(parseInt(ev.key, 10) - 1);
      }
      if (ev.key === 'g' || ev.key === 'G') { ev.preventDefault(); switchCanvasTab('graph'); }
      if (ev.key === 'm' || ev.key === 'M') { ev.preventDefault(); switchCanvasTab('map'); }
      if (ev.key === 't' || ev.key === 'T') { ev.preventDefault(); switchCanvasTab('timeline'); }
    }
  });
  document.getElementById('kbd-help-close').addEventListener('click', () => {
    setVisible(document.getElementById('kbd-help'), false);
  });
  document.getElementById('kbd-help').addEventListener('click', (ev) => {
    if (ev.target.id === 'kbd-help') setVisible(document.getElementById('kbd-help'), false);
  });

  // Responsive sidebar toggle + resizable divider.
  function loadSidebarWidth() {
    try {
      var saved = localStorage.getItem('estorides.sidebarWidth');
      if (saved) {
        var w = parseInt(saved, 10);
        if (w >= 280 && w <= 900) {
          sidebarEl.style.width = w + 'px';
        }
      }
    } catch (_) {}
  }
  function saveSidebarWidth(w) {
    try { localStorage.setItem('estorides.sidebarWidth', String(w)); } catch (_) {}
  }
  function loadSidebarCollapsed() {
    try {
      if (localStorage.getItem('estorides.sidebarCollapsed') === '1') {
        sidebarEl.classList.add('sidebar-collapsed');
        sidebarEl.style.display = 'none';
      }
    } catch (_) {}
  }
  function saveSidebarCollapsed(v) {
    try { localStorage.setItem('estorides.sidebarCollapsed', v ? '1' : '0'); } catch (_) {}
  }

  const sidebarToggle = document.getElementById('sidebar-toggle');
  const sidebarEl = document.getElementById('sidebar');
  if (sidebarToggle && sidebarEl) {
    loadSidebarWidth();
    loadSidebarCollapsed();
    sidebarToggle.addEventListener('click', function() {
      sidebarEl.classList.toggle('sidebar-collapsed');
      if (sidebarEl.classList.contains('sidebar-collapsed')) {
        sidebarEl.style.display = 'none';
        saveSidebarCollapsed(true);
      } else {
        sidebarEl.style.display = '';
        loadSidebarWidth();
        saveSidebarCollapsed(false);
      }
    });
  }

  // Resizable divider
  var resizeHandle = document.getElementById('sidebar-resize-handle');
  if (resizeHandle && sidebarEl) {
    var _resizing = false;
    var _startX = 0;
    var _startW = 0;

    resizeHandle.addEventListener('mousedown', function(ev) {
      _resizing = true;
      _startX = ev.clientX;
      _startW = sidebarEl.offsetWidth;
      document.body.classList.add('resizing');
      ev.preventDefault();
    });

    document.addEventListener('mousemove', function(ev) {
      if (!_resizing) return;
      var dx = ev.clientX - _startX;
      var newW = Math.max(280, Math.min(900, _startW + dx));
      sidebarEl.style.width = newW + 'px';
    });

    document.addEventListener('mouseup', function() {
      if (!_resizing) return;
      _resizing = false;
      document.body.classList.remove('resizing');
      saveSidebarWidth(sidebarEl.offsetWidth);
    });
  }

  fetch('/api/status').then((r) => r.json()).then((s) => {
    window._totalSources = s.total || 0;
    $('#src-count').textContent = `${s.total} sources · ${s.categories.length} cats`;
  });

  // ---- Fusion tab ----
  function switchSidebarTab(idx) {
    var tabs = document.querySelectorAll('.sidebar .tab');
    var panels = document.querySelectorAll('.sidebar .tab-panel');
    tabs.forEach(function(t, i) { t.classList.toggle('active', i === idx); });
    panels.forEach(function(p, i) { p.classList.toggle('active', i === idx); });
    // Reload fusion data when switching to fusion tab
    if (idx === 4) loadFusionTab();
    // Load the available models into the analysis toolbar whenever the
    // Analysis tab is opened, so the "analyse with <model>" pills are always
    // visible — not only after a completed run.
    if (idx === 2 && typeof loadAnalysisModels === 'function') loadAnalysisModels();
  }

  function loadFusionTab() {
    loadFusionStats();
    loadFusionTopChanged();
    loadFusionSearch();
  }

  function loadFusionStats() {
    var container = $('#fusion-stats');
    if (!container) return;
    fetch('/api/fusion/stats').then(function(r) { return r.json(); }).then(function(s) {
      if (s.error) { container.innerHTML = '<div class="empty-state"><p>' + escapeHTML(s.error) + '</p></div>'; return; }
      container.innerHTML =
        '<div class="fusion-stat-card meta-row">' +
          '<span class="pill">' + (s.entities || 0) + ' entities</span>' +
          '<span class="pill">' + (s.observations || 0) + ' observations</span>' +
          '<span class="pill">' + (s.sources || 0) + ' sources</span>' +
          '<span class="pill">' + (s.properties || 0) + ' properties</span>' +
          '<span class="pill">' + (s.relationships || 0) + ' relationships</span>' +
          (s.multi_source_entities != null ? '<span class="pill">' + s.multi_source_entities + ' multi-source</span>' : '') +
        '</div>';
    }).catch(function(e) {
      container.innerHTML = '<div class="empty-state"><p>Stats unavailable: ' + escapeHTML(e.message) + '</p></div>';
    });
  }

  function loadFusionTopChanged() {
    var el = $('#fusion-top-changed');
    if (!el) return;
    fetch('/api/fusion/analytics/top-changed?days=7&limit=20').then(function(r) { return r.json(); }).then(function(j) {
      var entities = j.entities || [];
      if (!entities.length) { el.innerHTML = '<div class="empty-state"><p>No recent changes.</p></div>'; return; }
      el.innerHTML = entities.map(function(e) {
        return '<div class="case-item" data-eid="' + escapeAttr(e.entity_id) + '">' +
          '<span class="pill">' + escapeHTML(e.type) + '</span> ' +
          '<code>' + escapeHTML(e.value) + '</code> ' +
          '<span class="srcs">+' + e.new_observations + ' obs · +' + e.new_properties + ' props · +' + e.new_relationships + ' rels</span>' +
          '<button class="ghost view-btn" data-eid="' + escapeAttr(e.entity_id) + '">View</button>' +
          '<button class="ghost analyse-btn" data-val="' + escapeAttr(e.value) + '" data-type="' + escapeAttr(e.type || '') + '">Analyse</button>' +
          '</div>';
      }).join('');
      el.querySelectorAll('.view-btn').forEach(function(btn) {
        btn.addEventListener('click', function() {
          var eid = btn.getAttribute('data-eid');
          if (eid) loadFusionEntityDetail(eid);
        });
      });
      el.querySelectorAll('.analyse-btn').forEach(function(btn) {
        btn.addEventListener('click', function() {
          analyseEntity(btn.getAttribute('data-val'), btn.getAttribute('data-type'), {});
        });
      });
    }).catch(function() { el.innerHTML = ''; });
  }

  function loadFusionSearch() {
    var termEl = $('#fusion-search-term');
    var typeEl = $('#fusion-search-type');
    var minSrcEl = $('#fusion-min-sources');
    var resultsEl = $('#fusion-results');
    if (!termEl || !typeEl || !minSrcEl || !resultsEl) return;

    function doSearch() {
      var term = termEl.value.trim();
      var etype = typeEl.value;
      var min_s = parseInt(minSrcEl.value, 10) || 0;
      var params = new URLSearchParams({ min_sources: String(min_s), limit: '50' });
      if (term) params.set('q', term);
      if (etype) params.set('type', etype);
      fetch('/api/fusion/entities?' + params.toString()).then(function(r) { return r.json(); }).then(function(j) {
        var entities = j.entities || [];
        if (!entities.length) { resultsEl.innerHTML = '<div class="empty-state"><p>No results.</p></div>'; return; }
        resultsEl.innerHTML = '<div class="meta-row"><span class="pill">' + entities.length + ' results</span></div>' +
          entities.map(function(e) {
            return '<div class="entity" data-eid="' + escapeAttr(e.id) + '">' +
              '<span class="type">' + escapeHTML(e.type) + '</span> ' +
              '<span class="value">' + escapeHTML(e.value) + '</span> ' +
              '<span class="srcs">' + e.source_count + ' sources · ' + e.observation_count + ' obs</span>' +
              '<button class="ghost view-btn" data-eid="' + escapeAttr(e.id) + '">View</button>' +
              '<button class="ghost analyse-btn" data-val="' + escapeAttr(e.value) + '" data-type="' + escapeAttr(e.type || '') + '">Analyse</button>' +
              '</div>';
          }).join('');
        resultsEl.querySelectorAll('.view-btn').forEach(function(btn) {
          btn.addEventListener('click', function() {
            var eid = btn.getAttribute('data-eid');
            if (eid) loadFusionEntityDetail(eid);
          });
        });
        resultsEl.querySelectorAll('.analyse-btn').forEach(function(btn) {
          btn.addEventListener('click', function() {
            analyseEntity(btn.getAttribute('data-val'), btn.getAttribute('data-type'), {});
          });
        });
      }).catch(function() { resultsEl.innerHTML = '<div class="empty-state"><p>Search failed.</p></div>'; });
    }

    $('#fusion-search-btn').onclick = doSearch;
    termEl.addEventListener('keydown', function(ev) { if (ev.key === 'Enter') doSearch(); });
  }

  function loadFusionEntityDetail(eid) {
    var el = $('#fusion-entity-detail');
    if (!el || !eid) return;
    el.innerHTML = '<div class="meta-row"><span class="pill">Loading ' + escapeHTML(eid) + '...</span></div>';
    fetch('/api/fusion/analytics/entity-summary/' + encodeURIComponent(eid))
      .then(function(r) { return r.json(); })
      .then(function(s) {
        if (s.error) { el.innerHTML = '<div class="empty-state"><p>' + escapeHTML(s.error) + '</p></div>'; return; }
        // Whitelist the intel level before it reaches a class attribute,
        // and escape every list item: these values originate from remote
        // fused data and must never be reinterpreted as HTML.
        var lvl = String(s.intel_level || 'unknown').replace(/[^a-z_]/gi, '');
        var props = s.properties_summary || {};
        var rels = s.relationships_summary || {};
        var srcs = Array.isArray(s.sources) ? s.sources.map(function(x) { return escapeHTML(x); }).join(', ') : '';
        var keys = Array.isArray(props.keys) ? props.keys.map(function(x) { return escapeHTML(x); }).join(', ') : '';
        var relTypes = Array.isArray(rels.types) ? rels.types.map(function(x) { return escapeHTML(x); }).join(', ') : '';
        el.innerHTML =
          '<div class="case-diff-panel" id="fusion-entity-panel">' +
          '<div class="diff-a">' +
          '<h4>' + escapeHTML(s.type) + ': <code>' + escapeHTML(s.value) + '</code></h4>' +
          '<p>Confidence: ' + (Number(s.confidence || 0) * 100).toFixed(0) + '% · ' +
          'Sources: ' + Number(s.source_count || 0) + ' · Observations: ' + Number(s.observation_count || 0) + '</p>' +
          '<p>Intel level: <span class="lvl-dot lvl-' + lvl + '"></span> ' + escapeHTML(lvl) + '</p>' +
          '<p>Properties: ' + Number(props.total || 0) + ' total, ' + Number(props.corroborated || 0) + ' corroborated</p>' +
          '<p>Relationships: ' + Number(rels.total || 0) + ' total, ' +
          Number(rels.distinct_targets || 0) + ' distinct targets</p>' +
          '<p>First seen: ' + new Date((s.first_seen || 0) * 1000).toISOString().replace('T', ' ').substring(0, 19) +
          ' · Last seen: ' + new Date((s.last_seen || 0) * 1000).toISOString().replace('T', ' ').substring(0, 19) + '</p>' +
          '<p><strong>Sources:</strong> ' + srcs + '</p>' +
          '<p><strong>Property keys:</strong> ' + keys + '</p>' +
          '<p><strong>Relationship types:</strong> ' + relTypes + '</p>' +
'<button class="ghost close-btn">Close</button>' +
           '</div></div>';
      }).catch(function(e) {
        el.innerHTML = '<div class="empty-state"><p>Error: ' + escapeHTML(e.message) + '</p></div>';
      });
  }

  document.addEventListener('click', function(ev) {
    var t = ev.target;
    if (t && t.classList && t.classList.contains('close-btn')) {
      var pid = t.closest('[id]');
      if (pid) pid.innerHTML = '';
    }
  });

  $('#fusion-refresh-btn').addEventListener('click', loadFusionTab);
  var _thinkBtn = document.getElementById('analysis-thinking-toggle');
  if (_thinkBtn) _thinkBtn.addEventListener('click', function () {
    toggleThinking();
    _thinkBtn.textContent = _thinkBtn.textContent === 'Show thinking' ? 'Hide thinking' : 'Show thinking';
  });
  // Override switchSidebarTab to trigger fusion load on tab 5
  document.querySelectorAll('.sidebar .tabs .tab').forEach(function(tab, i) {
    tab.addEventListener('click', function() { switchSidebarTab(i); });
  });
})();


// =====================================================================
// v1.2 — background discoverer (SSE-driven UI)
// =====================================================================
// Lives outside the IIFE so the EventSource instance and its state
// survive tab navigation; the inner module only owns the per-render
// helpers.

// Auth token for SSE (EventSource can't set custom headers).
var _sseAuthToken = (function () {
  var m = document.querySelector('meta[name="estorides-auth-token"]');
  return m ? (m.getAttribute('content') || '').trim() : '';
})();

function _sseUrl(base) {
  // Append the auth token as query param for EventSource connections.
  // EventSource cannot set Authorization headers, so we fall back to
  // ?token= which the server accepts for GET requests only.
  if (_sseAuthToken) {
    var sep = base.indexOf('?') === -1 ? '?' : '&';
    return base + sep + 'token=' + encodeURIComponent(_sseAuthToken);
  }
  return base;
}

let _discoverEventSource = null;
let _discoverJobId = null;
let _discoverStep = 0;
let _discoverMax = 0;
let _discoverFound = 0;
// Cache of entities and observations streamed in so far — we
// merge them into the next render of results/graph/map rather
// than re-fetching from the server.
let _discoverEntities = [];

// The discoverer code lives outside the IIFE, so the module-private
// setStatus is not in scope here. Provide a global one that writes to the
// same footer element, guarded so a missing node can never throw.
function setStatus(text) {
  const el = document.getElementById('footer-status');
  if (el) el.textContent = text;
  const last = document.getElementById('last-run');
  if (last) last.textContent = text;
}

function setDiscoverProgress(step, found, max) {
  _discoverStep = step;
  _discoverFound = found;
  _discoverMax = max;
  const el = document.getElementById('discover-progress');
  if (!el) return;
  el.hidden = false;
  document.getElementById('discover-step').textContent = step;
  document.getElementById('discover-found').textContent = found;
  document.getElementById('discover-max').textContent = max;
}

function hideDiscoverProgress() {
  const el = document.getElementById('discover-progress');
  if (el) el.hidden = true;
}

async function startDiscover() {
  const q = document.getElementById('query').value.trim();
  if (!q) return;
  // LAN seeds go through the same blocking consent gate as Run.
  const lan = window.EstoridesLan || null;
  if (lan && lan.isLanQueryLocal(q)) {
    const ok = await lan.ensureLanConsent(q);
    if (!ok) {
      setStatus('LAN scan cancelled: permission required');
      showToast('error', 'LAN scan blocked', 'Explicit permission is required.');
      return;
    }
  }
  // Cancel any prior stream first.
  stopDiscover();
  document.getElementById('discover-btn').disabled = true;
  setDiscoverProgress(0, 0, 0);
  // Reset the entity cache — the new job is a fresh surface.
  _discoverEntities = [];
  fetch('/api/discover/start', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(Object.assign({
      value: q,
      type: 'auto',
      max_depth: 2,
      max_steps: 30,
      max_entities: 1000,
      deadline_s: 20,
      parallel: 4,
    }, (window.EstoridesLan ? window.EstoridesLan.lanRunFields(q) : {}))),
  })
    .then((r) => r.json())
    .then((j) => {
      if (j.error) {
        setStatus('discover: ' + j.error);
        document.getElementById('discover-btn').disabled = false;
        return;
      }
      _discoverJobId = j.job_id;
      // Pull max_steps out of the response so the progress bar
      // knows where it is going.
      _discoverMax = j.max_steps || 0;
      setStatus(`discover started · ${j.job_id} · case ${j.case_id}`);
      // Open the SSE stream.
      _discoverEventSource = new EventSource(_sseUrl('/api/discover/stream?job_id=' + j.job_id));
      _discoverEventSource.addEventListener('hello', (ev) => {
        try {
          const d = JSON.parse(ev.data);
          _discoverMax = d.cursor ? 0 : 0;  // we update on step events
        } catch (_) { /* ignore */ }
      });
      _discoverEventSource.addEventListener('message', (ev) => {
        let d;
        try { d = JSON.parse(ev.data); } catch (_) { return; }
        if (!d || !d.type) return;
        handleDiscoverEvent(d);
      });
      _discoverEventSource.addEventListener('closed', (ev) => {
        let d = {};
        try { d = JSON.parse(ev.data || '{}'); } catch (_) { /* ignore */ }
        setStatus(`discover ${d.status || 'done'} · ${d.steps_done || 0} steps · ${d.entities_seen || 0} entities`);
        hideDiscoverProgress();
        document.getElementById('discover-btn').disabled = false;
        if (_discoverEventSource) {
          _discoverEventSource.close();
          _discoverEventSource = null;
        }
        // Final render of all collected entities into the
        // entities tab and the graph.
        flushDiscoverEntities();
      });
      _discoverEventSource.onerror = () => {
        // EventSource auto-reconnects; the 'closed' event will
        // fire when the server actually ends the stream.
      };
    })
    .catch((e) => {
      setStatus('discover failed: ' + e);
      document.getElementById('discover-btn').disabled = false;
      hideDiscoverProgress();
    });
}

function stopDiscover() {
  if (_discoverJobId) {
    fetch('/api/discover/stop', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ job_id: _discoverJobId }),
    }).catch(() => { /* swallow — best effort */ });
  }
  if (_discoverEventSource) {
    _discoverEventSource.close();
    _discoverEventSource = null;
  }
  _discoverJobId = null;
  document.getElementById('discover-btn').disabled = false;
  hideDiscoverProgress();
}

function handleDiscoverEvent(ev) {
  switch (ev.type) {
    case 'started':
      setDiscoverProgress(0, 0, ev.max_steps || 0);
      break;
    case 'step_start':
      setDiscoverProgress(ev.step || _discoverStep, _discoverFound, _discoverMax);
      setStatus(`discover · resolving ${ev.target && ev.target.value} (depth ${ev.depth})`);
      break;
    case 'node_found':
      // Push the new entity into the cache; the next render
      // pass will pick it up. We also add it to the entities
      // tab inline so the user sees it appear in real time.
      _discoverFound++;
      if (ev.entity) {
        _discoverEntities.push(Object.assign(
          { source: 'discoverer' },
          ev.entity,
          { sources: [ev.from && ev.from.value].filter(Boolean) }
        ));
        addDiscoverEntityToTab(ev.entity, ev.from);
        // Also drop a marker on the map if it has coords.
        maybePlotDiscoverEntity(ev.entity);
      }
      setDiscoverProgress(_discoverStep, _discoverFound, _discoverMax);
      break;
    case 'step_done':
      // Bump the step counter; a small log line in status.
      break;
    case 'finished':
      setStatus(`discover done · ${ev.steps_done} steps · ${ev.entities_seen} entities`);
      hideDiscoverProgress();
      break;
    case 'error':
      setStatus('discover error: ' + ev.error);
      break;
  }
}

function addDiscoverEntityToTab(entity, from) {
  const list = document.getElementById('entities-list');
  if (!list) return;
  // Avoid duplicates with the simple in-memory check.
  const sig = (entity.type || '') + '|' + (entity.value || '');
  if (list.querySelector(`[data-sig="${CSS.escape(sig)}"]`)) return;
  const div = document.createElement('div');
  div.className = 'entity';
  div.setAttribute('data-sig', sig);
  div.setAttribute('data-type', entity.type);
  div.setAttribute('data-value', entity.value);
  div.innerHTML = `
    <span class="type">${escapeHtml(entity.type || '')}</span>
    <span class="value">${escapeHtml(entity.value)}</span>
    <span class="srcs">via ${escapeHtml((from && from.value) || 'discoverer')}</span>
    <button class="entity-expand" type="button" title="Resolve and add to graph">⤴</button>
  `;
  div.addEventListener('click', () => {
    // Defer to the in-module expandNode defined in the IIFE.
    // We can't call it directly because of the closure, so we
    // dispatch a custom event the module listens for.
    document.dispatchEvent(new CustomEvent('estorides:expand', {
      detail: { type: entity.type, value: entity.value }
    }));
  });
  list.appendChild(div);
}

function escapeHtml(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;')
    .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function maybePlotDiscoverEntity(entity) {
  // The discoverer mostly surfaces domains, not lat/lng. We can
  // still drop a flag at the country centroid if attributes
  // surface a country code; for now we skip — a follow-up
  // /api/intel/resolve click by the user gives a richer plot.
}

function flushDiscoverEntities() {
  // Trigger a redraw of the D3 graph with all collected nodes
  // so the user can see the full attack surface at once.
  if (!_discoverEntities.length) return;
  if (typeof window._drawDiscoverGraph === 'function') {
    window._drawDiscoverGraph(_discoverEntities);
  }
}

// ---- ollama model check ----
(function initOllamaCheck() {
  var modal = document.getElementById('no-model-modal');
  if (!modal) return;
  var statusEl = document.getElementById('modal-ollama-status');
  var dismiss = document.getElementById('modal-dismiss-btn');
  var retry = document.getElementById('modal-retry-btn');
  var close = document.getElementById('modal-close-btn');

  function check() {
    fetch('/api/ollama-status')
      .then(function(r) { return r.json(); })
      .then(function(data) {
        if (!data.reachable) {
          statusEl.textContent = 'Ollama is not running. Start it with: ollama serve';
          statusEl.className = 'modal-status error';
          modal.hidden = false;
        } else if (!data.models.length) {
          statusEl.textContent = 'Ollama is running but has no models pulled.';
          statusEl.className = 'modal-status error';
          modal.hidden = false;
        } else {
          modal.hidden = true;
        }
      })
      .catch(function() {
        statusEl.textContent = 'Could not reach the ollama status endpoint.';
        statusEl.className = 'modal-status error';
        modal.hidden = false;
      });
  }

  if (dismiss) dismiss.addEventListener('click', function() { modal.hidden = true; });
  if (close) close.addEventListener('click', function() { modal.hidden = true; });
  if (retry) retry.addEventListener('click', check);

  check();
})();
