/* Spoovio — filters, sticky Filters button, floating menu.
   Everything works without this file too: the page simply shows
   the featured projects, the top navigation and no floating buttons. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Covers: if an image file is missing, fall back to the hatched placeholder. */
  $$('.cover img').forEach(function (img) {
    var ok = function () { img.classList.add('ok'); };
    var fail = function () { img.remove(); };
    if (img.complete) { if (img.naturalWidth) { ok(); } else { fail(); } }
    else { img.addEventListener('load', ok); img.addEventListener('error', fail); }
  });

  /* Partner logos: if a logo file is missing, show the partner's name instead. */
  $$('.plogo img').forEach(function (img) {
    var fail = function () {
      var name = img.closest('a').querySelector('.pname');
      img.parentNode.remove();
      if (name) { name.classList.remove('sr'); }
    };
    if (img.complete && img.naturalWidth === 0) { fail(); } else { img.addEventListener('error', fail); }
  });

  /* ---------- filters ---------- */
  var grid = $('[data-projects]');
  var mode = grid ? grid.getAttribute('data-projects') : null; // "home" | "portfolio"
  var SLOTS = ['c6 r4', 'c3 r4', 'c3 r4', 'c4 r3', 'c4 r3', 'c4 r3'];
  var fbtn = $('.fbtn'), fpanel = $('#fpanel'), dock = $('.fdock');

  function applyFilter(f) {
    $$('[data-filter]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-filter') === f)); });
    var src = $('.fb[data-filter="' + f + '"]'), cur = $('.fcur');
    if (src && cur) { cur.textContent = src.getAttribute('data-label') + ' · ' + src.getAttribute('data-count'); }
    if (mode === 'home') {
      var tbl = $('.ptbl[data-kind="' + f + '"]'), mo = $('#work .mo');
      $$('#work .ptbl').forEach(function (t) { t.hidden = t !== tbl; });
      grid.hidden = !!tbl;
      if (mo) { mo.hidden = !!tbl; }
      if (tbl) { return; } // this kind is shown as a table, not as tiles
      var tiles = $$('.tile', grid);
      var list = f === 'all'
        ? tiles.filter(function (t) { return t.hasAttribute('data-featured'); })
               .sort(function (a, b) { return a.getAttribute('data-featured') - b.getAttribute('data-featured'); })
        : tiles.filter(function (t) { return t.getAttribute('data-kind') === f; }).slice(0, 6);
      tiles.forEach(function (t) { t.hidden = true; t.className = 'tile'; });
      list.forEach(function (t, i) {
        t.hidden = false;
        t.className = 'tile ' + SLOTS[i] + (i === 0 ? ' big' : '');
        grid.appendChild(t); // keep visible tiles in display order
      });
      var n = $('[data-shown-count]');
      if (n) { n.textContent = list.length; }
    } else if (mode === 'portfolio') {
      $$('.grp', grid).forEach(function (g) { g.hidden = !(f === 'all' || g.getAttribute('data-kind') === f); });
    }
  }

  function closeDock() {
    if (!fbtn) { return; }
    fbtn.setAttribute('aria-expanded', 'false');
    fpanel.hidden = true;
  }

  $$('[data-filter]').forEach(function (b) {
    b.addEventListener('click', function () {
      applyFilter(b.getAttribute('data-filter'));
      if (b.classList.contains('fopt')) {
        closeDock();
        var target = $(mode === 'home' ? '#work' : '#projects');
        if (target) { target.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); }
      }
    });
  });

  if (fbtn) {
    fbtn.addEventListener('click', function () {
      var open = fbtn.getAttribute('aria-expanded') === 'true';
      fbtn.setAttribute('aria-expanded', String(!open));
      fpanel.hidden = open;
    });
  }

  /* ---------- when to show the floating buttons ---------- */
  var barGone = false, areaInView = true, headerGone = false, menuOpen = false;
  var fab = $('.fab'), menu = $('#menu'), page = $('.gp');

  function syncDock() {
    if (!dock) { return; }
    var show = barGone && areaInView && !menuOpen;
    dock.hidden = !show;
    if (!show) { closeDock(); }
  }
  function syncFab() { if (fab) { fab.hidden = !(headerGone || menuOpen); } }

  if ('IntersectionObserver' in window) {
    var bar = $('#filterbar');
    var area = $(mode === 'home' ? '#work' : '#projects');
    if (bar && dock) {
      new IntersectionObserver(function (entries) {
        var e = entries[0];
        barGone = !e.isIntersecting && e.boundingClientRect.top < 0;
        syncDock();
      }).observe(bar);
    }
    if (area && dock) {
      new IntersectionObserver(function (entries) {
        areaInView = entries[0].isIntersecting;
        syncDock();
      }, { rootMargin: '-160px 0px 0px 0px' }).observe(area);
    }
    var header = $('#site-header');
    if (header && fab) {
      new IntersectionObserver(function (entries) {
        headerGone = !entries[0].isIntersecting;
        syncFab();
      }).observe(header);
    }
  }

  /* ---------- full-screen menu ---------- */
  function setMenu(open, restoreFocus) {
    menuOpen = open;
    menu.hidden = !open;
    if (!open) { closeDrops(); }
    fab.setAttribute('aria-expanded', String(open));
    fab.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    document.documentElement.classList.toggle('lock', open);
    if (page) { if (open) { page.setAttribute('inert', ''); } else { page.removeAttribute('inert'); } }
    syncFab();
    syncDock();
    if (open) { var first = $('a', menu); if (first) { first.focus(); } }
    else if (restoreFocus) { fab.focus(); }
  }

  if (fab && menu) {
    fab.addEventListener('click', function () { setMenu(!menuOpen, true); });
    $$('a', menu).forEach(function (a) { a.addEventListener('click', function () { setMenu(false, false); }); });
  }

  /* ---------- project tables: 10 rows per page ---------- */
  $$('.ptbl[data-pages]').forEach(function (box) {
    var pages = +box.getAttribute('data-pages'), per = +box.getAttribute('data-per'), total = +box.getAttribute('data-total');
    if (pages < 2) { return; }
    var cur = 1, info = $('.pgi', box);
    function show(n, focusTable) {
      cur = Math.max(1, Math.min(pages, n));
      $$('tbody tr', box).forEach(function (tr) { tr.classList.toggle('off', +tr.getAttribute('data-pg') !== cur); });
      $$('.pgn', box).forEach(function (b) {
        if (+b.getAttribute('data-go') === cur) { b.setAttribute('aria-current', 'page'); } else { b.removeAttribute('aria-current'); }
      });
      $('[data-go="prev"]', box).disabled = cur === 1;
      $('[data-go="next"]', box).disabled = cur === pages;
      info.textContent = ((cur - 1) * per + 1) + '–' + Math.min(cur * per, total) + ' of ' + total;
      if (focusTable && box.getBoundingClientRect().top < 0) {
        box.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
      }
    }
    $$('.pgb', box).forEach(function (b) {
      b.addEventListener('click', function () {
        var go = b.getAttribute('data-go');
        show(go === 'prev' ? cur - 1 : go === 'next' ? cur + 1 : +go, true);
      });
    });
  });

  /* ---------- "products" dropdowns (top bar and full-screen menu) ---------- */
  var drops = $$('.dd, .mdd').map(function (w) {
    var btn = $('button[aria-controls]', w), panel = $('#' + btn.getAttribute('aria-controls'));
    var set = function (open) { btn.setAttribute('aria-expanded', String(open)); panel.hidden = !open; };
    btn.addEventListener('click', function () { set(btn.getAttribute('aria-expanded') !== 'true'); });
    w.addEventListener('focusout', function (e) { if (!e.relatedTarget || !w.contains(e.relatedTarget)) { set(false); } });
    $$('a', panel).forEach(function (a) { a.addEventListener('click', function () { set(false); }); });
    return { w: w, btn: btn, panel: panel, set: set };
  });
  document.addEventListener('click', function (e) {
    drops.forEach(function (d) { if (!d.w.contains(e.target)) { d.set(false); } });
  });
  function closeDrops() {
    var was = null;
    drops.forEach(function (d) { if (!d.panel.hidden) { was = d; } d.set(false); });
    return was;
  }

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') { return; }
    var d = closeDrops();
    if (d) { d.btn.focus(); return; }
    if (menuOpen) { setMenu(false, true); }
    else if (fpanel && !fpanel.hidden) { closeDock(); fbtn.focus(); }
  });
})();
