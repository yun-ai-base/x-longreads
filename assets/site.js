/* X 长读 · shared behaviour: theme, reveal, reading progress, TOC spy, lightbox, catalog filter */
(function(){
  var doc = document.documentElement;
  var body = document.body;
  var topbar = document.getElementById('topbar');
  var bar = document.getElementById('bar');
  var toTop = document.getElementById('toTop');

  /* ---------- theme ---------- */
  var themeBtn = document.getElementById('themeBtn');
  var saved = null;
  try { saved = localStorage.getItem('xreads-theme') || localStorage.getItem('ai10x-theme'); } catch(e){}
  if (!saved && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) saved = 'dark';
  if (saved) doc.setAttribute('data-theme', saved);
  syncThemeMeta();
  if (themeBtn) themeBtn.addEventListener('click', function(){
    var next = doc.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    doc.setAttribute('data-theme', next);
    try { localStorage.setItem('xreads-theme', next); } catch(e){}
    syncThemeMeta();
  });
  function syncThemeMeta(){
    var dark = doc.getAttribute('data-theme') === 'dark';
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute('content', dark ? '#14120e' : '#f2e9d8');
  }

  /* ---------- scroll: topbar state, progress, to-top ---------- */
  var links = Array.prototype.slice.call(document.querySelectorAll('.toc > .toc-list a'));
  var anchors = links.map(function(a){ return document.getElementById(a.getAttribute('data-target')); });
  var ticking = false;

  function update(){
    ticking = false;
    var st = window.pageYOffset || doc.scrollTop || 0;
    if (topbar) topbar.classList.toggle('scrolled', st > 10);
    if (toTop) toTop.classList.toggle('show', st > 720);
    if (bar){
      var h = doc.scrollHeight - window.innerHeight;
      bar.style.width = (h > 0 ? Math.min(100, Math.max(0, st / h * 100)) : 0) + '%';
    }
    if (links.length){
      var cur = null;
      for (var i = 0; i < links.length; i++){
        var el = anchors[i];
        if (!el) continue;
        if (el.getBoundingClientRect().top + st <= st + 150) cur = links[i].getAttribute('data-target');
      }
      if (cur === null) cur = 'brief';
      links.forEach(function(a){ a.classList.toggle('active', a.getAttribute('data-target') === cur); });
    }
  }
  function onScroll(){ if (!ticking){ ticking = true; window.requestAnimationFrame(update); } }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  update();

  if (toTop) toTop.addEventListener('click', function(){ window.scrollTo({ top: 0, behavior: 'smooth' }); });

  /* ---------- reveal ---------- */
  var reveals = Array.prototype.slice.call(document.querySelectorAll('.reveal'));
  if ('IntersectionObserver' in window){
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if (en.isIntersecting){ en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.06 });
    reveals.forEach(function(el){ io.observe(el); });
  } else {
    reveals.forEach(function(el){ el.classList.add('in'); });
  }

  /* ---------- article only: TOC drawer + lightbox ---------- */
  var drawer = document.getElementById('drawer');
  var tocBtn = document.getElementById('tocBtn');
  function setDrawer(open){
    if (!drawer) return;
    drawer.classList.toggle('open', open);
    drawer.setAttribute('aria-hidden', open ? 'false' : 'true');
    body.classList.toggle('lock', open);
  }
  if (tocBtn && drawer) tocBtn.addEventListener('click', function(){ setDrawer(true); });
  if (drawer) drawer.addEventListener('click', function(e){
    if (e.target.closest('[data-close]') || e.target.closest('a')) setDrawer(false);
  });

  var lb = document.getElementById('lightbox');
  var lbImg = document.getElementById('lbImg');
  var lbCap = document.getElementById('lbCap');
  var lastFocus = null;
  function openLb(frame){
    var img = frame.querySelector('img');
    var fig = frame.closest('.fig');
    var cap = fig ? fig.querySelector('figcaption') : null;
    lastFocus = frame;
    lbImg.src = img.currentSrc || img.src;
    lbImg.alt = img.alt || '';
    lbCap.textContent = cap ? cap.innerText.replace(/\s+/g, ' ').trim() : '';
    lb.classList.add('open');
    body.classList.add('lock');
  }
  function closeLb(){
    if (!lb) return;
    lb.classList.remove('open');
    body.classList.remove('lock');
    if (lastFocus){ lastFocus.focus({ preventScroll: true }); lastFocus = null; }
  }
  if (lb){
    document.querySelectorAll('.fig-frame').forEach(function(frame){
      frame.addEventListener('click', function(e){ e.preventDefault(); openLb(frame); });
      frame.addEventListener('keydown', function(e){
        if (e.key === 'Enter' || e.key === ' '){ e.preventDefault(); openLb(frame); }
      });
    });
    lb.addEventListener('click', function(e){ if (e.target !== lbImg && !e.target.closest('.lb-close')) closeLb(); });
    var lbClose = document.getElementById('lbClose');
    if (lbClose) lbClose.addEventListener('click', closeLb);
  }
  document.addEventListener('keydown', function(e){
    if (e.key === 'Escape'){
      setDrawer(false);
      if (lb && lb.classList.contains('open')) closeLb();
    }
  });
  window.addEventListener('resize', function(){ if (window.innerWidth > 1080) setDrawer(false); });

  /* ---------- catalog only: tag + keyword filter ---------- */
  var filterRow = document.getElementById('filterRow');
  if (filterRow){
    var input = document.getElementById('searchInput');
    var tagBtns = Array.prototype.slice.call(filterRow.querySelectorAll('.tag-btn'));
    var items = Array.prototype.slice.call(document.querySelectorAll('.catalog-item'));
    var empty = document.getElementById('emptyState');
    var activeTag = '';
    function apply(){
      var q = (input && input.value || '').trim().toLowerCase();
      var shown = 0;
      items.forEach(function(el){
        var tags = '|' + (el.getAttribute('data-tags') || '') + '|';
        var hay = (el.getAttribute('data-q') || '').toLowerCase();
        var ok = (!activeTag || tags.indexOf('|' + activeTag + '|') !== -1) && (!q || hay.indexOf(q) !== -1);
        el.classList.toggle('hide', !ok);
        if (ok) shown++;
      });
      if (empty) empty.classList.toggle('show', shown === 0);
    }
    tagBtns.forEach(function(btn){
      btn.addEventListener('click', function(){
        activeTag = btn.getAttribute('data-tag') || '';
        tagBtns.forEach(function(b){ b.classList.toggle('on', b === btn); });
        apply();
      });
    });
    if (input) input.addEventListener('input', apply);
  }
})();
