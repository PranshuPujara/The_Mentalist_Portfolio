/* ================================================================ the walk-in: camera, beats, controls, match cut into the hero */
(() => {
  'use strict';
  const root = document.documentElement;
  if (!root.classList.contains('has-tour')) return;
  const $ = (s, r = document) => r.querySelector(s);
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  const eio = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const eout = t => 1 - Math.pow(1 - t, 3);

  try {
    if (!(window.CSS && CSS.supports('transform-style', 'preserve-3d'))) throw new Error('no 3d');
    init();
  } catch (err) {
    console.error('walk-in disabled:', err);
    root.classList.remove('has-tour', 'tour-on');
  }

  /* ================================================================ the sound of the room
     One recording, in a loop: rain and thunder (src/rain-thunder.mp3, copied next to index.html and fetched the first time sound is turned on).
     Nothing else is played or synthesised. Two things are done to the recording so that it behaves as a bed:
     - it is looped without a seam: each pass plays from just after its start to just before its end, and the next pass is faded in over the last 3 s of the one before;
     - it fades out as the page takes the frame, so the case file itself is quiet.
     It starts only when the visitor asks for it (the Sound button, Walk in or M); the choice is remembered; it is muted while the tab is hidden.
     createRoomSound(ctx?, bed?) returns null where Web Audio is missing. `ctx` lets a test render the same graph offline (`bed` is then the decoded recording). */
  function createRoomSound(ctxIn, bedIn) {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!ctxIn && !AC) return null;
    const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
    const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
    const LEVEL = .3;                                      // the recording is mastered loud (about -19 dBFS); this brings it to a bed under the picture
    const IN = .3, OUT = .6, X = 3;                        // loop from 0.3 s to 0.6 s before the end (the file starts and ends in silence), crossfading over 3 s
    let ctx = ctxIn || null, ready = false, on = false, hidden = false, buf = bedIn || null, loading = null;
    let master, fade, nextAt = 0, voices = [], timer = 0, end = 1;

    async function load() {
      if (buf) return buf;
      if (!loading) loading = (async () => {
        let url = 'rain-thunder.mp3'; try { url = JSON.parse(document.getElementById('cfg').textContent).ambienceUrl || url; } catch (_) { }
        const res = await fetch(url);                      // fetched once, only now: a visitor who never turns sound on never downloads it
        if (!res.ok) throw new Error('sound ' + res.status);
        buf = await ctx.decodeAudioData(await res.arrayBuffer());
        return buf;
      })().catch(() => null);
      return loading;
    }
    function build() {
      master = ctx.createGain(); master.gain.value = 0;
      fade = ctx.createGain(); fade.gain.value = end;      // not 1: the page may already be past the film when the sound is first built
      master.connect(fade); fade.connect(ctx.destination);
      ready = true;
    }
    function pass(t, first) {                              // one pass of the recording, faded in over the end of the one before it
      const d = buf.duration - IN - OUT, s = ctx.createBufferSource(), g = ctx.createGain();
      s.buffer = buf; s.connect(g); g.connect(master);
      const x = first ? .8 : X, up = new Float32Array(32), down = new Float32Array(32);
      for (let i = 0; i < 32; i++) { up[i] = Math.sin(i / 31 * Math.PI / 2); down[i] = Math.cos(i / 31 * Math.PI / 2); }   // equal-power: the two passes are not the same sound
      g.gain.setValueCurveAtTime(up, t, x); g.gain.setValueCurveAtTime(down, t + d - X, X);
      s.start(t, IN, d); const v = { s, g }; voices.push(v);
      s.onended = () => { voices = voices.filter(o => o !== v); };
    }
    function run() {                                       // lay down the next pass a little before it is due
      if (!buf || !on) return;
      const d = buf.duration - IN - OUT, now = ctx.currentTime;
      if (!nextAt) { nextAt = now + .05; pass(nextAt, true); nextAt += d - X; }
      while (nextAt < now + 4) { pass(nextAt, false); nextAt += d - X; }
    }
    function kill(now) {
      for (const v of voices) { try { v.g.gain.cancelScheduledValues(now); v.g.gain.setTargetAtTime(0, now, .1); v.s.stop(now + .6); } catch (_) { } }
      voices = []; nextAt = 0;
    }
    const level = () => { if (ready) master.gain.setTargetAtTime(on && !hidden ? LEVEL : 0, ctx.currentTime, .4); };

    return {
      get running() { return on; },
      async start() {
        if (!ctx) ctx = new AC({ latencyHint: 'playback' });
        if (!ready) build();
        if (!ctxIn) { try { await ctx.resume(); } catch (_) { } }
        on = true; level();
        if (!(await load())) { on = false; level(); return; }    // no recording (offline, blocked): the button then says Sound off rather than pretending
        if (!on) return;                                         // turned off again while it was loading
        run(); clearInterval(timer); if (!ctxIn) timer = setInterval(run, 500);
      },
      stop() {
        on = false; clearInterval(timer);
        if (ready) { level(); kill(ctx.currentTime); setTimeout(() => { if (!on && ctx.state === 'running') ctx.suspend().catch(() => { }); }, 900); }
      },
      schedule: run,
      at(p) { end = 1 - sstep(.9, .985, p); if (ready) fade.gain.setTargetAtTime(end, ctx.currentTime, .25); },
      hide(h) {
        hidden = h; level();
        if (!ready || !on) return;
        if (h) setTimeout(() => { if (hidden && on) ctx.suspend().catch(() => { }); }, 600); else ctx.resume().catch(() => { });
      },
    };
  }

  function init() {
    const sec = $('#tour'), stage = $('#stage'), vp = $('#vp'), world = $('#world');
    const rigs = [...stage.querySelectorAll('.rig')], worlds = [...stage.querySelectorAll('.world')];
    const hero = $('.hero'), heroInner = $('#heroInner'), sheet = $('.sheet');
    const bloom = $('#bloom'), title = $('#title'), tc = $('#tc'), subEls = [...stage.querySelectorAll('.sl')];
    const walkBtn = $('#walk'), skipBtn = $('#skip'), pauseBtn = $('#pause');
    let snd = null;   // the room's sound (see createRoomSound); it is told where the camera is at the end of every render
    /* "Start over" reloads the page. The flag that says so is kept in two places (sessionStorage is not always available inside an embedded frame; the history entry's state is), and
       until the first frame has been shown the page is held at the very top: leftover scroll momentum from the walk, or a scroll position the browser restores late, must not be
       able to carry the new walk past the title. */
    let boot = false, bootY = 0;   // while booting (or re-entering the film) the page is held at bootY
    try {
      let flag = false;
      try { flag = !!sessionStorage.getItem('pj-restart'); sessionStorage.removeItem('pj-restart'); } catch (_) { }
      try { if (history.state && history.state.pjRestart) { flag = true; history.replaceState(null, ''); } } catch (_) { }
      if (flag) {
        boot = true; history.scrollRestoration = 'manual'; scrollTo({ top: 0, behavior: 'instant' });
        addEventListener('load', () => { scrollTo({ top: 0, behavior: 'instant' }); }, { once: true });
        setTimeout(() => { boot = false; try { history.scrollRestoration = 'auto'; } catch (_) { } }, 9000);   // never held for good
      }
    } catch (_) { }
    const leaf = $('#leaf'), shades = [...$('#leaf').querySelectorAll('.shade')], leafb = $('#leafb'), wallEls = [...stage.querySelectorAll('.pl-door,.pl-dwfx,.pl-corr')], slabs = [...stage.querySelectorAll('.slab')].map(el => ({ el, z0: +el.dataset.z0, k: el.dataset.k || '', vis: true })), reveal = [...world.querySelectorAll('.pl-jb')], board = $('#board'), paper = $('#subj-paper');

    /* ---------- the set: everything that has a depth and should fade as the lens passes it ---------- */
    const bbs = [...world.querySelectorAll('.bb,.mote')].map(el => {
      const m = /translate3d\(\s*(-?[\d.]+)px/.exec(el.style.transform || ''), w = parseFloat(el.style.width);
      return { el, z: +el.dataset.z, zf: +el.dataset.zf, mul: 1, o: -1, id: el.id, mote: !el.classList.contains('bb'), x0: m && w ? +m[1] : NaN, x1: m && w ? +m[1] + w : NaN };
    });
    /* GPU memory is what this scene runs out of, and a Retina screen rasters every layer at 2x2. The cut-outs are never shown larger than about
       0.8x of their authored size, so on dense screens draw them at 3/4 size and let the compositor scale them up: same picture, 45% fewer pixels. */
    const dpr = window.devicePixelRatio || 1, mem = navigator.deviceMemory || 8;
    /* "Lite" is the lightest drawing there is. Add ?lite to the address to see the film drawn that way (to compare the two on one machine, or to find out whether a drawing fault
       comes from the graphics card running short of memory). */
    let lite = false;
    try { lite = /[?&]lite\b/.test(location.search); } catch (_) { }
    const tier = lite ? 2 : dpr >= 1.75 ? (mem <= 4 ? 2 : 1) : dpr >= 1.4 || mem <= 4 ? 1 : 0;        // 0: full, 1: light, 2: lighter
    const LO = [1, 1.35, 1.6][tier];
    // Soft planes are drawn smaller and scaled up; how much smaller depends on the screen's density and memory. Sizes are whole pixels (fractional
    // layer sizes make Chrome drop tiles), the scale carries the remainder.
    const LOF = window.PJ_LOF || (lite ? 2.2 : [1, 1.4, 1.8][tier]);
    if (LOF !== 1) for (const e of stage.querySelectorAll('.slab[data-lo]')) {
      const lo = +e.dataset.lo * (e.dataset.fx === '1' ? 1 : LOF), cw = +e.dataset.cw, ch = +e.dataset.ch, W = Math.ceil(cw / lo), H = Math.ceil(ch / lo);
      e.style.width = W + 'px'; e.style.height = H + 'px';
      const sx = cw / W, sy = ch / H;
      e.style.transform = e.dataset.tf + ' scale(' + sx.toFixed(5) + ',' + sy.toFixed(5) + ')';
      e.firstElementChild.style.transform = 'scale(' + (1 / sx).toFixed(5) + ',' + (1 / sy).toFixed(5) + ')';
    }
    if (LO > 1) for (const b of bbs) {
      const el = b.el; if (!el.classList.contains('bb')) continue;
      const w = parseFloat(el.style.width), h = parseFloat(el.style.height), inner = document.createElement('div');
      inner.className = 'lo'; inner.style.cssText = `width:${w}px;height:${h}px;transform:scale(${(1 / LO).toFixed(4)})`;
      while (el.firstChild) inner.appendChild(el.firstChild);
      el.appendChild(inner);
      el.style.width = (w / LO).toFixed(1) + 'px'; el.style.height = (h / LO).toFixed(1) + 'px';
      el.style.transform += ` scale(${LO})`; b.lo = LO;
    }
    const byId = id => bbs.find(b => b.id === id);


    /* ---------- the card on the board is the hero's sheet in miniature: redraw it from the live hero so the cut lands at any size ---------- */
    const g$ = id => document.getElementById(id);
    const cardParts = {
      sh: g$('sj-sh'), paper: paper, inn: g$('sj-in'), clip: g$('sj-clip'), t1: g$('sj-t1'), t2: g$('sj-t2'), ru1: g$('sj-ru1'), ru2: g$('sj-ru2'),
      b: ['sj-b1', 'sj-b2', 'sj-b3', 'sj-b4'].map(g$), dash: g$('sj-dash'), st: g$('sj-st'), sto: g$('sj-st-o'), sti: g$('sj-st-i'), sta: g$('sj-st-a'), stb: g$('sj-st-b')
    };
    const num = v => (+v).toFixed(2);
    function off(el) {                       // position inside the sheet, in the sheet's own pixels (transform-free)
      let x = 0, y = 0;
      for (let n = el; n && n !== sheet; n = n.offsetParent) {
        x += n.offsetLeft; y += n.offsetTop;
        const o = n.offsetParent;
        if (o && o !== sheet) { x += o.clientLeft; y += o.clientTop; }
      }
      return { x, y, w: el.offsetWidth, h: el.offsetHeight };
    }
    function fitCard() {
      if (!paper || !sheet.offsetWidth) return;
      const W = sheet.offsetWidth, H = sheet.offsetHeight, f = 330 / W, h = H * f, y0 = 380 - h / 2, q = s => sheet.querySelector(s);
      const A = (el, o) => { for (const k in o) el.setAttribute(k, typeof o[k] === 'number' ? num(o[k]) : o[k]); };
      A(cardParts.paper, { y: y0, height: h }); A(cardParts.sh, { y: y0 + 10, height: h });
      cardParts.inn.setAttribute('transform', `translate(435 ${num(y0)}) scale(${f.toFixed(5)})`);
      const cs = e => getComputedStyle(e);
      // the paper clip
      const cl = q('.clip'), ccs = cs(cl), cw = parseFloat(ccs.width) || 26, chh = parseFloat(ccs.height) || 64, cl0 = parseFloat(ccs.left) || 52, ct0 = parseFloat(ccs.top) || -18;
      const k = Math.min(cw / 36, chh / 76);
      cardParts.clip.setAttribute('transform', `translate(${num(cl0 + cw / 2)} ${num(ct0 + chh / 2)}) rotate(4) translate(${num(-cw / 2)} ${num(-chh / 2)}) translate(${num((cw - 36 * k) / 2)} ${num((chh - 76 * k) / 2)}) scale(${k.toFixed(4)}) translate(6 4)`);
      // typed lines: baseline sits a third of an em below the line's middle
      const line = (el, t) => { const o = off(el), fs = parseFloat(cs(el).fontSize), lh = parseFloat(cs(el).lineHeight) || fs * 1.35; A(t, { x: o.x, y: o.y + lh / 2 + fs * .34, 'font-size': fs }); };
      line(q('.typed'), cardParts.t1); line(q('.typed--sub'), cardParts.t2);
      const ru = off(q('.rule2'));
      cardParts.ru1.setAttribute('d', `M${num(ru.x)} ${num(ru.y + .75)}H${num(ru.x + ru.w)}`); cardParts.ru2.setAttribute('d', `M${num(ru.x)} ${num(ru.y + 4.65)}H${num(ru.x + ru.w)}`);
      // the redaction bars overhang their text by .04em / .05em, exactly like the hero's
      [q('.r1'), q('.r2'), q('.r3'), q('.r4')].forEach((el, i) => {
        const o = off(el), fs = parseFloat(cs(el).fontSize), dx = fs * .05, dy = fs * .04;
        A(cardParts.b[i], { x: o.x - dx, y: o.y - dy, width: o.w + 2 * dx, height: o.h + 2 * dy });
      });
      const d = off(q('.dash')); A(cardParts.dash, { x: d.x, y: d.y, width: d.w, height: d.h });
      // the stamp
      const st = q('.stamp'), so = off(st), scs = cs(st), sfs = parseFloat(scs.fontSize), slh = parseFloat(scs.lineHeight) || sfs * 1.12;
      const bw = parseFloat(scs.borderTopWidth) || 3, pt = parseFloat(scs.paddingTop) || 9;
      cardParts.st.setAttribute('transform', `translate(${num(so.x + so.w / 2)} ${num(so.y + so.h / 2)}) rotate(7)`);
      A(cardParts.sto, { x: -so.w / 2 + bw / 2, y: -so.h / 2 + bw / 2, width: so.w - bw, height: so.h - bw });
      A(cardParts.sti, { x: -so.w / 2 + bw + 4.5, y: -so.h / 2 + bw + 4.5, width: so.w - 2 * bw - 9, height: so.h - 2 * bw - 9 });
      const y1 = -so.h / 2 + bw + pt + slh / 2 + sfs * .34;
      A(cardParts.sta, { y: y1, 'font-size': sfs, 'letter-spacing': scs.letterSpacing }); A(cardParts.stb, { y: y1 + slh, 'font-size': sfs, 'letter-spacing': scs.letterSpacing });
    }

    /* ---------- layout ---------- */
    let K = 1, P = 900, HW = 720, HH = 450, camX = 0, camY = 0, camZ = 0, camYaw = 0, camPit = 0, portrait = false, top0 = 0, L = 1;
    const sheetC = { x: 0, y: 0, w: 1 };   // where the hero's sheet naturally sits in the viewport once the hero is pinned
    const seat = (byId('seat') || {}).el || { style: {} };
    function layout() {
      const vw = innerWidth, vh = stage.clientHeight || innerHeight;
      portrait = vw / vh < .9;
      K = Math.max(vw / 1440, vh / 900);
      P = portrait ? 700 : 900;
      seat.style.translate = portrait ? '-300px 0' : '';   // the view is narrow on a phone: the seated desk sits further into the wall so it never stands between her and the sleeper
      HW = vw / (2 * K); HH = vh / (2 * K);
      // reads first, writes after: none of these depend on the variables set below, and writing first would make every read force a fresh layout
      top0 = sec.getBoundingClientRect().top + scrollY;
      L = Math.max(1, sec.offsetHeight - stage.offsetHeight);
      const sl = sheet.offsetLeft, st = sheet.offsetTop, sw = sheet.offsetWidth, sh = sheet.offsetHeight, hl = heroInner.offsetLeft, ht = heroInner.offsetTop;
      sheetC.x = hl + sl + sw / 2;
      sheetC.y = ht + st + sh / 2;
      sheetC.w = Math.max(1, sw);
      vp.style.setProperty('--k', K.toFixed(4));
      vp.style.setProperty('--P', P + 'px');
      heroInner.style.setProperty('--so', `${sl + sw / 2}px ${st + sh / 2}px`);
      fitCard();
      rail();
    }

    /* ---------- the camera, on rails. [progress, z, x, y, yaw, pitch]; monotone splines so it never overshoots ---------- */
    const KF = [
      [0.00, 470, 0, 6, 0, 0],
      [0.07, 445, 0, 4, 0, 0],
      [0.13, 385, 0, 2, 0, 0],
      [0.19, 170, 0, -1, 0, 0],
      [0.24, -230, 0, -3, 0, 0],
      [0.285, -700, 0, -3, 0, 0],          // the eye crosses the door plane here, dead centre of the doorway
      [0.31, -790, -10, -3, -3, 0],        // the camera is the walking agent: she keeps walking straight up the aisle,
      [0.34, -890, -25, -2, -3.6, 0.4],
      [0.375, -1040, -60, -2, -6.5, 1.0],   // slows to a stop beside the couch and looks at the sleeper for his exchange,
      [0.415, -1085, -60, -2, -6.5, 1.0],  // she lingers, then eases away: speed and gaze return together, no snap
      [0.43, -1106, -59, -2, -6.2, 0.95],
      [0.445, -1171, -56, -2, -5.4, 0.8],
      [0.46, -1278, -48, -2, -4.3, 0.6],
      [0.47, -1374, -36, -2, -3.2, 0.3],
      [0.53, -2080, 50, -2, 3.4, 0],
      [0.57, -2550, -40, -3, -3, 0],
      [0.62, -3000, 0, -8, 0, 0],
      [0.72, -3330, 0, -16, 0, 0],
      [0.80, -3480, 0, -20, 0, 0],
      [0.90, -3730, 0, -20, 0, 0],
      [0.965, -4090, 0, -20, 0, 0],
      [1.00, -4200, 0, -20, 0, 0],
    ];
    function spline(xs, ys) {
      const n = xs.length, d = [], m = [];
      for (let i = 0; i < n - 1; i++) d[i] = (ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]);
      m[0] = d[0]; m[n - 1] = d[n - 2];
      for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
      for (let i = 0; i < n - 1; i++) {
        if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; }
        const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
        if (s > 9) { const t = 3 / Math.sqrt(s); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; }
      }
      return x => {
        if (x <= xs[0]) return ys[0];
        if (x >= xs[n - 1]) return ys[n - 1];
        let i = 0; while (x > xs[i + 1]) i++;
        const h = xs[i + 1] - xs[i], t = (x - xs[i]) / h, t2 = t * t, t3 = t2 * t;
        return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1];
      };
    }
    const xs = KF.map(k => k[0]);
    let fz = spline(xs, KF.map(k => k[1]));
    const fx = spline(xs, KF.map(k => k[2])), fy = spline(xs, KF.map(k => k[3]));
    // how deep the last dolly goes depends on the screen: stop where the card is ~1.34 sheets wide, which is where the hero's sheet can take over.
    // (1440x900 lands on the authored -4090; a phone stops well short instead of ending up inside the paper.)
    function rail() {
      const dEnd = 330 * K * P / (1.34 * sheetC.w), zEnd = Math.min(-3600, dEnd - P - 3488);
      const zs = KF.map(k => k[1]), m = zs.length;
      zs[m - 3] = lerp(zs[m - 4], zEnd, .407); zs[m - 2] = zEnd; zs[m - 1] = zEnd - 110;
      fz = spline(xs, zs);
    }
    const fyaw = spline(xs, KF.map(k => k[4])), fpit = spline(xs, KF.map(k => k[5]));

    const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
    function camera(p) {
      const hold = sstep(.37, .385, p) * (1 - sstep(.415, .44, p));        // she stands still at the couch: no footfall sway
      const walk = sstep(.21, .27, p) * (1 - sstep(.74, .8, p)) * (1 - hold);
      const z = fz(p);
      const couch = sstep(.33, .375, p) * (1 - sstep(.43, .52, p));   // 1 while she stands in front of the sleeper; on a phone the view is narrow, so it centres on him exactly
      // before anything happens the camera is a person standing in a corridor, not a tripod
      const T = performance.now() / 1000, id = reduceMotion ? 0 : 1 - sstep(0, .05, p);
      const x = (portrait ? lerp(fx(p) * 2, -440, couch) : fx(p)) + Math.sin(p * 83) * 3 * walk + Math.sin(T * .55) * 5 * id;
      const y = fy(p) + Math.sin(p * 170) * 2.4 * walk + Math.sin(T * .8 + 1) * 2.6 * id;
      const yaw = fyaw(p) * (portrait ? lerp(1.4, .3, couch) : 1) + Math.sin(p * 61) * .16 * walk + Math.sin(T * .4 + 2) * .14 * id;
      camX = x; camY = y; camZ = z; camYaw = yaw; camPit = fpit(p);
      const rt = `rotateX(${fpit(p).toFixed(3)}deg) rotateY(${yaw.toFixed(3)}deg)`;
      const wt = `translate3d(${(-x).toFixed(2)}px,${(-y).toFixed(2)}px,${(-z).toFixed(2)}px)`;
      for (const r of rigs) r.style.transform = rt;
      for (const w of worlds) w.style.transform = wt;
      return z;
    }

    /* ---------- depth: fade what the lens is about to pass, haze what is far ---------- */
    function cull(cz) {
      const sc = P / 900, R = Math.PI / 180;
      // walking back out, everything that was switched off behind the camera is switched on again a little sooner than it was switched off on the way in,
      // so the browser has a few more frames to draw it before it can be seen (the way in is unchanged); no change of direction flips anything by itself
      if (Math.abs(cz - lastCz) > .01) { rev = cz > lastCz; lastCz = cz; }
      // how wide the view is at depth: a cut-out is only allowed to fade once its near edge has left the frame (a person never turns see-through while she can still be seen)
      const tw = Math.tan(Math.atan(HW * 1.06 / P) + Math.abs(camYaw) * R), th = Math.tan(Math.atan(HH * 1.06 / P) + Math.abs(camPit) * R);
      for (const b of bbs) {
        const rel = b.z - cz;
        let zf = b.zf * sc, span = 90 * sc;
        if (b.x1 === b.x1) {                                     // known width: find the depth at which its inner edge leaves the frame
          const d0 = b.x0 - camX, d1 = b.x1 - camX, din = d0 > 0 ? d0 : d1 < 0 ? -d1 : 0;
          const exit = clamp(P - din / tw, 150 * sc, 780 * sc);
          if (exit > zf - span) { zf = exit + 50 * sc; span = 50 * sc; }
        }
        let o = (1 - sstep(zf - span, zf, rel)) * b.mul;
        if (o > 0 && b.mote) o *= clamp(1.1 - (-rel) / 9000, .5, 1);   // only the dust thins with distance; people and furniture stay solid
        if (Math.abs(o - b.o) > .008) {
          if (b.o < .02 && o >= .02 && b.o >= 0) shown(90, .55);        // a cut-out comes back from behind the lens: it needs a moment to be drawn
          b.o = o;
          b.el.style.opacity = o.toFixed(2);
          b.el.style.visibility = o < .02 ? 'hidden' : 'visible';
        }
        // SVG-internal animations repaint their whole billboard every frame: only let the ones near the lens move
        const awake = b.o >= .02 && rel > -2400;
        if (awake !== b.aw) { b.aw = awake; b.el.classList.toggle('still', !awake); }
      }
      // The wall is honest: it stays solid and in place until the doorway has grown past the edges of the frame, and only then is it
      // dropped (it cannot be seen at that point). No dissolve, nothing passes through anything.
      const d = cz + P - 200, side = (124 - Math.abs(camX)) * P / (HW * 1.06), top = (100 + camY) * P / (HH * 1.06);
      const wallOff = d < Math.max(0, Math.min(side, top));
      if (wallOff !== wallHidden) {
        wallHidden = wallOff;
        if (!wallOff) shown(300, .3);
        for (const e of wallEls) e.style.visibility = wallOff ? 'hidden' : 'visible';
      }
      // A slab of floor, ceiling or wall is drawn only while some part of it can actually reach the frame. Floor and walls run along the line of sight,
      // so near the lens they are seen at a grazing angle and, past it, they are behind the camera: a layer that crosses the eye plane is projected badly
      // and the compositor can drop tiles of it. Slabs are shorter than the nearest distance at which a surface can enter the frame, so no drawn slab
      // ever crosses the eye plane. (.8 keeps a margin so a slab is already rastered when its first sliver slides into the frame.)
      const eyeZ = cz + P;
      const dmin = { l: (900 + camX) / tw, r: (900 - camX) / tw, f: (300 - camY) / th, c: (420 + camY) / th };
      for (const sb of slabs) {
        const v = eyeZ - sb.z0 > (dmin[sb.k] || 0) * .8;
        if (v !== sb.vis) { sb.vis = v; if (v) shown(260, .35); sb.el.style.visibility = v ? 'visible' : 'hidden'; }
      }
      const behind = cz < (rev ? -1950 : -1500);
      if (behind !== doorGone) { doorGone = behind; if (!behind) shown(300, .3); for (const e of [leaf, leafb, ...reveal]) e.style.visibility = behind ? 'hidden' : 'visible'; }
    }
    let wallHidden = false, doorGone = false, rev = false, lastCz = 0, heroRate = 1, heroFin = false;
    // A render budget for walking back: whenever something big comes back into the scene the camera is slowed (to a fraction of VBACK) for a moment,
    // so the browser can draw it before it is seen. The slower the thing is to draw (walls, floors, the doorway), the longer and harder the brake.
    let slowUntil = 0, slowK = 1;
    function shown(ms, k) {
      if (!rev) return;
      const t = performance.now();
      if (t > slowUntil) slowK = 1;
      slowK = Math.min(slowK, k); slowUntil = Math.max(slowUntil, t + ms);
    }

    /* ---------- the beats: two voices, heard from the aisle ---------- */
    const BEATS = [
      {{ BEATS }}
  ];
  let beatIdx = -2, l0 = false, l1 = false;
  function subtitles(p) {
    let bi = -1;
    for (let i = 0; i < BEATS.length; i++) if (p >= BEATS[i][0] && p < BEATS[i][1]) bi = i;
    if (bi !== beatIdx) {
      beatIdx = bi;
      subEls[0].classList.remove('on'); subEls[1].classList.remove('on');   // a new beat, or none: whatever was said is gone, in either direction
      l0 = l1 = false;
      if (bi >= 0) { subEls[0].textContent = BEATS[bi][2][0]; subEls[1].textContent = BEATS[bi][2][1]; }
    }
    let a0 = false, a1 = false;
    if (bi >= 0) { const [a, b] = BEATS[bi]; a0 = true; a1 = p > a + (b - a) * .34; }
    if (a0 !== l0) { subEls[0].classList.toggle('on', a0); l0 = a0; }
    if (a1 !== l1) { subEls[1].classList.toggle('on', a1); l1 = a1; }
  }

  /* ---------- everything that happens at a given moment ---------- */
  const spillEls = [...stage.querySelectorAll('.spill,.dw-wash')].map(e => (e.dataset.k = e.classList.contains('dw-wash') ? .9 : 1, e)), hudEls = [...stage.querySelectorAll('.hud,.subs')];
  const cup2 = document.getElementById('cup2');
  let lastCup = '', lastSec = -1, gone = false, lastSp = '', lastHf = '', lastSh = '';
  function render(p) {
    pin();
    const cz = camera(p);
    cull(cz);
    // the door
    const open = eio(clamp((p - .06) / .11));
    const la = (open * 94).toFixed(2);
    leaf.style.transform = `translate3d(-120px,-100px,188px) rotateY(${la}deg)`;
    leafb.style.transform = `translate3d(-120px,-100px,188px) rotateY(${la}deg) translate3d(240px,0,0) rotateY(180deg)`;
    const sp = (.25 + open * .75).toFixed(2);
    if (sp !== lastSp) { lastSp = sp; for (const e of spillEls) e.style.opacity = (e.dataset.k * sp).toFixed(3); }
    leaf.classList.toggle('still', open > .98);
    // the two figures behind the frosted glass are only seen while the door is shut; once it swings open the glass is just glass
    const sh = (1 - sstep(.08, .5, open)).toFixed(2);
    if (sh !== lastSh) { lastSh = sh; for (const e of shades) e.style.opacity = sh; }
    bloom.style.opacity = (Math.sin(clamp((p - .05) / .2) * Math.PI) * .6).toFixed(3);
    // the board draws its threads as we arrive; the name is still redacted until the cut
    board.style.setProperty('--k', clamp((p - .6) / .2).toFixed(3));
    // framing
    const to = 1 - sstep(0, .045, p);
    title.style.setProperty('--to', to.toFixed(3));
    title.classList.toggle('live', to > .5);
    title.inert = to < .2;
    subtitles(p);
    // the second cup: she sets it down beside the pot as she arrives at the couch, and it stays
    const cu = sstep(.355, .4, p).toFixed(2);
    if (cu !== lastCup && cup2) { lastCup = cu; cup2.style.opacity = cu; cup2.style.transform = `translateY(${((cu - 1) * 18).toFixed(1)}px)`; }
    const s = Math.round(p * 40);
    if (s !== lastSec) { lastSec = s; tc.textContent = '03:38:' + String(s).padStart(2, '0'); }
    // the match cut: we push into the card until the paper fills the lens, and the hero's sheet is already there
    const ho = sstep(.955, .972, p);
    hero.style.setProperty('--ho', ho.toFixed(3));
    hero.dataset.hid = ho < .02 ? '1' : '0';
    const hf = (1 - sstep(.93, .955, p)).toFixed(3);   // the film's own controls leave before the page takes the frame, in either direction
    if (hf !== lastHf) { lastHf = hf; for (const e of hudEls) e.style.opacity = hf; }
    stage.dataset.hand = p > .95 ? '1' : '0';
    hero.inert = ho < .5;
    {
      // measure the card as the lens sees it, then put the hero's sheet on top of it; once the page owns the frame, let go of the lens
      const e = eout(clamp((p - .972) / .028));
      let sc = 1, tx = 0, ty = 0;
      if (p > .93 && paper) {
        const r = paper.getBoundingClientRect();
        if (r.width > 1) {
          const a = Math.PI / 180, c = Math.cos(a), sn = Math.sin(a);               // the card is tilted 1deg: undo the box it inflates
          const w = (r.width * c - r.height * sn) / (c * c - sn * sn);
          sc = lerp(w / sheetC.w, 1, e);
          tx = lerp(r.left + r.width / 2 - sheetC.x, 0, e);
          ty = lerp(r.top + r.height / 2 - sheetC.y, 0, e);
        }
      }
      heroInner.style.setProperty('--ss', sc.toFixed(4));
      heroInner.style.setProperty('--sx', tx.toFixed(1) + 'px');
      heroInner.style.setProperty('--sy', ty.toFixed(1) + 'px');
    }
    // the hero's entrance plays once per approach: it starts when the page owns the frame, and is rewound (unseen, hero fully faded) when we back out through the film
    const goNow = hero.classList.contains('go');
    if (p >= .972 && !goNow) hero.classList.add('go');
    else if (p < .958 && goNow) {
      hero.classList.remove('go'); heroRate = 1; heroFin = false;
      for (const a of hero.getAnimations({ subtree: true })) { try { a.currentTime = 0; } catch (_) { } }
    }
    root.classList.toggle('tour-on', p < .95);
    if (snd) snd.at(p);
    boardState(p);
  }

  /* ---------- scroll drives time; a little inertia so it feels filmed, not scrubbed ---------- */
  /* The scroll-to-film mapping. The approach to the gate covers little ground per unit of progress (the camera moves 85 of ~4700 units in the first 13%), so at an even
     pace it crawls. Here that stretch takes about 42% of the scrolling it would take at an even pace (the film runs 2.4 times as fast through it), easing into the normal
     pace by the door; everything after it keeps the pace it had. toP turns a scroll fraction into film progress, toT does the reverse. The Walk in button moves through
     scroll fractions at a steady rate, so it gets the same speed-up. */
  /* The stretch from the thread wall to the board (p about .62 to .93) covers 4 to 5 times less ground per unit of progress than the rest of the walk (the camera drifts about 400
     of ~4700 units in it), so at an even pace it felt like wading. boardBoost makes the film run up to 1.8 times as fast through it, easing in and out so there is no step in the
     pace. It is cheap to draw (the camera barely moves, nothing new comes into view), so the camera's speed limit is raised by the same factor there. */
  const boardBoost = p => 1 + .8 * sstep(.6, .7, p) * (1 - sstep(.9, .95, p));
  const autoRate = p => (1 + 1.4 * (1 - sstep(.17, .27, p))) * boardBoost(p);
  const AW = [0]; for (let i = 1; i <= 400; i++) AW[i] = AW[i - 1] + 1 / 400 / autoRate((i - .5) / 400);
  const awOf = p => { const x = clamp(p) * 400, i = Math.min(399, Math.floor(x)); return AW[i] + (AW[i + 1] - AW[i]) * (x - i); };
  const awInv = w => { let lo = 0, hi = 1; for (let n = 0; n < 24; n++) { const m = (lo + hi) / 2; if (awOf(m) < w) lo = m; else hi = m; } return (lo + hi) / 2; };
  const toT = p => awOf(p) / AW[400], toP = t => t <= 0 ? 0 : t >= 1 ? 1 : awInv(t * AW[400]);
  const AUTO_MS = 45000;                    // the "Walk in" button plays the whole film in about 45 seconds (the stretch before the door is quicker: see autoRate)
  const VMAX = .19;                         // progress per second: only a violent flick is held back
  const VBACK = .11;                        // walking back out of the film is slower still (a little over a screen of scrolling per second, so ordinary scrolling is untouched): the scenery behind the lens has to be drawn again, and a flick must not outrun it
  let target = 0, cur = 0, raf = 0, lastT = 0, maxP = 0, restartBtn = null, chapEls = null, chapAt = -1, restarting = false, zooming = false, stableT = 0, stablePage = false, auto = null, lastCur = 0, mv = false, mvT = 0, rew = false, rewT = 0;
  function pin() {
    // the hero is pinned by CSS (position: sticky); all that is left here is hiding the film once the page has fully taken over
    // the film is switched off only once it has scrolled out of the viewport entirely (nothing visible changes), and switched back on a full screen before that on the way
    // back, so the browser has the whole length of the hero's pinned stretch to draw it again under the opaque hero, not just the last few hundred pixels of the cut
    const vh = innerHeight, past = scrollY - top0 - L;
    // the name is never left behind by the scroll: once the page starts to move on, the entrance plays faster, and it is complete before the hero leaves
    if (hero.classList.contains('go')) {
      const rate = past > vh * .1 ? 2.6 : 1;
      if (rate !== heroRate || (past > vh * .6 && !heroFin)) {
        heroRate = rate; if (past > vh * .6) heroFin = true;
        for (const a of hero.getAnimations({ subtree: true })) {
          try { if (!isFinite(a.effect.getComputedTiming().endTime)) continue; if (heroFin) a.finish(); else a.updatePlaybackRate(rate); } catch (_) { }
        }
      }
    }
    const g = cur > .97 && past > (gone ? vh * .9 : vh + 40);
    if (g !== gone) { gone = g; stage.dataset.gone = g ? '1' : '0'; }
  }
  let jumped = false;
  function readScroll() {
    const t = toP(clamp((scrollY - top0) / L));
    if (t > maxP) maxP = t;                              // the furthest the walk has gone: it only goes one way
    if (Math.abs(t - target) > .15) jumped = true;      // a link, the scrollbar or End: cut there, do not glide through the film
    target = t; pin();
    if (!zooming) { stableT = t; stablePage = scrollY > top0 + L + 4; }
    if (restartBtn) restartBtn.hidden = !(maxP > .03 && t < .97);
    if (chapEls) chapUI();
  }
  function ui() {
    pauseBtn.hidden = !auto;
    pauseBtn.textContent = auto && auto.paused ? '\u25B6  Resume' : '\u275A\u275A  Pause';
  }
  let warming = false, veilBusy = false;
  const wait = ms => new Promise(r => setTimeout(r, ms));
  // Arriving somewhere far from where the camera was (the scrollbar, Home, a long flick back to the start) means everything on screen has to be drawn at once, and the browser
  // cannot do that within a frame or two. So the camera does not rush there showing half a room: the film dips to dark, lands, is drawn properly, and comes back up.
  async function dissolve() {
    veilBusy = true; stage.classList.add('veil');
    await wait(240);
    const to = target, pts = to < .5 ? [to + .05, to + .02] : [to + .03];
    for (const p of pts) { cur = clamp(p); render(cur); await frames(3); }
    cur = target; jumped = false; render(cur); rev = false; lastCz = camZ;
    await frames(4); await wait(380);
    stage.classList.remove('veil'); veilBusy = false;
    if (cur !== target) kick();
  }
  function frame(now) {
    raf = 0;
    if (warming || veilBusy) return;
    const dt = Math.min(.08, (now - (lastT || now)) / 1000); lastT = now;
    if (auto && !auto.paused) {
      if (auto.t0 === null) auto.t0 = now;
      const t = clamp((now - auto.t0) / auto.dur), e = .72 * t + .28 * (t * t * (3 - 2 * t));
      scrollTo({ top: top0 + lerp(auto.from, 1, e) * L, behavior: 'instant' });
      readScroll(); cur = target;
      if (t >= 1) { auto = null; ui(); }
    } else {
      const d = target - cur;
      if (cur !== target && ((jumped && Math.abs(d) > .15 && target < .97) || d < -.25)) { dissolve(); return; }
      if (jumped) cur = target;
      else if (scrollY > top0 + L + innerHeight * .25) cur = 1;     // the reader has left the film; do not make the page wait for the camera
      else {
        // Ease in and out like a dolly. The camera stays close behind the scroll position (a fraction of a second), so what is on screen always matches where the scrollbar is;
        // VMAX only holds back a violent flick. Past the end the camera is let go quickly so the cut to the page is not left hanging.
        const k = target > .999 ? 9 : 4.5, back = (now < slowUntil ? VBACK * slowK : VBACK) * (cur < .34 && cur > .06 ? .8 : 1),   // the gate and the first corridor are the heaviest to draw
          v = target > .999 ? d * k : clamp(d * k, -back, VMAX * boardBoost(cur));
        cur += v * dt;
      }
      jumped = false;
      if (Math.abs(target - cur) < .0002) cur = target;
    }
    // ambient motion (breathing, steam, flicker) repaints whole cut-outs every frame: it yields while the camera is travelling, and comes back when it stops
    if (dt > 0 && Math.abs(cur - lastCur) / dt > .012) {
      if (!mv) { mv = true; stage.classList.add('mv'); }
      clearTimeout(mvT); mvT = setTimeout(() => { mv = false; stage.classList.remove('mv'); }, 320);
    }
    // Walking back is shown as a rewind: while the camera is really travelling backwards the picture is dimmed and scored with scan lines, and it clears a moment after the
    // camera stops. What the browser has not finished drawing yet is hidden by that, and by the time the rewind clears it has been drawn.
    if (dt > 0 && (cur - lastCur) / dt < -.015) {
      if (!rew) { rew = true; stage.classList.add('rew'); }
      clearTimeout(rewT); rewT = setTimeout(() => { rew = false; stage.classList.remove('rew'); }, 460);
    }
    lastCur = cur;
    render(cur);
    if (cur !== target || (auto && !auto.paused)) raf = requestAnimationFrame(frame); else lastT = 0;
  }
  const kick = () => { if (!raf) raf = requestAnimationFrame(frame); };
  // Tab into anything inside the pinned stage (the HUD buttons, the board's links) makes the browser "reveal" it by the stage's un-stuck box, which is the top of the page:
  // the scroll lands on 0 and the film reads that as the reader going back. The scroll position from the key press is held for a moment and put back instead.
  let keyY = scrollY, holdY = null, holdT = 0;
  const noteY = () => { keyY = scrollY; };
  addEventListener('keydown', noteY, true); addEventListener('pointerdown', noteY, true);
  addEventListener('focusin', e => {
    if (!stage.contains(e.target) || boot) return;
    holdY = keyY; clearTimeout(holdT); holdT = setTimeout(() => { holdY = null; }, 160);
    if (Math.abs(scrollY - holdY) > 1) scrollTo({ top: holdY, behavior: 'instant' });
  }, true);
  addEventListener('scroll', () => {
    if (holdY !== null) { if (Math.abs(scrollY - holdY) > 1) scrollTo({ top: holdY, behavior: 'instant' }); return; }
    if (boot && !auto) { if (Math.abs(scrollY - bootY) > 1) scrollTo({ top: bootY, behavior: 'instant' }); return; }
    if (zooming) return;                                  // a zoom moves the scroll position on its own: it is put back by settleZoom(), not read as the reader's
    if (isLocked(-1)) { scrollTo({ top: floorY(), behavior: 'instant' }); goBack(); }   // the scrollbar, a momentum flick, find-in-page: back to where the walk had got to
    readScroll(); if (cur !== target || jumped) kick();
  }, { passive: true });   // below the film nothing moves: do not redraw the scene for every scroll step

  /* ---------- controls ---------- */
  function play() {
    const from = clamp((scrollY - top0) / L);
    if (from > .995) return;
    // The click is answered with a cheap paint (the Pause button replaces Walk in); the first frame of the moving scene is the expensive one, so it is
    // started after that paint rather than inside it. The clock starts when the camera does, so the walk is not shortened by the wait.
    auto = { t0: null, from, dur: (1 - from) * AUTO_MS, paused: false };
    ui();
    requestAnimationFrame(() => setTimeout(kick, 0));
  }
  function togglePause() {
    if (!auto) return;
    if (!auto.paused) { auto.paused = true; }
    else { const from = clamp((scrollY - top0) / L); auto = { t0: performance.now(), from, dur: (1 - from) * AUTO_MS, paused: false }; }
    ui(); kick();
  }
  function skip() {
    auto = null; ui();
    boot = false;
    scrollTo({ top: top0 + L, behavior: 'instant' });
    readScroll(); cur = target; render(cur); kick();
    const h = $('#name'); if (h) { h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); }
  }
  walkBtn.addEventListener('click', play);
  skipBtn.addEventListener('click', skip);
  pauseBtn.addEventListener('click', togglePause);

  /* ---------- one way in ----------
     Walking the film backwards means drawing, at once and at close range, everything that was dropped behind the lens on the way in. No browser can do that within a
     frame, so the walk does not go backwards at all: it only goes on. Scrolling up inside the film does nothing (a short note says why), and "Start over" is the way back:
     it dips to dark, lands on the first frame with the gate already drawn, and the walk begins again. The case file below the film scrolls both ways as usual. */
  const floorY = () => top0 + toT(maxP) * L;
  const isLocked = slack => maxP > .01 && !restarting && !zooming && scrollY < floorY() + slack + (slack < 0 ? 0 : 2);
  restartBtn = document.createElement('button');
  restartBtn.type = 'button'; restartBtn.className = 'hud-b'; restartBtn.id = 'restart'; restartBtn.hidden = true;
  restartBtn.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.2 8a4.8 4.8 0 1 0 1.5-3.5M3 2.2v3h3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg><span>Start over</span>';
  restartBtn.title = 'Go back to the gate and walk in again';
  /* the three buttons live in one row that wraps, so at any zoom or width they sit side by side or stack: they never overlap each other or the logo */
  const act = document.createElement('div');
  act.className = 'hud-act';
  skipBtn.innerHTML = '<span>Skip to the file</span><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 3l5 5-5 5M9 3l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  skipBtn.title = 'Jump straight to the case file';
  skipBtn.before(act); act.append(pauseBtn, restartBtn, skipBtn);

  /* ---------- the cards on the board ----------
     Once the threads are up (p about .78 to .93) the cards on the board are links: hover or focus lifts one and circles it in red marker, a label says where it goes, and a click
     (or Enter) leaves the film for that case in the case file. Before that they are just paper: nothing to click on a board that is still being drawn. */
  const bcards = [...board.querySelectorAll('.bcard')], btip = document.createElement('div'), bkeys = document.createElement('div');
  btip.className = 'btip'; btip.setAttribute('aria-hidden', 'true'); btip.innerHTML = '<span></span><small>Open it in the case file</small>'; stage.append(btip);
  // The keyboard gets real links of its own, visually hidden inside the viewport. (A focusable element inside the 3D scene would make the browser scroll "to" it by its
  // untransformed box, which on a camera-driven film is somewhere else entirely and knocked the film off its place.)
  bkeys.className = 'bkeys'; bkeys.hidden = true; bkeys.setAttribute('aria-label', 'Cases pinned to the board');
  let boardLive = false;
  function openAt(hash) {
    auto = null; ui(); boot = false;
    scrollTo({ top: top0 + L, behavior: 'instant' }); readScroll(); cur = target; render(cur); kick();
    const el = $(hash);
    if (!el) return;
    requestAnimationFrame(() => {
      el.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
      // the page above the target settles while the scroll is under way (rows and sheets fitting themselves to their content), which can leave the target a few dozen pixels
      // under the fixed header. Look again once it has stopped, and finish the job.
      const pad = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
      for (const ms of [900, 1700]) setTimeout(() => { const d = el.getBoundingClientRect().top - pad; if (Math.abs(d) > 4) scrollBy({ top: d, behavior: reduceMotion ? 'auto' : 'smooth' }); }, ms);
      const h = el.matches('.ev') ? el : el.querySelector('h2,h3'); if (h) { h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); }
      if (el.matches('.ev')) { el.classList.remove('hit'); void el.offsetWidth; el.classList.add('hit'); setTimeout(() => el.classList.remove('hit'), 2600); }   // a slip leads to one row of the ledger: circle it
    });
  }
  /* A card answers only while enough of it is on screen to be what the visitor is pointing at. Near the end of the approach the board outgrows the window (on desktop only 2 or 3
     of the 7 cards are whole by p .9, on a phone the case cards are off screen from the start), and a card that is mostly cut off is not a target. The camera must be calm too:
     a label that appears for a card sliding past the pointer is a label for the wrong thing. */
  const inView = c => {
    const r = stage.getBoundingClientRect(), cr = c.getBoundingClientRect();
    const w = Math.min(cr.right, r.right) - Math.max(cr.left, r.left), h = Math.min(cr.bottom, r.bottom) - Math.max(cr.top, r.top);
    return w > 0 && h > 0 && (w * h) / (cr.width * cr.height) >= .6;
  };
  const tipAt = c => {                                   // the label sits just above the card (below it where there is no room), never on top of what the card says
    btip.firstChild.textContent = c.dataset.label;
    const r = stage.getBoundingClientRect(), cr = c.getBoundingClientRect(), w = btip.offsetWidth || 220, h = btip.offsetHeight || 44;
    let y = cr.top - r.top - h - 14; if (y < 8) y = cr.bottom - r.top + 14;
    btip.style.setProperty('--bx', clamp(cr.left - r.left + cr.width / 2 - w / 2, 8, r.width - w - 8).toFixed(0) + 'px');
    btip.style.setProperty('--by', clamp(y, 8, r.height - h - 8).toFixed(0) + 'px');
    btip.classList.add('on');
  };
  for (const c of bcards) {
    c.removeAttribute('tabindex'); c.setAttribute('aria-hidden', 'true'); c.removeAttribute('role'); c.removeAttribute('aria-label');
    const a = document.createElement('a');
    a.href = c.dataset.go; a.textContent = c.dataset.label;
    a.addEventListener('focus', () => { c.classList.add('on'); tipAt(c); });
    a.addEventListener('blur', () => { c.classList.remove('on'); btip.classList.remove('on'); });
    a.addEventListener('click', e => { e.preventDefault(); openAt(c.dataset.go); });
    bkeys.append(a);
    c.addEventListener('pointerenter', e => { if (e.pointerType !== 'touch' && !mv && inView(c)) tipAt(c); });
    c.addEventListener('pointerleave', () => btip.classList.remove('on'));
    c.addEventListener('click', () => { if (inView(c)) openAt(c.dataset.go); });
  }
  stage.append(bkeys);
  /* On a phone held upright the board is wider than the screen: only its middle is in view, so the case cards cannot be reached. The same three cases and the Evidence Room are
     offered as a row of tags along the bottom while the board is live (and only then). Wide screens never see it. */
  const btray = document.createElement('nav');
  btray.className = 'btray'; btray.setAttribute('aria-hidden', 'true'); btray.hidden = true;
  for (const c of bcards) {
    const go = c.dataset.go, k = /^#case-(\d+)/.exec(go);
    if (!k && (go !== '#evidence' && !/^#ev-/.test(go) || btray.querySelector('[data-go="#evidence"]'))) continue;
    const b = document.createElement('button');
    b.type = 'button'; b.tabIndex = -1; b.dataset.go = k ? go : '#evidence';
    b.innerHTML = k ? `<i>${k[1]}</i>${c.dataset.label.replace(/^Case \d+: /, '')}` : '<i>\u2605</i>Evidence';
    b.addEventListener('click', () => openAt(b.dataset.go));
    btray.append(b);
  }
  stage.append(btray);
  const portraitBoard = () => innerWidth < 700 && innerHeight > innerWidth;
  function boardState(p) {
    const live = p > .78 && p < .93;
    if (live === boardLive) return;
    boardLive = live; stage.dataset.board = live ? '1' : '0'; bkeys.hidden = !live; btray.hidden = !(live && portraitBoard());
    if (!live) { btip.classList.remove('on'); for (const c of bcards) c.classList.remove('on'); }
  }

  /* ---------- the sound button ----------
     Sound never starts by itself: a browser would not allow it, and a stranger's speakers are not ours to use. It starts when the visitor presses Walk in or the Sound button (or
     presses M), and the choice is kept, so a returning visitor who left it on has it back at their first click, key press or tap. It is muted while the tab is hidden, and the film fades it out as the page takes the frame. */
  snd = createRoomSound();
  if (snd) {
    const KEY = 'pj-sound'; let pref = null;
    try { pref = localStorage.getItem(KEY); } catch (_) { }
    const sb = document.createElement('button');
    sb.type = 'button'; sb.className = 'hud-b'; sb.id = 'sound'; sb.setAttribute('aria-pressed', 'false');
    sb.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 6h2.6L8 3v10L4.6 10H2z" fill="currentColor"/><g class="w" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"><path d="M10.3 5.8a3.1 3.1 0 0 1 0 4.4"/><path d="M12 4.1a5.5 5.5 0 0 1 0 7.8"/></g><path class="x" d="M10.2 6l4 4M14.2 6l-4 4" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg><span></span>';
    act.insertBefore(sb, act.firstChild);
    const paint = () => {
      const run = snd.running;
      sb.setAttribute('aria-pressed', run ? 'true' : 'false');
      sb.lastChild.textContent = run ? 'Sound on' : pref === null ? 'Turn sound on' : 'Sound off';
      sb.title = run ? 'Turn the sound of the room off (M)' : 'Turn the sound of the room on (M)';
    };
    const save = on => { pref = on ? 'on' : 'off'; try { localStorage.setItem(KEY, pref); } catch (_) { } };
    async function setSound(on, remember) {
      if (remember) save(on);
      if (on) { try { await snd.start(); } catch (_) { } } else snd.stop();
      paint();
    }
    sb.addEventListener('click', () => setSound(!snd.running, true));
    walkBtn.addEventListener('click', () => { if (pref !== 'off' && !snd.running) setSound(true, true); });   // Walk in is a clear yes to the room, unless the visitor has said no before
    const unlock = e => {                                                                                     // a returning visitor who left it on: the first gesture brings it back
      if (pref !== 'on' || snd.running || !inFilm() || (e.target && e.target.closest && e.target.closest('#sound'))) return;   // never from the case file: a revisit that lands there stays quiet
      if (e.type === 'keydown' && /^(Shift|Control|Alt|Meta|Tab)$/.test(e.key)) return;
      setSound(true, false);
    };
    ['pointerdown', 'keydown', 'touchend'].forEach(t => addEventListener(t, unlock, { capture: true, passive: true }));
    addEventListener('keydown', e => {
      if ((e.key === 'm' || e.key === 'M') && !e.ctrlKey && !e.metaKey && !e.altKey && !typing(e.target)) { e.preventDefault(); setSound(!snd.running, true); }
    });
    document.addEventListener('visibilitychange', () => snd.hide(document.hidden));
    /* The film tells the sound where the camera is on every frame, but it draws nothing once the page owns the screen. So the sound is also told here: out of the film it is silent,
       whatever happened before (a reload that lands in the case file, a tab that comes back, a jump by link). */
    let quiet = false;
    const hush = () => { const q = !inFilm(); if (q !== quiet) { quiet = q; if (q) snd.at(1); } };
    addEventListener('scroll', hush, { passive: true }); addEventListener('pageshow', hush); document.addEventListener('visibilitychange', hush); setTimeout(hush, 0);   // after init, when inFilm exists
    paint();
  }
  const note = document.createElement('div');
  note.className = 'oneway'; note.setAttribute('role', 'status'); note.setAttribute('aria-live', 'polite');
  note.innerHTML = '<span>The walk begins here. Scroll on.</span><button type="button">\u21BA Start over</button>';
  document.body.appendChild(note);
  let noteT = 0;
  function hint(msg) {
    if (msg) note.firstChild.textContent = msg;
    note.classList.add('on'); clearTimeout(noteT);
    noteT = setTimeout(() => { if (!note.matches(':hover,:focus-within')) note.classList.remove('on'); else noteT = setTimeout(hint.off, 2500); }, 3200);
  }
  hint.off = () => note.classList.remove('on');
  /* Scrolling back inside the film does not walk it backwards: it lands on the last chapter mark instead. Mid-chapter that is the mark the walk has just passed; standing on a
     mark it is the one before. A short cool-down stops a trackpad's momentum from chaining several jumps. */
  let backAt = 0;
  function goBack() {
    if (restarting || performance.now() - backAt < 1400) return;
    if (target >= .95) { hint('To walk the film again, start the tour over.'); return; }   // past the film the only way back is Start over
    let c = 0; CHAPTERS.forEach(([, at], i) => { if (target >= at - .002) c = i; });
    const i = target > CHAPTERS[c][1] + .02 ? c : c - 1;
    if (i < 0) { hint('The walk begins here. Scroll on.'); return; }
    backAt = performance.now();
    if (CHAPTERS[i][1] === 0) hardRestart(); else enter(CHAPTERS[i][1]).then(() => { backAt = performance.now(); });
  }
  /* Start over is a fresh load of the page, from the top: nothing about the film is carried over, so nothing can be half drawn or left in an old state. The picture dips to dark
     first and the reload happens only once that dark has actually been painted, so the old scene never flashes and the new page opens already under its cover (the cover and the
     page background are dark from the very first paint, and the cover only lifts when the gate has been drawn). Input is held for the whole time. */
  async function hardRestart() {
    if (restarting === 'reload') return;
    restarting = 'reload'; boot = true; bootY = 0; auto = null; note.classList.remove('on'); ui();
    veilBusy = true; stage.classList.add('veil');
    try { sessionStorage.setItem('pj-restart', '1'); } catch (_) { }
    try { history.replaceState({ pjRestart: 1 }, '', location.pathname + location.search); } catch (_) { }
    try { history.scrollRestoration = 'manual'; } catch (_) { }
    await wait(300); await frames(2);                                    // the cover is fully down and has been drawn
    scrollTo({ top: 0, behavior: 'instant' });
    location.reload();
  }
  /* Going to a place in the film without walking there: Start over (the gate) and the chapter marks both land here. The film dips to dark, the page goes to that spot, everything
     the film remembers about where it has been is reset, the scene is drawn again around the new spot (the layers that come and go are switched on first, the way a first visit
     does), and the cover lifts. The one-way floor moves to the chapter, so scrolling on from it works as usual and scrolling back past it still does not. Input is held for the
     whole time. If anything goes wrong, or it takes too long, the page is reloaded and the walk starts from the gate. */
  async function enter(p0) {
    if (restarting) return;
    restarting = true; boot = true; bootY = 0; auto = null; note.classList.remove('on'); ui();
    veilBusy = true; stage.classList.add('veil');
    const watchdog = setTimeout(hardRestart, 7000);
    try {
      await wait(260);                                                    // the cover is fully down before anything moves
      if (location.hash) { try { history.replaceState(null, '', location.pathname + location.search); } catch (_) { } }
      bootY = p0 ? top0 + toT(p0) * L : 0; scrollTo({ top: bootY, behavior: 'instant' }); await frames(2);
      maxP = 0; stableT = p0; stablePage = false; zooming = false; jumped = false;
      rev = false; lastCz = 0; heroRate = 1; heroFin = false; slowUntil = 0; slowK = 1;
      mv = false; rew = false; stage.classList.remove('mv', 'rew');
      layout(); bootY = p0 ? top0 + toT(p0) * L : 0; scrollTo({ top: bootY, behavior: 'instant' }); readScroll();
      const pts = p0 < .3 ? [.27, .13, .04].filter(x => x > p0 + .01) : p0 < .5 ? [p0 + .05, p0 + .02] : [p0 + .03];
      const t0 = performance.now();
      for (const p of pts) { cur = p; render(cur); await frames(2); }
      const ft = (performance.now() - t0) / Math.max(1, pts.length * 2 + 2);
      readScroll(); cur = target; jumped = false; rev = false; lastCz = camZ; slowUntil = 0; slowK = 1;
      render(cur); await frames(4); await wait(settleFor(ft));            // the cover stays down until the browser has had time to draw the scene: longer on a slow machine
      clearTimeout(watchdog);
    } catch (_) { clearTimeout(watchdog); hardRestart(); return; }
    stage.classList.remove('veil'); veilBusy = false; restarting = false; ui(); chapUI(); kick();
    setTimeout(() => { boot = false; bootY = 0; }, 600);
  }
  const restart = () => hardRestart();
  restartBtn.addEventListener('click', restart);
  note.querySelector('button').addEventListener('click', restart);

  /* ---------- the chapters: a way back (and ahead) that does not walk the film backwards ---------- */
  const CHAPTERS = [['The gate', 0], ['The doorway', .285], ['Patrick Jane', .37], ['The record', .53], ['The board', .73]];
  const chap = document.createElement('nav');
  chap.className = 'chap'; chap.setAttribute('aria-label', 'Chapters of the walk');
  chap.innerHTML = '<ol>' + CHAPTERS.map(([n], i) => `<li><button type="button" data-i="${i}"><i aria-hidden="true"></i><span>${n}</span></button></li>`).reverse().join('') + '</ol>';   // listed from the board down to the gate; the index in data-i stays the walk's own order
  $('#hud').appendChild(chap);
  chapEls = [...chap.querySelectorAll('button')].sort((a, b) => a.dataset.i - b.dataset.i);   // chapEls[i] is chapter i whatever the order on screen
  chapEls.forEach((b, i) => b.addEventListener('click', () => { if (!restarting) { if (CHAPTERS[i][1] === 0) hardRestart(); else enter(CHAPTERS[i][1]); }; }));
  let chapT = 0;
  function chapUI() {
    let c = 0; CHAPTERS.forEach(([, at], i) => { if (target >= at - .002) c = i; });
    const show = stage.classList.contains('ready') && !restarting && target < .95 && stage.dataset.gone !== '1' && (target > .012 || maxP > .012);   // the title screen stays clean until the walk has begun
    chap.classList.toggle('on', show);
    chapEls.forEach((b, i) => {
      b.classList.toggle('cur', i === c); b.classList.toggle('seen', i < c || (i > c && CHAPTERS[i][1] <= maxP));
      if (i === c) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
    });
    if (c !== chapAt) {                                                   // a name shows for a moment when the chapter changes (it is always shown on a wide screen)
      chapAt = c; chap.classList.add('peek'); clearTimeout(chapT); chapT = setTimeout(() => chap.classList.remove('peek'), 2600);
    }
  }
  const typing = t => t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName));
  /* Pinching a trackpad inside the film. A pinch zooms the picture the browser has already drawn, so every large layer of the scene is enlarged or redrawn mid-gesture and the
     scene, the text included, breaks up. The film is a fixed picture meant to be seen whole, so a pinch inside it is not passed on to the browser (the case file below it can
     still be pinched). Deliberate zooming is left alone: Ctrl or Cmd with + / - or the mouse wheel, because the film re-lays itself out for those (see settleZoom).
     Chrome, Edge, Firefox and Brave report a pinch as a wheel event with ctrlKey set while no Ctrl key is actually down; Safari reports it as gesture events. */
  let ctrlDown = false;
  addEventListener('keydown', e => { if (e.key === 'Control' || e.key === 'Meta') ctrlDown = true; }, true);
  addEventListener('keyup', e => { if (e.key === 'Control' || e.key === 'Meta') ctrlDown = false; }, true);
  addEventListener('blur', () => { ctrlDown = false; });
  const inFilm = () => scrollY < top0 + L - 2;
  addEventListener('wheel', e => {
    if (e.ctrlKey && !ctrlDown && inFilm()) { e.preventDefault(); e.stopImmediatePropagation(); }
  }, { capture: true, passive: false });
  ['gesturestart', 'gesturechange', 'gestureend'].forEach(t => addEventListener(t, e => { if (inFilm() && e.cancelable) e.preventDefault(); }, { capture: true, passive: false }));
  const bootHold = e => { if (boot && e.cancelable) e.preventDefault(); };
  addEventListener('wheel', bootHold, { passive: false });
  addEventListener('touchmove', bootHold, { passive: false });
  addEventListener('keydown', e => { if (boot && /^(Space|Arrow|Page|Home|End)/.test(e.code)) e.preventDefault(); });
  addEventListener('wheel', e => { if (e.deltaY < 0 && !e.ctrlKey && isLocked(0)) { e.preventDefault(); goBack(); } }, { passive: false });
  let ty = 0;
  addEventListener('touchstart', e => { ty = e.touches[0].clientY; }, { passive: true });
  addEventListener('touchmove', e => { if (e.touches[0].clientY - ty > 3 && isLocked(0) && e.cancelable) { e.preventDefault(); goBack(); } }, { passive: false });
  /* Holding the down arrow walks at a steady KEYV of film progress per second (a little under the camera's own limit, so the camera keeps up and never lags behind the scrollbar),
     faster through the board stretch like everything else there. A tap is still one clear step. */
  const KEYV = .15;
  let keyHeld = false, keyRaf = 0, keyT = 0, keyDelay = 0;
  function stopKeyWalk() { clearTimeout(keyDelay); keyHeld = false; }
  function keyWalk(now) {
    keyRaf = 0;
    if (!keyHeld) return;
    if (boot || restarting || !inFilm()) { keyHeld = false; return; }
    const dt = keyT ? Math.min(.05, (now - keyT) / 1000) : 0; keyT = now;
    const p = toP(clamp((scrollY - top0) / L));
    scrollTo({ top: top0 + toT(clamp(p + KEYV * boardBoost(p) * dt)) * L, behavior: 'instant' });
    readScroll(); kick();
    keyRaf = requestAnimationFrame(keyWalk);
  }
  addEventListener('keydown', e => {
    if (typing(e.target) || e.altKey || e.ctrlKey || e.metaKey) return;
    if ((e.key === 'ArrowUp' || e.key === 'PageUp' || e.key === 'Home' || (e.key === ' ' && e.shiftKey)) && isLocked(0)) { e.preventDefault(); if (!e.repeat) goBack(); return; }   // back: to the last chapter mark
    // forward: the down arrow walks in. A press is a clear step; holding it keeps walking at the camera's own pace (the browser's 40 px would be a crawl through a film this long)
    if (e.key === 'ArrowDown' && !e.shiftKey && !boot && !restarting && scrollY < top0 + L - 2) {
      e.preventDefault();
      if (e.repeat) return;                                  // holding is handled by keyWalk, at a pace of its own: how fast the keyboard repeats must not decide how fast the film goes
      const t = clamp((scrollY - top0) / L);
      scrollTo({ top: top0 + clamp(t + .04) * L, behavior: 'instant' });
      readScroll(); kick();
      clearTimeout(keyDelay); keyDelay = setTimeout(() => { keyHeld = true; keyT = 0; if (!keyRaf) keyRaf = requestAnimationFrame(keyWalk); }, 260);
    }
  });
  addEventListener('keyup', e => { if (e.key === 'ArrowDown') stopKeyWalk(); });
  addEventListener('blur', stopKeyWalk);
  const titleHint = $('.t-hint');   // the title says the keyboard works too
  if (titleHint && /scroll/i.test(titleHint.textContent)) titleHint.append(document.createTextNode(', or press \u2193'));
  document.addEventListener('click', e => {
    const a = e.target.closest && e.target.closest('a[href="#top"]');
    if (a) { e.preventDefault(); e.stopImmediatePropagation(); restart(); }
  }, true);
  ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(ev => addEventListener(ev, e => {
    if (!auto) return;
    if (e.target && e.target.closest && e.target.closest('.hud-b,.walk')) return;
    auto = null; ui();
  }, { passive: true }));

  /* ---------- the standing camera breathes while the title is up (only while visible, and never when motion is reduced) ---------- */
  let idleN = 0;
  (function idleLoop() {
    requestAnimationFrame(idleLoop);
    if (reduceMotion || raf || auto || document.hidden || stage.dataset.active !== '1' || cur > .05 || (++idleN & 1)) return;
    render(cur);
  })();

  /* ---------- keep it quiet when nobody can see it ---------- */
  new IntersectionObserver(es => es.forEach(e => { stage.dataset.active = e.isIntersecting ? '1' : '0'; })).observe(sec);

  /* The scene is never torn down and rebuilt while it is on screen: that re-lays-out and re-rasters every layer at once, and showed as a hitch each time scrolling paused.
     What keeps tiles from being lost is how the scene is built (whole-pixel slabs, only what can reach the frame is drawn, see docs/architecture.md). When the film
     has been switched off behind the page (data-gone), the browser draws it afresh by itself when it is switched back on, under the opaque hero. */

  /* ---------- a far storm: strikes come at random, only while the camera is inside the room ---------- */
  const rainPl = [...world.querySelectorAll('.pl-rain')];
  let nextStrike = 0, wasIn = false;
  function strike() {
    // the fork shows in a window that is in front of the lens, not one already behind it
    const eye = camZ + P, ahead = rainPl.map((e, i) => i).filter(i => { const d = eye - +rainPl[i].dataset.wz; return d > 500 && d < 2800; });
    const k = ahead.length ? ahead[(Math.random() * ahead.length) | 0] : -1;
    rainPl.forEach((e, i) => e.classList.toggle('hit', i === k));
    stage.style.setProperty('--lp', (.75 + Math.random() * .25).toFixed(2));
    stage.classList.remove('lg', 'th'); void stage.offsetWidth; stage.classList.add('lg');
    setTimeout(() => stage.classList.remove('lg'), 1500);
    setTimeout(() => { stage.classList.add('th'); setTimeout(() => stage.classList.remove('th'), 900); }, 1300 + Math.random() * 1700);   // the farther it was, the later the thunder
  }
  if (!reduceMotion) setInterval(() => {
    const inRoom = cur > .14 && cur < .8 && stage.dataset.active === '1' && !document.hidden && !(auto && auto.paused), now = performance.now();
    if (!inRoom) { wasIn = false; return; }
    if (!wasIn) { wasIn = true; nextStrike = now + 2800 + Math.random() * 1800; return; }
    if (now >= nextStrike) { strike(); nextStrike = now + 8000 + Math.random() * 7000; }
  }, 500);

  /* ---------- lifecycle ---------- */
  /* Zoom (Ctrl +/-, a window dragged across screens, a phone turned over) changes the size of the page in CSS pixels, the screen's density and, with them, the scale every layer
     is drawn at: the whole scene has to be drawn again at once, and the scroll position the browser leaves behind no longer means the same place in the film. So: the film is
     covered the moment it happens, the layout is re-measured, the walk is put back at the same progress it had, the scene is drawn again at the new scale, and only then shown. */
  let rz = 0, wSeen = innerWidth, dSeen = devicePixelRatio;
  async function settleZoom() {
    const t = stableT, inPage = stablePage;
    layout();
    if (!inPage) scrollTo({ top: top0 + toT(clamp(t)) * L, behavior: 'instant' });
    zooming = false; readScroll(); jumped = false;
    wSeen = innerWidth; dSeen = devicePixelRatio;
    const pts = target < .97 ? [target + .04, target + .02] : [];
    for (const p of pts) { cur = clamp(p); render(cur); await frames(3); }
    cur = target; render(cur); rev = false; lastCz = camZ;
    await frames(4); await wait(380);
    stage.classList.remove('veil'); veilBusy = false;
    if (cur !== target) kick();
  }
  const relayout = () => {
    const big = innerWidth !== wSeen || Math.abs(devicePixelRatio - dSeen) > .01;
    if (big && !warming) {
      if (!zooming) { zooming = true; veilBusy = true; stage.classList.add('veil'); }
      clearTimeout(rz); rz = setTimeout(settleZoom, 280);
    } else if (!zooming) {
      clearTimeout(rz); rz = setTimeout(() => { const t = stableT, inPage = stablePage; layout(); if (!inPage && maxP > .01) scrollTo({ top: top0 + toT(clamp(t)) * L, behavior: 'instant' }); readScroll(); cur = target; render(cur); }, 120);
    }
  };
  addEventListener('resize', relayout);
  matchMedia(`(resolution: ${devicePixelRatio}dppx)`).addEventListener?.('change', () => relayout(), { once: true });
  layout(); readScroll(); cur = target; render(cur); kick();
  const frames = n => new Promise(res => { const f = () => --n <= 0 ? res() : requestAnimationFrame(f); requestAnimationFrame(f); });
  const show = () => requestAnimationFrame(() => requestAnimationFrame(() => {
    if (boot && scrollY > 0) { scrollTo({ top: 0, behavior: 'instant' }); readScroll(); cur = target; render(cur); }
    stage.classList.add('ready'); root.classList.add('tour-ready'); if (chapEls) chapUI();
    if (boot) setTimeout(() => { boot = false; try { history.scrollRestoration = 'auto'; } catch (_) { } }, 700);
  }));
  // The film is walked through once, under its cover, before anyone sees it: the gate, the corridor and the first room are drawn, the layers that come and go along the way
  // have been switched on at least once, and the browser has them ready when the first frame is shown (and, if the reader scrolls back to them, a head start).
  let warmed = false, abortWarm = false;   // abortWarm: the cover was lifted by the timer below while the walk-through was still running: it must stop at once, or it would keep moving the camera in front of the reader
  const settleFor = ft => Math.round(clamp(ft * 8, 160, 1400));
  async function warm() {
    if (warmed) return; warmed = true; warming = true;
    layout(); readScroll(); const goal = target, t0 = performance.now();
    const pts = goal < .5 ? [.3, .285, .26, .22, .17, .12, .07, .03] : [goal - .06, goal - .03];
    let n = 0;
    for (const p of pts) {
      if (abortWarm || performance.now() - t0 > 1500) break;
      cur = clamp(p); render(cur); await frames(3); n += 3;
    }
    if (abortWarm) return;
    const ft = (performance.now() - t0) / Math.max(1, n);   // how long a frame takes on this machine
    layout(); readScroll(); cur = target; jumped = false; rev = false; lastCz = 0; render(cur);
    await frames(3); await wait(settleFor(ft));                // the cover stays down until the browser has had time to draw what it was just given: longer on a slow machine
    if (abortWarm) return;
    warming = false; show(); if (cur !== target) kick();
  }
  setTimeout(() => warm(), 1500);   // if the fonts never report in, start anyway
  setTimeout(() => { if (!stage.classList.contains('ready')) { abortWarm = true; warmed = true; warming = false; layout(); readScroll(); cur = target; render(cur); show(); } }, 10000);   // and if the warm-up itself stalls, show the gate as it is rather than keep the cover down for good
  /* The fonts come last in the file (so the first paint does not wait for 270 KB of them), and a browser only starts loading a face once it has laid something out in it: ask for
     every one now, and walk the film once they are in. */
  (document.fonts && document.fonts.load ? Promise.all([...document.fonts].map(f => f.load().catch(() => 0))).then(() => document.fonts.ready) : Promise.resolve()).then(() => warm(), () => warm());
  addEventListener('load', () => { layout(); readScroll(); cur = target; render(cur); });

  window.PJTour = {
    endY: () => top0 + L,
    p: () => cur,
    snap: p => { auto = null; maxP = 0; scrollTo({ top: top0 + toT(clamp(p)) * L, behavior: 'instant' }); readScroll(); cur = target; render(cur); },
    play, skip,
  };
}
}) ();