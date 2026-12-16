/* Home: one running stitch that sews the sections together (15/12/2026).
   The QR code that brings visitors here is cross-stitched by hand, and the
   welcome screen (js/intro.js) sews the logo; this thread carries the idea
   down the page. It goes into each card at its top-left edge, runs hidden
   behind the card (the svg sits under the sections), comes out at the
   bottom-right and crosses the gap to the next card. Sections with no card
   (values, products) are passed in the side margin, never over the content.
   Scrolling reveals it from the top (a clip rect, cheap on phones), a knot
   tightens where it enters each card, and a needle leads while it is in the
   open. Less motion asked for: the whole thread, no needle. Decorative only:
   aria-hidden, no text, no clicks.

   Other pages (16/12/2026: Câu chuyện, Mô hình) give a card selector in
   data-thread. There the cards sit under headings and text, so the thread
   never cuts across to a card's corner: it runs down the right margin and,
   where a card reaches that margin (the right column of a grid), it tucks
   in at the card's right edge, runs hidden behind it and comes back out
   near its bottom. Index keeps data-thread empty and the layout above. */
(function () {
  var run = document.querySelector('[data-thread]');
  if (!run || !window.SVGElement || !document.createElementNS) return;

  var NS = 'http://www.w3.org/2000/svg';
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('class', 'thread-svg');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('focusable', 'false');
  var clip = document.createElementNS(NS, 'clipPath');
  clip.id = 'thread-clip';
  var clipRect = document.createElementNS(NS, 'rect');
  clipRect.setAttribute('x', '-50');
  clipRect.setAttribute('y', '-50');
  clip.appendChild(clipRect);
  var defs = document.createElementNS(NS, 'defs');
  defs.appendChild(clip);
  svg.appendChild(defs);
  var path = document.createElementNS(NS, 'path');
  path.setAttribute('class', 'thread-path');
  path.setAttribute('clip-path', 'url(#thread-clip)');
  svg.appendChild(path);
  run.insertBefore(svg, run.firstChild);

  var needle = document.createElement('span');
  needle.className = 'thread-needle';
  needle.setAttribute('aria-hidden', 'true');
  needle.innerHTML = '<svg viewBox="0 0 40 8"><path d="M39 4 L10 1.9 Q1 4 10 6.1 Z"/><ellipse cx="12.5" cy="4" rx="3" ry="1.05"/></svg>';
  if (!still) run.appendChild(needle);

  var knots = [], samples = [], cards = [], H = 0, raf = 0;

  function box(el) {
    var r = el.getBoundingClientRect(), o = run.getBoundingClientRect();
    return { l: r.left - o.left, t: r.top - o.top, r: r.right - o.left, b: r.bottom - o.top };
  }

  // a gentle wobble down a margin, so it reads as hand sewn, not ruled
  function down(d, x, y0, y1) {
    var n = Math.max(1, Math.round((y1 - y0) / 140)), step = (y1 - y0) / n;
    for (var i = 0; i < n; i++) {
      var a = y0 + i * step, w = (i % 2 ? -1 : 1) * 5;
      d.push('C' + (x + w) + ' ' + (a + step * 0.33) + ',' + (x + w) + ' ' + (a + step * 0.66) + ',' + x + ' ' + (a + step));
    }
  }
  // S-curve from one point to the next, y never goes back up
  function to(d, a, b) {
    var my = (a[1] + b[1]) / 2;
    d.push('C' + a[0] + ' ' + my + ',' + b[0] + ' ' + my + ',' + b[0] + ' ' + b[1]);
  }

  function layout() {
    var W = run.clientWidth;
    H = run.scrollHeight;
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    svg.style.height = H + 'px';
    clipRect.setAttribute('width', W + 100);
    knots.forEach(function (k) { k.el.remove(); });
    knots = []; cards = [];

    var secs = run.querySelectorAll(':scope > section');
    if (!secs.length) return;
    var side = (run.getAttribute('data-thread') || '').trim();
    var first = box(secs[0]);
    var pt = [W / 2, Math.max(8, first.t + 16)];
    var d = ['M' + pt[0] + ' ' + pt[1]];
    addKnot(pt[0], pt[1], true);

    for (var i = 0; i < secs.length; i++) {
      var s = secs[i];
      if (side) { pt = margin(d, s, pt, W, side); continue; }
      var card = s.querySelector('.studio-teaser, .season-banner, .ws-teaser, .email-section');
      var inner = box(s.querySelector('.container, .container-narrow') || s);
      var cs = s.querySelector('.container, .container-narrow');
      var pad = cs ? parseFloat(getComputedStyle(cs).paddingLeft) || 0 : 0;
      var gutL = inner.l + pad, gutR = inner.r - pad;
      if (card) {
        var c = box(card);
        cards.push(c);
        var dx = Math.min(48, (c.r - c.l) * 0.12);
        var inPt = [c.l + dx, c.t + 3], outPt = [c.r - dx, c.b - 3];
        to(d, pt, inPt);
        addKnot(inPt[0], c.t);
        // hidden behind the card: a straight run is enough
        d.push('L' + outPt[0] + ' ' + outPt[1]);
        pt = outPt;
      } else {
        // open section: down the right margin, a knot beside the heading
        var gx = gutR + Math.max(8, Math.min(40, (W - gutR) / 2));
        if (gx > W - 6) gx = W - 6;
        var top = box(s).t + 24, bot = box(s).b - 24;
        var head = s.querySelector('.section-header');
        to(d, pt, [gx, top]);
        if (head) addKnot(gx, box(head).t + 10);
        down(d, gx, top, bot);
        pt = [gx, bot];
      }
    }
    path.setAttribute('d', d.join(' '));

    // sample the path once: y only grows along it, so the tip for a given
    // scroll line is a binary search away
    var len = path.getTotalLength();
    samples = [];
    for (var l = 0; l <= len; l += 6) {
      var p = path.getPointAtLength(l);
      samples.push([l, p.x, p.y]);
    }
    tick();
  }

  // other pages: down the right margin of one section, tucking into each
  // card that reaches that margin; returns where the thread leaves it
  function margin(d, s, pt, W, sel) {
    var cs = s.querySelector('.container, .container-narrow, .prose');
    var inner = box(cs || s);
    var pad = cs ? parseFloat(getComputedStyle(cs).paddingRight) || 0 : 0;
    var gutR = inner.r - pad;
    var gx = gutR + Math.max(8, Math.min(40, (W - gutR) / 2));
    if (gx > W - 6) gx = W - 6;
    var sb = box(s), top = sb.t + 24, bot = sb.b - 24;
    var head = s.querySelector('.section-header, h2');
    to(d, pt, [gx, top]);
    if (head) addKnot(gx, box(head).t + 10);
    var y = top;
    var list = s.querySelectorAll(sel);
    for (var j = 0; j < list.length; j++) {
      var c = box(list[j]);
      // only the right column, one card per row, tall enough to tuck into
      if (c.r < gutR - 24 || c.t < y + 12 || c.b - c.t < 90 || c.b > bot) continue;
      var inY = c.t + 22, outY = c.b - 22;
      down(d, gx, y, inY - 4);
      d.push('L' + (c.r - 2) + ' ' + inY);
      addKnot(c.r, inY);
      // hidden behind the card
      d.push('L' + (c.r - 18) + ' ' + (inY + 10) + ' L' + (c.r - 18) + ' ' + outY);
      d.push('L' + (c.r - 2) + ' ' + (outY + 4));
      to(d, [c.r - 2, outY + 4], [gx, c.b + 6]);
      cards.push(c);
      y = c.b + 6;
    }
    if (bot > y) down(d, gx, y, bot);
    return [gx, Math.max(y, bot)];
  }

  function addKnot(x, top, start) {
    var el = document.createElement('span');
    el.className = 'thread-knot' + (start ? ' is-start' : '');
    el.setAttribute('aria-hidden', 'true');
    el.style.left = x + 'px';
    el.style.top = top + 'px';
    run.appendChild(el);
    knots.push({ el: el, at: top });
  }

  function inside(x, y) {
    for (var i = 0; i < cards.length; i++) {
      var c = cards[i];
      if (x > c.l + 2 && x < c.r - 2 && y > c.t + 2 && y < c.b - 2) return true;
    }
    return false;
  }

  function tick() {
    raf = 0;
    if (!samples.length) return;
    var o = run.getBoundingClientRect();
    var line = still ? H + 100 : (innerHeight * 0.72 - o.top);
    clipRect.setAttribute('height', Math.max(0, line + 50));
    knots.forEach(function (k) { k.el.classList.toggle('is-tied', line >= k.at - 2); });
    if (still) return;
    var lo = 0, hi = samples.length - 1;
    while (lo < hi) { var m = (lo + hi + 1) >> 1; if (samples[m][2] <= line) lo = m; else hi = m - 1; }
    var s = samples[lo], n = samples[Math.min(samples.length - 1, lo + 2)];
    var show = line > 0 && lo < samples.length - 3 && !inside(s[1], s[2]);
    needle.classList.toggle('is-on', show);
    if (show) {
      var ang = Math.atan2(n[2] - s[2], n[1] - s[1]) * 180 / Math.PI;
      needle.style.transform = 'translate(' + s[1] + 'px,' + s[2] + 'px) rotate(' + ang + 'deg)';
    }
  }
  function onScroll() { if (!raf) raf = requestAnimationFrame(tick); }

  var lay = 0;
  // while the width changes the old drawing would stretch over the text:
  // hide it until the new one is laid out
  var lastW = run.clientWidth;
  function relayout() {
    if (run.clientWidth !== lastW) { lastW = run.clientWidth; run.classList.add('is-moving'); }
    clearTimeout(lay);
    lay = setTimeout(function () { layout(); run.classList.remove('is-moving'); }, 120);
  }
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', relayout);
  addEventListener('load', layout);
  if (window.ResizeObserver) new ResizeObserver(relayout).observe(run);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(relayout);
  layout();
})();
