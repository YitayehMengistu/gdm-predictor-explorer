/* Minimal stand-in for the dashboard runtime, so the explorer runs as a static site (e.g. GitHub Pages).
   Provides dash.data, dash.calc, dash.draw, dash.onData, dash.setLink and dash.colors.
   Data are loaded from data/explorer_*.json ({rows, meta}). */
(function () {
  'use strict';
  var FILES = {
    catalogue: 'data/explorer_catalogue.json',
    papers: 'data/explorer_papers.json',
    ranks: 'data/explorer_ranks.json',
    domains: 'data/explorer_domains.json',
    summary: 'data/explorer_summary.json',
    screening: 'data/explorer_screening.json'
  };
  var store = {}, state = 'loading', draws = {}, calcs = {}, calcCache = {}, listeners = [];

  function data(id) {
    if (calcs[id]) {
      var c = calcs[id];
      var ins = c.inputs.map(data);
      for (var i = 0; i < ins.length; i++) if (ins[i].status !== 'ok') return { status: ins[i].status, data: null };
      if (!(id in calcCache)) calcCache[id] = c.fn.apply(null, ins.map(function (d) { return d.data; }));
      return { status: 'ok', data: calcCache[id] };
    }
    if (state === 'error') return { status: 'error', data: [], message: 'Could not load the data files.' };
    if (!(id in store)) return { status: state === 'ok' ? 'missing' : 'loading', data: [] };
    var rows = store[id];
    return { status: 'ok', data: rows, columns: rows.length ? Object.keys(rows[0]) : [] };
  }

  function run(name) {
    var fn = draws[name];
    if (!fn) return;
    document.querySelectorAll('[data-draw="' + name + '"]').forEach(function (el) {
      if (el.closest('[hidden]')) return;
      try { fn(el); } catch (e) { console.error('[explorer] drawing "' + name + '" failed', e); }
    });
  }
  function runAll() {
    listeners.forEach(function (f) { try { f(); } catch (e) { console.error(e); } });
    Object.keys(draws).forEach(run);
  }

  window.dash = {
    colors: ['var(--gx-s1)', 'var(--gx-s2)', 'var(--gx-s3)', 'var(--gx-s4)'],
    data: data,
    calc: function (id, opts) { calcs[id] = opts; },
    draw: function (name, fn) {
      if (fn === undefined) { run(name); return; }
      if (typeof fn === 'function') { draws[name] = fn; return; }
      var made = new WeakMap();
      draws[name] = function (el) {
        if (!made.has(el)) { el.replaceChildren(); made.set(el, fn.mount ? fn.mount(el) : undefined); }
        if (fn.update) fn.update(el, made.get(el));
      };
    },
    onData: function (fn) { listeners.push(fn); try { fn(); } catch (e) { console.error(e); } },
    setLink: function (name) { try { history.replaceState(null, '', '#' + name); } catch (e) { /* ignore */ } },
    params: function () { return {}; }, setParams: function () {}, resetParams: function () {}, refresh: function () {},
    __runAll: runAll,
    __start: function () {
      Promise.all(Object.keys(FILES).map(function (k) {
        return fetch(FILES[k]).then(function (r) {
          if (!r.ok) throw new Error(FILES[k] + ' ' + r.status);
          return r.json();
        }).then(function (j) { store[k] = j.rows; });
      })).then(function () { state = 'ok'; runAll(); })
        .catch(function (e) { console.error('[explorer] data load failed', e); state = 'error'; runAll(); });
    }
  };

  // Draw a section when it is shown, and redraw visible charts when the width changes.
  new MutationObserver(function (ms) {
    ms.forEach(function (m) {
      var t = m.target;
      if (m.attributeName === 'hidden' && !t.hidden && t.classList && t.classList.contains('gx-page')) {
        var names = {};
        t.querySelectorAll('[data-draw]').forEach(function (el) { names[el.dataset.draw] = 1; });
        Object.keys(names).forEach(run);
      }
    });
  }).observe(document.documentElement, { attributes: true, subtree: true, attributeFilter: ['hidden'] });
  var timer, lastW = window.innerWidth;
  window.addEventListener('resize', function () {
    if (window.innerWidth === lastW) return;
    lastW = window.innerWidth;
    clearTimeout(timer);
    timer = setTimeout(function () { Object.keys(draws).forEach(run); }, 150);
  });
})();
