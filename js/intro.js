/* Gem Chạm Sắc · màn chào thêu tay (index.html)
 *
 * Who sees it: decided by the small script in the <head> of index.html, which
 * puts class "gem-intro" + data-intro on <html> before the page paints:
 *   - data-intro="qr": the visitor came from the hand-stitched QR code
 *     (gemchamsac.com/?src=qr). Once per tab.
 *   - Nobody else sees it (Anna 16/12/2026: only visitors from the QR).
 *   - ?intro=qr / ?intro=1 forces it, for checking (1 = the logo-only run).
 *   - Nothing with prefers-reduced-motion.
 *
 * What it does, on a fabric screen with an embroidery hoop:
 *   qr: the QR code is cross-stitched X by X, then unpicked from the middle
 *       out while a needle sews the Gem logo in running stitch.
 *   hi: the needle sews the logo straight away.
 * Then "Chạm Xanh · Gửi Sắc" is written under the hoop, and the sewn mark
 * flies up into the logo in the header. Tap anywhere, Esc or "Bỏ qua" skips
 * to the end.
 *
 * Drawing is one <canvas>, no images. The logo is a centreline traced from
 * images/logo/gem_logo_master.png (457 × 488), so the thread follows the
 * logo's own single line. QR is GemVietQR.matrix('https://gemchamsac.com/?src=qr',
 * {ecl:'M'}) computed once and stored below (1 = dark module).
 */
(function () {
  'use strict';
  var html = document.documentElement;
  var mode = html.getAttribute('data-intro');
  if (!mode || !html.classList.contains('gem-intro')) return;
  if (window.__gemIntroT) clearTimeout(window.__gemIntroT);

  // Same tag basket.js keeps: an order placed later in this visit is marked
  // "[nguồn: qr]".
  try {
    var src = new URLSearchParams(location.search).get('src');
    if (src && /^[a-z0-9-]{1,24}$/.test(src)) sessionStorage.setItem('gem-src', src);
  } catch (e) { /* private mode */ }

  var QR_N = 29;
  var QR = '1111111011100111011100111111110000010111001001010001000001101110100010000010111010111011011101010001011011100101110110111010001000101011001011101100000100111010111111010000011111111010101010101010111111100000000111000011111000000000101101110101110101100010010110011110001000111000111111000111010011100111001000001010110000100000011100010100010000011100101001110011010000000110010111100000100101111001000111110001100011010111010011001110101010011000010101110010001000111110100100111011110111010000010000110101010000001011101000001111001111111010111010000010100111001100111110000100010111100000011011011111111000000000010010001110010001111111111110101000110111101011010100000101111011100101000110001011101001110000010011111010110111010101011000111110111010101110101110010010010101001011000001001001100000011010101011111110110000101011111000010';
  var MARK = [[14,291,14.7,288.5,10.7,275,8.1,257,10.9,238,15.1,228.4,23.2,217,28,212.7,40,204.8,47,202,66,197.7,89,197,118,199,136,198.6,156,203.8,167,207.7,174,209],[134,198,128,184,116.6,167,111.4,156,109.1,149,106,130,106,110,108.7,93,110.7,85,116.2,71,124.9,56,133.7,45.2,152,28.9,173,17.2,187,12.3,213,8,229,8,237,8.9,252,11.6,264,14.8,277,20.2,283,23.6,298,33.3,304.3,38.7,321.1,58,329.8,73,337.6,94,339.3,102,342,123,341,139,338.3,157,332.8,174,324.3,191,316.3,202,306.2,212.9,293,222.8,285,227.4,268,233.8,251,237,236,238,218,236.4,207,234,196,230.4,187.7,225.7,176.1,215,175.3,211,176.4,208.3,182,205.8,197,204.4,213,200.4,228,193.7,238,186,248.6,175,256.9,162,262,148,265,133,263.1,120,258.9,109,255.3,103,250,97.2,236,89.3,224,87,215,87,209,88,202,90.3,197,93,191.1,97.7,186.7,103,182.7,111,180.7,123,180.7,129,183.2,140,185.1,144,189.4,149.9,196,155.4,202,158.6,208,160.2,215,161,222,160.7,231.5,158.3,234,157],[394,142,432,130.3,442,129.3,443.8,129.7,445.4,131.3,446.1,134,443.4,160,437.9,187,433,204,425.2,226,414.6,250,401.8,272,390.8,288.2,379.2,301.2,357.6,320.9,349.1,325.7,342,331.3,330,338,316,344.7,281,357,265,364,252,371.7,247,373.8,240,374,233,371.4,216,361,195,351.8,187,349.2,157,342.6,135,340,95,340,76,342,73.1,341.3,70.2,338.9,69,334,69,303],[69,382,74,381,191,381,202,383,214,387.6,226.2,396.7,230,398.4,238,400.8,247,401,254,399.1,262,394.3,270,388.3,281,382.8,293,379.4,430,379,436,378]];
  var LETTERS = [[148,425,142,421.2,134,418.6,126,418,114.2,420,108.9,423.2,102.7,429,101,432,100.6,435.7,96.4,441,95.2,448,95.8,455,98,463,103.8,471,111,476.8,118,479.3,126,481,139,479.2,143.7,477,145,475,151,468,152,453,135,453],[262,422,259.5,419.7,255,418.4,224,419,221,419.7,218.7,421.3,217,426,218,443,217,474,218.7,478.6,221,480.2,225,481,260,481],[219,449,250,449,252.2,449.2,253,450],[324,481,323,476,323,441,323.8,437,324.8,435.7,327.1,434.8,330,435.4,335.7,439.3,341.2,447,349.6,462,352.3,465,355,465.8,359,464.3,365.2,459.7,367.9,459.4,366.7,457,366.4,454,373.3,441,377,437.1,383,434.7,386.3,435.6,388,440,388,481]];
  var LOGO_W = 457, LOGO_H = 488;
  var MARK_BOX = [8, 8, 447, 400];          // the mark without the letters "GEM"

  var C = {
    ink: '#3D4A2E',
    sage: '#87965A',
    shade: 'rgba(61, 74, 46, 0.22)',
    shine: 'rgba(255, 255, 255, 0.38)',
    steel: '#9AA0A3',
    steelHi: '#EEF0F0'
  };

  // timeline, seconds
  var T = mode === 'qr'
    ? { qr0: 0.35, qrSpread: 0.85, x: 0.16, un0: 1.6, unSpread: 0.45, un: 0.2, sew0: 1.75, sew: 1.75, tag: 3.0, fly: 3.95 }
    : { sew0: 0.45, sew: 1.75, tag: 1.7, fly: 2.65 };
  var FLY = 0.85;

  // Both languages at once: a scanned QR can be in anyone's hands. The
  // visitor's chosen language (if any) goes first, the other one under it.
  var TXT = {
    qr:    { vi: 'Bạn vừa quét một mã QR thêu tay.', en: 'You just scanned a hand-stitched QR code.' },
    hi:    { vi: 'Chào bạn, đây là Gem Chạm Sắc.', en: 'Hello, this is Gem Chạm Sắc.' },
    where: { vi: 'Không gian tái chế sáng tạo · Hà Nội', en: 'A creative upcycling space · Hanoi' }
  };
  var first = (window.GemI18n && window.GemI18n.getLang && window.GemI18n.getLang() === 'en') ? 'en' : 'vi';
  var second = first === 'en' ? 'vi' : 'en';
  function both(el, t) {
    var a = document.createElement('span'), b = document.createElement('span');
    a.lang = first; a.textContent = t[first];
    b.lang = second; b.className = 'intro-alt'; b.textContent = t[second];
    el.appendChild(a); el.appendChild(b);
  }

  /* ---------- DOM ---------- */
  var root = document.createElement('div');
  root.className = 'intro is-' + mode;
  root.setAttribute('role', 'presentation');
  root.innerHTML =
    '<p class="intro-eyebrow"></p>' +
    '<div class="intro-hoop"><div class="intro-cloth"></div></div>' +
    '<p class="intro-tag">Chạm Xanh · Gửi Sắc</p>' +
    '<p class="intro-where"></p>' +
    '<button type="button" class="intro-skip">Bỏ qua · Skip</button>';
  both(root.querySelector('.intro-eyebrow'), mode === 'qr' ? TXT.qr : TXT.hi);
  both(root.querySelector('.intro-where'), TXT.where);
  var skipBtn = root.querySelector('.intro-skip');

  var hoop = root.querySelector('.intro-hoop');
  var cloth = root.querySelector('.intro-cloth');
  var canvas = document.createElement('canvas');
  canvas.className = 'intro-canvas';
  cloth.appendChild(canvas);
  document.body.appendChild(root);
  html.classList.add('gem-intro-live');

  /* ---------- geometry ---------- */
  var size, dpr, ctx, cell, qx0, k, ox, oy;
  var xs = [], track = [], sewLen = 0;

  function layout() {
    size = cloth.clientWidth;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(size * dpr);
    canvas.height = Math.round(size * dpr);
    canvas.style.width = canvas.style.height = size + 'px';
    ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    // QR square inside the circle; Aida holes line up with its cells
    var side = size * 0.62;
    cell = side / QR_N;
    qx0 = (size - side) / 2;
    cloth.style.setProperty('--cell', cell + 'px');
    cloth.style.setProperty('--off', (qx0 % cell) + 'px');

    // logo, centred, a little above the middle (the letters sit low)
    k = (size * 0.66) / LOGO_H;
    ox = (size - LOGO_W * k) / 2;
    oy = (size - LOGO_H * k) / 2 - size * 0.01;

    buildQR();
    buildTrack();
  }

  function buildQR() {
    xs = [];
    var mid = (QR_N - 1) / 2, far = Math.hypot(mid, mid), maxD = 0;
    for (var i = 0; i < QR.length; i++) {
      if (QR.charAt(i) !== '1') continue;
      var r = Math.floor(i / QR_N), c = i % QR_N;
      var d = r + c + Math.random() * 3;
      if (d > maxD) maxD = d;
      xs.push({
        x: qx0 + c * cell, y: qx0 + r * cell, d: d,
        u: Math.hypot(r - mid, c - mid) / far
      });
    }
    xs.forEach(function (s) { s.d /= maxD; });
  }

  // Running stitch path: every stroke in order, with the needle's jumps
  // between strokes counted at 30% so it hurries under the cloth.
  function buildTrack() {
    track = [];
    var at = 0, last = null;
    function add(list, letter) {
      list.forEach(function (raw) {
        var pts = [], len = [0];
        for (var i = 0; i < raw.length; i += 2) pts.push([ox + raw[i] * k, oy + raw[i + 1] * k]);
        for (var j = 1; j < pts.length; j++) {
          len.push(len[j - 1] + Math.hypot(pts[j][0] - pts[j - 1][0], pts[j][1] - pts[j - 1][1]));
        }
        if (last) at += 0.3 * Math.hypot(pts[0][0] - last[0], pts[0][1] - last[1]);
        track.push({ pts: pts, len: len, total: len[len.length - 1], start: at, letter: letter });
        at += len[len.length - 1];
        last = pts[pts.length - 1];
      });
    }
    add(MARK, false);
    add(LETTERS, true);
    sewLen = at;
  }

  // point + direction at distance d along one stroke
  function at(s, d) {
    var len = s.len, pts = s.pts, i = 1;
    while (i < len.length - 1 && len[i] < d) i++;
    var a = pts[i - 1], b = pts[i], seg = (len[i] - len[i - 1]) || 1;
    var t = Math.max(0, Math.min(1, (d - len[i - 1]) / seg));
    return { x: a[0] + (b[0] - a[0]) * t, y: a[1] + (b[1] - a[1]) * t,
             dx: (b[0] - a[0]) / seg, dy: (b[1] - a[1]) / seg, i: i };
  }

  /* ---------- drawing ---------- */
  function line(x1, y1, x2, y2) { ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke(); }

  // one cross stitch, p 0..1: first leg "/" then "\"
  function cross(s, p) {
    if (p <= 0) return;
    var m = cell * 0.17, x1 = s.x + m, y1 = s.y + m, x2 = s.x + cell - m, y2 = s.y + cell - m;
    var a = Math.min(1, p * 2), b = Math.max(0, p * 2 - 1);
    var w = cell * 0.27;
    [[x1, y2, x1 + (x2 - x1) * a, y2 - (y2 - y1) * a, a],
     [x1, y1, x1 + (x2 - x1) * b, y1 + (y2 - y1) * b, b]].forEach(function (L) {
      if (L[4] <= 0) return;
      ctx.lineWidth = w; ctx.strokeStyle = C.shade; line(L[0] + 0.6, L[1] + 0.8, L[2] + 0.6, L[3] + 0.8);
      ctx.strokeStyle = C.ink; line(L[0], L[1], L[2], L[3]);
      ctx.lineWidth = w * 0.3; ctx.strokeStyle = C.shine; line(L[0] - w * 0.12, L[1] - w * 0.12, L[2] - w * 0.12, L[3] - w * 0.12);
    });
  }

  function strokePart(s, d) {
    ctx.beginPath();
    ctx.moveTo(s.pts[0][0], s.pts[0][1]);
    var end = d >= s.total ? null : at(s, d);
    var n = end ? end.i : s.pts.length;
    for (var i = 1; i < n; i++) ctx.lineTo(s.pts[i][0], s.pts[i][1]);
    if (end) ctx.lineTo(end.x, end.y);
    ctx.stroke();
  }

  function drawLogo(L, withLetters) {
    var w = Math.max(2.2, size * 0.011);
    var dash = [w * 2.1, w * 1.25];
    ctx.setLineDash(dash);
    var passes = [
      [C.shade, w, 0.7, 0.9],
      [C.sage, w, 0, 0],
      [C.shine, w * 0.32, -w * 0.15, -w * 0.15]
    ];
    passes.forEach(function (P) {
      ctx.strokeStyle = P[0]; ctx.lineWidth = P[1];
      ctx.save(); ctx.translate(P[2], P[3]);
      track.forEach(function (s) {
        if (s.letter && !withLetters) return;
        var d = L - s.start;
        if (d > 0) strokePart(s, Math.min(d, s.total));
      });
      ctx.restore();
    });
    ctx.setLineDash([]);
  }

  // the needle at the tip, pointing the way it travels; dimmer while it is
  // "under" the cloth (in a gap of the running stitch)
  function drawNeedle(L) {
    var s = null;
    for (var i = 0; i < track.length; i++) if (L >= track[i].start) s = track[i];
    if (!s) s = track[0];
    var d = Math.min(Math.max(L - s.start, 0), s.total), p = at(s, d);
    var len = size * 0.14, w = Math.max(1.6, size * 0.007);
    var bx = p.x - p.dx * len, by = p.y - p.dy * len;
    var period = Math.max(2.2, size * 0.011) * 3.35;
    var under = (d % period) / period > 0.63;
    ctx.globalAlpha = under ? 0.55 : 1;
    // thread out of the eye
    ctx.strokeStyle = C.sage; ctx.lineWidth = w * 0.7;
    ctx.beginPath(); ctx.moveTo(bx, by);
    ctx.quadraticCurveTo(bx - p.dx * len * 0.35 + p.dy * len * 0.3, by - p.dy * len * 0.35 - p.dx * len * 0.3,
                         bx - p.dx * len * 0.2 + p.dy * len * 0.55, by - p.dy * len * 0.2 - p.dx * len * 0.55);
    ctx.stroke();
    ctx.lineWidth = w; ctx.strokeStyle = 'rgba(0,0,0,0.18)'; line(bx + 1, by + 1.5, p.x + 1, p.y + 1.5);
    ctx.strokeStyle = C.steel; line(bx, by, p.x, p.y);
    ctx.lineWidth = w * 0.35; ctx.strokeStyle = C.steelHi;
    line(bx + p.dx * len * 0.22, by + p.dy * len * 0.22, p.x - p.dx * len * 0.1, p.y - p.dy * len * 0.1);
    // eye
    ctx.fillStyle = '#F7F1E8';
    ctx.beginPath();
    ctx.ellipse(bx + p.dx * len * 0.09, by + p.dy * len * 0.09, w * 0.9, w * 0.28, Math.atan2(p.dy, p.dx), 0, 6.3);
    ctx.fill();
    ctx.globalAlpha = 1;
  }

  function ease(t) { return t < 0 ? 0 : t > 1 ? 1 : 0.35 * t + 0.65 * t * t * (3 - 2 * t); }

  function frame(t) {
    ctx.clearRect(0, 0, size, size);
    if (mode === 'qr') {
      xs.forEach(function (s) {
        var p = (t - T.qr0 - s.d * T.qrSpread) / T.x;
        var u = (t - T.un0 - s.u * T.unSpread) / T.un;
        cross(s, Math.max(0, Math.min(1, p) - Math.max(0, Math.min(1, u))));
      });
    }
    var L = sewLen * ease((t - T.sew0) / T.sew);
    if (L > 0) drawLogo(L, true);
    if (t >= T.sew0 - 0.15 && L < sewLen) drawNeedle(L);
  }

  /* ---------- run ---------- */
  var t0 = null, done = false, raf = 0, tagged = false;

  function tick(now) {
    if (done) return;
    if (t0 == null) t0 = now;
    var t = (now - t0) / 1000;
    frame(t);
    if (!tagged && t >= T.tag) { tagged = true; root.classList.add('is-tag'); }
    if (t >= T.fly) return finish(false);
    raf = requestAnimationFrame(tick);
  }

  function finish(skipped) {
    if (done) return;
    done = true;
    cancelAnimationFrame(raf);
    root.classList.add('is-tag');
    // last frame: the mark alone, no needle, no letters (the header logo has none)
    ctx.clearRect(0, 0, size, size);
    drawLogo(sewLen, false);

    var img = document.querySelector('.nav-brand img');
    var r = img && img.getBoundingClientRect();
    var c = canvas.getBoundingClientRect();
    var ok = r && r.width > 0 && r.bottom > 0 && r.top < window.innerHeight;
    var dur = skipped ? 0.6 : FLY;

    root.style.setProperty('--out', dur + 's');
    root.classList.add('is-out');
    if (ok) {
      // lift the canvas out of the overlay so the overlay can fade without it
      canvas.style.position = 'fixed';
      canvas.style.left = c.left + 'px';
      canvas.style.top = c.top + 'px';
      document.body.appendChild(canvas);
      var mw = (MARK_BOX[2] - MARK_BOX[0]) * k, mh = (MARK_BOX[3] - MARK_BOX[1]) * k;
      var mx = ox + (MARK_BOX[0] + MARK_BOX[2]) / 2 * k, my = oy + (MARK_BOX[1] + MARK_BOX[3]) / 2 * k;
      var s = Math.min(r.width / mw, r.height / mh);
      var dx = r.left + r.width / 2 - c.left - mx * s;
      var dy = r.top + r.height / 2 - c.top - my * s;
      canvas.style.transformOrigin = '0 0';
      canvas.style.transition = 'transform ' + dur + 's cubic-bezier(.65,0,.25,1), opacity ' + (dur * 0.35) + 's ' + (dur * 0.7) + 's';
      canvas.getBoundingClientRect();
      canvas.style.transform = 'translate(' + dx + 'px,' + dy + 'px) scale(' + s + ')';
      canvas.style.opacity = '0';
    }
    setTimeout(function () { html.classList.add('intro-nav'); }, dur * 700);
    setTimeout(end, dur * 1000 + 60);
  }

  function end() {
    root.remove();
    canvas.remove();
    html.classList.remove('gem-intro', 'gem-intro-live', 'intro-nav');
    html.removeAttribute('data-intro');
    html.classList.add('intro-done');
    document.removeEventListener('keydown', onKey);
    try {
      localStorage.setItem('gem-intro', '1');
      sessionStorage.setItem('gem-intro-s', '1');
    } catch (e) { /* private mode */ }
  }

  function onKey(e) { if (e.key === 'Escape' || e.key === 'Enter' || e.key === ' ') { e.preventDefault(); finish(true); } }

  root.addEventListener('click', function () { finish(true); });
  document.addEventListener('keydown', onKey);

  function start() {
    layout();
    raf = requestAnimationFrame(tick);
  }
  // wait for Dancing Script so the tagline is not drawn in a fallback first
  if (document.fonts && document.fonts.load) {
    var go = false, kick = function () { if (!go) { go = true; start(); } };
    document.fonts.load('600 1em "Dancing Script"').then(kick, kick);
    setTimeout(kick, 600);
  } else {
    start();
  }
})();
