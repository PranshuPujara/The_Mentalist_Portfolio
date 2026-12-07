(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement;
  const RM = matchMedia('(prefers-reduced-motion: reduce)');
  const reduce = () => RM.matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const sleep = ms => new Promise(r => setTimeout(r, ms));

  /* ------------------------------------------------------------ theme (circular reveal where supported) */
  const tbtn = $('#theme');
  const isDark = () => {
    const t = root.getAttribute('data-theme');
    return t ? t === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  };
  const syncTheme = () => tbtn.setAttribute('aria-label', isDark() ? 'Switch to the day file' : 'Switch to the night file');
  syncTheme();
  tbtn.addEventListener('click', () => {
    const next = isDark() ? 'light' : 'dark';
    const apply = () => { root.setAttribute('data-theme', next); try { localStorage.setItem('pj-theme', next); } catch { /* storage may be blocked */ } syncTheme(); };
    if (document.startViewTransition && !reduce()) {
      const r = tbtn.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
      const end = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
      const vt = document.startViewTransition(apply);
      vt.ready.then(() => root.animate(
        { clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${end}px at ${x}px ${y}px)`] },
        { duration: 850, easing: 'cubic-bezier(.2,.7,.2,1)', pseudoElement: '::view-transition-new(root)' })).catch(() => { });
    } else apply();
  });

  /* ------------------------------------------------------------ top bar, active section, menu */
  const bar = $('#bar'), hero = $('.hero'), ink = $('#navInk');
  const links = $$('#nav a');
  const secs = ['subject', 'cases', 'toolkit', 'evidence', 'palace', 'contact'].map(id => $('#' + id));
  let curSec = -2;
  function placeInk(i) {
    const a = links[i];
    if (!a) { ink.style.opacity = 0; return; }
    ink.style.opacity = 1;
    ink.style.width = (a.offsetWidth - 24) + 'px';
    ink.style.transform = `translateX(${a.offsetLeft + 12}px)`;
  }
  function onScrollBar() {
    bar.classList.toggle('is-top', hero.getBoundingClientRect().bottom > 64);
    let idx = -1;
    secs.forEach((s, i) => { if (s.getBoundingClientRect().top < innerHeight * 0.42) idx = i; });
    if (idx !== curSec) {
      curSec = idx;
      links.forEach((a, i) => { if (i === idx) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
      placeInk(idx);
    }
  }
  const menu = $('#menu'), menuBtn = $('#menuBtn');
  const setMenu = open => { menu.classList.toggle('open', open); menuBtn.setAttribute('aria-expanded', open); menuBtn.textContent = open ? 'Close' : 'Index'; };
  menuBtn.addEventListener('click', () => setMenu(!menu.classList.contains('open')));
  $$('a', menu).forEach(a => a.addEventListener('click', () => setMenu(false)));
  addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });

  /* ------------------------------------------------------------ hero: lamp, parallax, thread to the three cases */
  let tx = .32, ty = .42, cx = .32, cy = .42, ptx = 0, pty = 0, cpx = 0, cpy = 0, heroRaf = 0, hw = 1440, hh = 900, lpx = -1, lpy = -1;
  const wall = $('.wall', hero), sheetEl = $('.sheet', hero);
  function heroTick() {
    heroRaf = 0;
    cx = lerp(cx, tx, .09); cy = lerp(cy, ty, .09); cpx = lerp(cpx, ptx, .07); cpy = lerp(cpy, pty, .07);
    // written to the two elements that move, never to the hero: a custom property set on it would restyle everything inside it on every frame
    wall.style.setProperty('--ox', ((cx - .32) * hw).toFixed(1) + 'px');
    wall.style.setProperty('--oy', ((cy - .42) * hh).toFixed(1) + 'px');
    sheetEl.style.transform = `rotate(-1deg) translate3d(${(cpx * -7).toFixed(2)}px,${(cpy * -5).toFixed(2)}px,0)`;
    if (Math.abs(cx - tx) + Math.abs(cy - ty) + Math.abs(cpx - ptx) + Math.abs(cpy - pty) > .0008) heroRaf = requestAnimationFrame(heroTick);
  }
  const kickHero = () => { if (!heroRaf) heroRaf = requestAnimationFrame(heroTick); };
  hero.addEventListener('pointermove', e => {
    if (reduce() || e.pointerType === 'touch') return;
    if (e.clientX === lpx && e.clientY === lpy) return;      // after every scroll step the browser repeats the last pointer position; only real movement wakes the lamp
    lpx = e.clientX; lpy = e.clientY;
    const r = hero.getBoundingClientRect();
    hw = r.width; hh = r.height;
    tx = (e.clientX - r.left) / r.width; ty = (e.clientY - r.top) / r.height; ptx = tx * 2 - 1; pty = ty * 2 - 1; kickHero();
  });
  hero.addEventListener('pointerleave', () => { tx = .32; ty = .42; ptx = 0; pty = 0; kickHero(); });

  const ht = $('#heroThread');
  function pinSVG(x, y, r = 7) {
    return `<g><circle cx="${x + 2}" cy="${y + 3.5}" r="${r}" fill="#000" opacity=".35"/><circle cx="${x}" cy="${y}" r="${r}" fill="url(#hpin)"/>` +
      `<circle cx="${x - r * .32}" cy="${y - r * .36}" r="${r * .28}" fill="#fff" opacity=".65"/></g>`;
  }
  function drawHero() {
    const hr = hero.getBoundingClientRect();
    if (!hr.width) return;
    const hi = $('#heroInner'); hi.style.scale = '1';   // measure at rest, not mid match-cut
    ht.setAttribute('viewBox', `0 0 ${hr.width} ${hr.height}`);
    const P = el => { const r = el.getBoundingClientRect(); return [r.left - hr.left + r.width / 2, r.top - hr.top + r.height / 2]; };
    const tags = $$('.ctag');
    const mode = innerWidth > 1060 ? 'wide' : innerWidth > 760 ? 'row' : 'stack';
    const sheetR = $('.sheet').getBoundingClientRect();
    let p0, ends;
    if (mode === 'wide') {
      p0 = [sheetR.right - hr.left - 16, sheetR.top - hr.top + 150];
      ends = tags.map(t => P($('.hole', t)));
    } else if (mode === 'row') {
      p0 = [sheetR.left - hr.left + 40, sheetR.bottom - hr.top - 8];
      ends = tags.map(t => P($('.hole', t)));
    } else {
      p0 = [sheetR.left - hr.left + 34, sheetR.bottom - hr.top - 8];
      ends = tags.map(t => P($('.hole', t)));
    }
    let svg = `<defs><radialGradient id="hpin" cx=".36" cy=".3" r=".8"><stop offset="0" stop-color="#E2C67F"/><stop offset=".7" stop-color="#A8863A"/><stop offset="1" stop-color="#5a4519"/></radialGradient></defs>`;
    const chain = mode === 'stack';
    const seg = (a, b, i) => {
      const sag = chain ? [-14, 0] : mode === 'row' ? [0, 8 + i * 3] : [0, 9 + i * 3];
      const mx = (a[0] + b[0]) / 2 + sag[0] * 2, my = (a[1] + b[1]) / 2 + sag[1] * 2;
      const d = `M${a[0].toFixed(1)} ${a[1].toFixed(1)} Q${mx.toFixed(1)} ${my.toFixed(1)} ${b[0].toFixed(1)} ${b[1].toFixed(1)}`;
      const del = (0.9 + i * 0.28).toFixed(2) + 's';
      const base = `d="${d}" pathLength="1" stroke-dasharray="1" style="--d:${del}"`;
      return `<path class="live" ${base} transform="translate(1.6 2.8)" stroke="#000" stroke-opacity=".32" stroke-width="2.6"/>` +
        `<path class="live" ${base} stroke="#D2273A" stroke-width="2.6"/>` +
        `<path class="live" ${base} transform="translate(-.5 -.6)" stroke="#fff" stroke-opacity=".3" stroke-width=".8"/>`;
    };
    ends.forEach((e, i) => { svg += seg(chain && i ? ends[i - 1] : p0, e, i); });
    svg += pinSVG(p0[0], p0[1], 7.5) + ends.map((e, i) => `<g class="hp" style="--d:${(0.7 + i * 0.15).toFixed(2)}s">${pinSVG(e[0], e[1], 5.8)}</g>`).join('');
    ht.innerHTML = svg;
    hi.style.scale = '';
  }

  /* ------------------------------------------------------------ the rail: one red thread, drawn as you read */
  const page = $('.page'), rail = $('#rail');
  const gGhost = $('.ghost', rail), gShade = $('#railShade'), gLive = $('#railLive');
  /* The thread is drawn in one piece per stretch between pins. Only the stretch being drawn changes from frame to frame, so the browser repaints
     a strip a few hundred pixels tall instead of the whole 15,000px thread. */
  let segs = [];   // { shade, live, len, from, state }
  const pinEls = $$('[data-pin]');
  let rpts = [], RL = 0, samples = [], sampleLen = [], drawn = 0, railRaf = 0, pageTop = 0, foundDoor = false;
  const SEG = 40;   // curve samples per stretch of thread
  function layoutRail() {
    const pr = page.getBoundingClientRect();
    const W = page.offsetWidth, H = page.offsetHeight;
    pageTop = pr.top + scrollY;
    rail.setAttribute('viewBox', `0 0 ${W} ${H}`);
    rail.style.height = H + 'px';
    rpts = pinEls.map(el => { const r = el.getBoundingClientRect(); return { el, x: r.left - pr.left + r.width / 2, y: r.top - pr.top + r.height / 2 }; }).sort((a, b) => a.y - b.y);
    if (rpts.length < 2) return;
    const k = innerWidth < 760 ? 5 : 12;
    let d = `M${rpts[0].x.toFixed(1)} ${rpts[0].y.toFixed(1)}`;
    for (let i = 1; i < rpts.length; i++) {
      const a = rpts[i - 1], b = rpts[i], dy = b.y - a.y, s = (i % 2 ? 1 : -1) * k;
      d += ` C${(a.x + s).toFixed(1)} ${(a.y + dy * .32).toFixed(1)} ${(b.x - s).toFixed(1)} ${(b.y - dy * .32).toFixed(1)} ${b.x.toFixed(1)} ${b.y.toFixed(1)}`;
    }
    gGhost.setAttribute('d', d);
    gShade.textContent = ''; gLive.textContent = ''; segs = []; RL = 0;
    const NS = 'http://www.w3.org/2000/svg';
    for (let i = 1; i < rpts.length; i++) {
      const a = rpts[i - 1], b = rpts[i], dy = b.y - a.y, s = (i % 2 ? 1 : -1) * k;
      const sd = `M${a.x.toFixed(1)} ${a.y.toFixed(1)} C${(a.x + s).toFixed(1)} ${(a.y + dy * .32).toFixed(1)} ${(b.x - s).toFixed(1)} ${(b.y - dy * .32).toFixed(1)} ${b.x.toFixed(1)} ${b.y.toFixed(1)}`;
      const mk = (cls, host) => { const p = document.createElementNS(NS, 'path'); p.setAttribute('class', cls); p.setAttribute('d', sd); p.style.visibility = 'hidden'; host.appendChild(p); return p; };
      const shade = mk('shade', gShade), live = mk('live', gLive), len = live.getTotalLength();
      shade.style.strokeDasharray = live.style.strokeDasharray = len;
      segs.push({ shade, live, len, from: RL, state: -1 });
      RL += len;
    }
    // Sample the curve in plain arithmetic instead of asking the DOM 480 times (getPointAtLength is slow, and this runs on every resize).
    // y only ever increases along the thread, so (y, length) pairs are enough to turn a scroll position into a drawn length.
    samples = []; sampleLen = [];
    let acc = 0, px = rpts[0].x, py = rpts[0].y;
    samples.push(py); sampleLen.push(0);
    for (let i = 1; i < rpts.length; i++) {
      const a = rpts[i - 1], b = rpts[i], dy = b.y - a.y, s = (i % 2 ? 1 : -1) * k;
      const x1 = a.x + s, y1 = a.y + dy * .32, x2 = b.x - s, y2 = b.y - dy * .32;
      for (let j = 1; j <= SEG; j++) {
        const t = j / SEG, u = 1 - t, w0 = u * u * u, w1 = 3 * u * u * t, w2 = 3 * u * t * t, w3 = t * t * t;
        const x = w0 * a.x + w1 * x1 + w2 * x2 + w3 * b.x, y = w0 * a.y + w1 * y1 + w2 * y2 + w3 * b.y;
        acc += Math.hypot(x - px, y - py); px = x; py = y;
        samples.push(y); sampleLen.push(acc);
      }
    }
    const fit = acc ? RL / acc : 1;               // the polyline is a hair shorter than the curve: scale it to the browser's own length
    for (let i = 0; i < sampleLen.length; i++) sampleLen[i] *= fit;
    paintRail(true);
  }
  const lenAtY = y => {
    if (y <= samples[0]) return 0;
    if (y >= samples[samples.length - 1]) return RL;
    let lo = 0, hi = samples.length - 1;
    while (hi - lo > 1) { const mid = (lo + hi) >> 1; samples[mid] <= y ? lo = mid : hi = mid; }
    const f = (y - samples[lo]) / (samples[hi] - samples[lo] || 1);
    return sampleLen[lo] + (sampleLen[hi] - sampleLen[lo]) * f;
  };
  const yAtLen = L => {
    let lo = 0, hi = sampleLen.length - 1;
    while (hi - lo > 1) { const mid = (lo + hi) >> 1; sampleLen[mid] <= L ? lo = mid : hi = mid; }
    return samples[lo] ?? 0;
  };
  function swingTag(pin) {
    const t = pin.closest('.sec-head')?.querySelector('.tag');
    if (!t) return;
    t.classList.remove('swing'); void t.offsetWidth; t.classList.add('swing');
  }
  function paintRail(jump) {
    if (!RL) return;
    // the reading line sits at 64% of the viewport, then slides to the bottom edge over the last stretch of the page,
    // so the thread always reaches the door however tall the final screen is
    const room = document.documentElement.scrollHeight - innerHeight - scrollY;
    const end = clamp(1 - room / (innerHeight * .45));
    const targetY = scrollY + innerHeight * (.64 + .34 * end) - pageTop;
    const target = reduce() ? RL : lenAtY(targetY);
    drawn = (jump || reduce()) ? target : lerp(drawn, target, .13);
    for (const g of segs) {
      const shown = clamp(drawn - g.from, 0, g.len);
      if (shown >= g.len) { if (g.state !== 2) { g.state = 2; g.shade.style.visibility = g.live.style.visibility = ''; g.shade.style.strokeDashoffset = g.live.style.strokeDashoffset = 0; } }
      else if (shown <= 0) { if (g.state !== 0) { g.state = 0; g.shade.style.visibility = g.live.style.visibility = 'hidden'; } }
      else { g.state = 1; g.shade.style.visibility = g.live.style.visibility = ''; g.shade.style.strokeDashoffset = g.live.style.strokeDashoffset = g.len - shown; }
    }
    const dy = yAtLen(drawn);
    rpts.forEach(p => {
      const on = dy >= p.y - 3 || reduce();
      if (p.el.classList.contains('pin')) {
        const was = p.el.classList.contains('on');
        p.el.classList.toggle('on', on);
        if (on && !was && !jump && !reduce()) swingTag(p.el);
      }
      else if (p.el.id === 'door' && on && !foundDoor) { foundDoor = true; p.el.classList.add('found'); }
    });
    if (Math.abs(target - drawn) > .6) railRaf = requestAnimationFrame(() => { railRaf = 0; paintRail(); });
  }
  const kickRail = () => { if (!railRaf) railRaf = requestAnimationFrame(() => { railRaf = 0; paintRail(); }); };
  addEventListener('scroll', () => { onScrollBar(); trackDepth(); kickRail(); }, { passive: true });

  /* ------------------------------------------------------------ once-only moments, when they come into view */
  function onSee(el, fn, th = .4) {
    if (!el) return;
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { io.disconnect(); fn(e.target); } }), { threshold: th });
    io.observe(el);
  }
  function countUp(el) {
    if (reduce()) return;
    const end = +el.dataset.count, pre = el.dataset.prefix || '', suf = el.dataset.suffix || '';
    el.dataset.seen = '1';
    const t0 = performance.now(), dur = 1400;
    const step = t => { const p = clamp((t - t0) / dur), e = 1 - Math.pow(1 - p, 4); el.textContent = pre + Math.round(end * e) + suf; if (p < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }
  $$('[data-count]').forEach(el => onSee(el, countUp, .6));
  $$('.sh').forEach(h => onSee(h, e => e.classList.add('in'), .25));
  onSee($('#print'), el => el.classList.add('play'), .35);
  {
    // the print card turns over: a click, Enter or Space
    const pc = $('#print');
    if (pc) {
      const front = pc.querySelector('.pc-front'), back = pc.querySelector('.pc-back');
      const flip = () => { const on = pc.classList.toggle('flipped'); pc.setAttribute('aria-pressed', String(on)); front.setAttribute('aria-hidden', String(on)); back.setAttribute('aria-hidden', String(!on)); };
      pc.addEventListener('click', flip);
      pc.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); flip(); } });
    }
  }
  onSee($('#ex1'), el => el.classList.add('play'), .35);
  $$('.stamp--sm').forEach(el => onSee(el, e => e.classList.add('play'), .6));
  $$('.wr').forEach(el => onSee(el, e => e.classList.add('play'), .8));
  $$('.marker, .pct, .rank').forEach(el => onSee(el.closest('.ev'), () => {
    if (reduce()) return;
    const fin = el.dataset.p;
    el.style.transition = 'none'; el.style.setProperty('--p', '0%');
    el.querySelectorAll('i,b').forEach(n => n.style.transition = 'none');
    void el.offsetWidth;
    el.style.transition = ''; el.querySelectorAll('i,b').forEach(n => n.style.transition = '');
    requestAnimationFrame(() => el.style.setProperty('--p', fin));
  }, .5));

  /* ------------------------------------------------------------ case 001: sources into one desk */
  const forge = $('.ex-forge');
  (forge ? $$('.chip', forge) : []).forEach(c => {
    const on = () => { forge.dataset.hot = c.dataset.s; };
    const off = () => { delete forge.dataset.hot; };
    c.addEventListener('mouseenter', on); c.addEventListener('mouseleave', off);
    c.addEventListener('click', () => { forge.dataset.hot === c.dataset.s ? off() : on(); });
  });

  /* ------------------------------------------------------------ case 002: three views of one analysis */
  const ex2 = $('#ex2'), tabs = ex2 ? $$('[role=tab]', ex2) : [], panels = ex2 ? $$('[role=tabpanel]', ex2) : [], cap = $('#cap2');
  let tabRun = 0;
  function selectTab(i, focus) {
    const cur = panels.findIndex(p => !p.hidden);
    tabs.forEach((t, j) => { t.setAttribute('aria-selected', j === i); t.tabIndex = j === i ? 0 : -1; });
    cap.textContent = panels[i].dataset.cap;
    if (focus) tabs[i].focus();
    const show = () => panels.forEach((p, j) => {
      p.classList.remove('out', 'in'); p.hidden = j !== i;
      if (j === i && cur !== i && !reduce()) { void p.offsetWidth; p.classList.add('in'); }
    });
    if (cur === i) return;
    if (reduce() || cur < 0) { show(); return; }
    // the old view fades out, then the new one comes in: no hard swap
    const run = ++tabRun;
    panels[cur].classList.add('out');
    setTimeout(() => { if (run === tabRun) show(); }, 150);
  }
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => selectTab(i));
    t.addEventListener('keydown', e => {
      const n = tabs.length;
      const to = { ArrowRight: (i + 1) % n, ArrowLeft: (i + n - 1) % n, Home: 0, End: n - 1 }[e.key];
      if (to !== undefined) { e.preventDefault(); selectTab(to, true); }
    });
  });
  function say(q) {
    const [name, ...rest] = q.dataset.t.split(': ');
    const b = document.createElement('b'); b.textContent = name + ': ';
    cap.replaceChildren(b, document.createTextNode(rest.join(': ')));
  }
  (ex2 ? $$('.q', ex2) : []).forEach(q => {
    const panel = q.closest('[role=tabpanel]');
    const show = () => { $$('.q', panel).forEach(o => o.classList.toggle('on', o === q)); say(q); };
    const hide = () => { q.classList.remove('on'); cap.textContent = panel.dataset.cap; };
    q.addEventListener('mouseenter', show); q.addEventListener('focus', show);
    q.addEventListener('mouseleave', hide); q.addEventListener('blur', hide);
    q.addEventListener('click', show);
    q.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); show(); } });
  });

  /* ------------------------------------------------------------ case 003: the moment it knows */
  const ex3 = $('.ex-crash'), trace = ex3 && $('.trace', ex3), route = $('#route'), rider = ex3 && $('.rider', ex3), sosG = ex3 && $('.sos', ex3), hits = ex3 ? $$('.hit', ex3) : [];
  const st3 = $('#st3'), stTxt = $('#stTxt'), replay = $('#replay');
  const fs = ex3 ? +ex3.dataset.fs : 0, RLEN = route ? route.getTotalLength() : 0;
  const msgs = { riding: 'Riding. Watching GPS and motion.', impact: 'Impact detected.', sos: 'SOS alert sent.' };
  const setS = s => { st3.dataset.s = s; stTxt.textContent = msgs[s]; };
  function crashFinal() {
    trace.style.strokeDashoffset = 0;
    const p = route.getPointAtLength(RLEN);
    rider.setAttribute('cx', p.x); rider.setAttribute('cy', p.y);
    sosG.style.opacity = 1; hits.forEach(h => h.style.opacity = 1); setS('sos');
  }
  let crashBusy = false;
  function crashPlay() {
    if (crashBusy) return;
    if (reduce()) { crashFinal(); return; }
    crashBusy = true; replay.disabled = true;
    sosG.style.opacity = 0; hits.forEach(h => h.style.opacity = 0);
    trace.style.strokeDashoffset = 1; setS('riding');
    const D = 4600, t0 = performance.now(); let phase = 0;
    const step = now => {
      const p = clamp((now - t0) / D);
      trace.style.strokeDashoffset = 1 - p;
      const pt = route.getPointAtLength(RLEN * clamp(p / fs));
      rider.setAttribute('cx', pt.x); rider.setAttribute('cy', pt.y);
      if (p >= fs && phase < 1) { phase = 1; setS('impact'); hits.forEach(h => h.style.opacity = 1); }
      if (p >= fs + .06 && phase < 2) {
        phase = 2; setS('sos'); sosG.style.opacity = 1;
        $$('.ring', sosG).forEach((r, i) => r.animate([{ transform: 'scale(.3)', opacity: 0 }, { transform: 'scale(1)', opacity: +r.getAttribute('opacity') }], { duration: 700, delay: i * 150, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'backwards' }));
      }
      if (p < 1) requestAnimationFrame(step); else { crashBusy = false; replay.disabled = false; }
    };
    requestAnimationFrame(step);
  }
  const wide = matchMedia('(min-width:1061px)');
  function crashStill(p) {
    if (crashBusy) return;
    trace.style.strokeDashoffset = 1 - p;
    const pt = route.getPointAtLength(RLEN * clamp(p / fs));
    rider.setAttribute('cx', pt.x); rider.setAttribute('cy', pt.y);
    sosG.style.opacity = 0; hits.forEach(h => h.style.opacity = 0); setS('riding');
  }
  onSee($('#ex3'), () => { if (!wide.matches) crashPlay(); }, .55);
  if (replay) replay.addEventListener('click', crashPlay);

  /* ------------------------------------------------------------ the findings drive the exhibits (wide screens; narrower ones show the exhibit first, then the list) */
  const badge = ex2 && $('.badge', ex2);
  // which exhibit a case carries decides how its findings drive it (a case with a plain screenshot has nothing to drive)
  const onStep = {
    forgesolve: i => { i === 0 ? forge.dataset.hot = 'cf' : delete forge.dataset.hot; },
    restaurant: i => { selectTab(Math.min(i, 2)); badge.classList.toggle('hot', i === 3); },
    rescuel: i => { if (i === 0) crashStill(.34); else if (i === 1) crashPlay(); else if (!crashBusy) crashFinal(); }
  };
  $$('.case').forEach(c => {
    const kind = c.dataset.ex, steps = $$('.step', c);
    let cur = -1;
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting || !wide.matches) return;
      const i = +e.target.dataset.i;
      if (i === cur) return;
      cur = i;
      steps.forEach((s, j) => s.classList.toggle('on', j === i));
      c.dataset.step = i;
      onStep[kind] && onStep[kind](i);
    }), { rootMargin: '-40% 0px -40% 0px' });
    steps.forEach(s => io.observe(s));
  });
  if (wide.matches) { if (ex3) crashStill(.34); if (forge) forge.dataset.hot = 'cf'; }

  /* ------------------------------------------------------------ the sealed folder */
  const toast = $('#toast'); let toastT = 0;
  function say2(msg) { toast.textContent = msg; toast.classList.add('show'); clearTimeout(toastT); toastT = setTimeout(() => toast.classList.remove('show'), 3600); }
  $('#sealed').addEventListener('click', () => say2('Sealed. The key is small and red. Look closer.'));

  /* ------------------------------------------------------------ toolkit filter */
  const kit = $('#kit');
  $$('#kitPick button').forEach(b => b.addEventListener('click', () => {
    $$('#kitPick button').forEach(o => o.setAttribute('aria-pressed', o === b));
    b.dataset.f ? kit.dataset.f = b.dataset.f : delete kit.dataset.f;
  }));

  /* ------------------------------------------------------------ palace walk */
  const plan = $('#plan'), rooms = $$('#palace-rooms .room'), pace = $('#pace'), walkBtn = $('#walk'), walkSay = $('#walkSay');
  const rel = el => { const a = plan.getBoundingClientRect(), r = el.getBoundingClientRect(); return [r.left - a.left + r.width / 2, r.top - a.top + r.height / 2]; };
  let walking = false;
  async function walk() {
    if (walking) return;
    const names = rooms.map(r => $('h3', r).textContent);
    if (reduce()) { walkSay.textContent = 'The walk: ' + names.join(', then ') + '.'; return; }
    walking = true; walkBtn.disabled = true;
    const narrow = innerWidth <= 760;
    const e = $('.enter', rooms[0]).getBoundingClientRect(), a = plan.getBoundingClientRect();
    const start = [e.left - a.left + e.width / 2, e.top - a.top + e.height / 2 + (narrow ? -34 : 34)];
    const pts = [start, ...rooms.map(rel)];
    pace.style.opacity = 1;
    let prev = start;
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i];
      const anim = pace.animate([{ transform: `translate(${prev[0]}px,${prev[1]}px)` }, { transform: `translate(${p[0]}px,${p[1]}px)` }],
        { duration: i === 0 ? 1 : (i === 1 ? 800 : 950), easing: 'cubic-bezier(.5,0,.25,1)', fill: 'forwards' });
      await anim.finished;
      prev = p;
      if (i > 0) {
        rooms.forEach((r, j) => r.classList.toggle('here', j === i - 1));
        walkSay.textContent = `${i}. ${names[i - 1]}.`;
        await sleep(420);
      }
    }
    await sleep(500);
    pace.getAnimations().forEach(x => x.cancel()); pace.style.opacity = 0;
    rooms.forEach(r => r.classList.remove('here'));
    walking = false; walkBtn.disabled = false;
  }
  walkBtn.addEventListener('click', walk);
  onSee($('#plan'), () => setTimeout(walk, 500), .75);

  /* ------------------------------------------------------------ Case 000: a cold read from what this page can see */
  const dwell = {}; const entered = {};
  $$('.case').forEach(c => {
    const n = c.id.replace('case-00', '');
    new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) entered[n] = performance.now();
      else if (entered[n]) { dwell[n] = (dwell[n] || 0) + performance.now() - entered[n]; entered[n] = 0; }
    }), { threshold: .55 }).observe(c);
  });
  let maxDepth = 0;
  function trackDepth() { maxDepth = Math.max(maxDepth, (scrollY + innerHeight) / document.documentElement.scrollHeight); }
  const TITLES = {{TITLES}};
  const LIKES = {{LIKES}};
function coldRead() {
  const now = new Date(), h = now.getHours();
  const time = now.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  const onPage = Math.round(performance.now() / 1000);
  const dur = onPage < 90 ? `${onPage} seconds` : `${Math.round(onPage / 60)} minutes`;
  const coarse = matchMedia('(pointer: coarse)').matches;
  let lang = navigator.language || 'en';
  try { lang = new Intl.DisplayNames([lang], { type: 'language' }).of(lang) || lang; } catch { /* unknown language code: keep it as is */ }
  const longest = Object.entries(dwell).sort((a, b) => b[1] - a[1])[0];
  const depth = Math.round(clamp(maxDepth) * 100);
  const obs = [
    `It is ${time} where you are.`,
    `The page is in the ${isDark() ? 'night' : 'day'} file.`,
    coarse ? `You are on a touchscreen, ${innerWidth}px wide.` : `You are using a pointer, in a window ${innerWidth}px wide.`,
    `You have been here for ${dur} and read ${depth}% of the file.`,
    longest && longest[1] > 2500 ? `You stayed longest on Case 00${longest[0]}, ${TITLES[longest[0]]}.` : 'You have not stopped for long on any case yet.',
    `Your browser speaks ${lang}.`
  ];
  const ded = [];
  if (h < 5) ded.push('The small hours. People who read portfolios now usually have a project of their own that they are avoiding. I will not ask which.');
  else if (h < 12) ded.push('Morning. Either you are hiring, or you are putting off the first task of the day. Both are respectable.');
  else if (h < 17) ded.push('Daytime, between other things. A tab you meant to close, and have not. Keep it.');
  else if (h < 21) ded.push('Evening. The work is done and you are still looking at other people’s work. A good sign.');
  else ded.push('Late. You are either very curious or very close to a deadline.');
  if (longest && longest[1] > 2500) ded.push(LIKES[longest[0]]);
  ded.push(depth < 45 ? 'You have not reached the evidence yet. That is where the numbers are.' : depth > 88 ? 'You read nearly to the end. That is rarer than it should be.' : 'You read with some patience. It shows.');
  return { obs, ded };
}

/* ------------------------------------------------------------ Case 000, inline: the redaction bars lift to show what this page noticed about you */
const cs = $('#coldSheet'), csGo = $('#coldGo'), csObs = $('#coldObs'), csDed = $('#coldDed');
function runCold() {
  const { obs, ded } = coldRead();
  const items = $$('li', csObs);
  items.forEach((li, i) => { li.classList.remove('on'); li.style.setProperty('--w', '100%'); $('.t', li).textContent = obs[i] || ''; });
  csDed.hidden = true;
  csDed.replaceChildren(...ded.map(t => { const p = document.createElement('p'); p.className = 'wr'; p.textContent = t; return p; }));
  csGo.textContent = 'Reading'; csGo.disabled = true;
  const gap = reduce() ? 0 : 640;
  items.forEach((li, i) => setTimeout(() => li.classList.add('on'), 200 + i * gap));
  setTimeout(() => {
    csDed.hidden = false;
    $$('.wr', csDed).forEach((p, i) => { p.style.setProperty('--d', (i * .8) + 's'); p.classList.remove('play'); void p.offsetWidth; p.classList.add('play'); });
    csGo.textContent = 'Read me again'; csGo.disabled = false; cs.dataset.state = 'read';
  }, 200 + items.length * gap + 250);
}
csGo.addEventListener('click', runCold);

const dlg = $('#c0');
function openC0() {
  if (dlg.open) return;
  const { obs, ded } = coldRead();
  $('#c0obs').replaceChildren(...obs.map(t => { const li = document.createElement('li'); li.textContent = t; return li; }));
  $('#c0ded').replaceChildren(...ded.map(t => { const p = document.createElement('p'); p.textContent = t; return p; }));
  document.body.style.overflow = 'hidden';
  dlg.showModal();
}
dlg.addEventListener('close', () => { document.body.style.overflow = ''; if (location.hash === '#case-000') history.replaceState(null, '', location.pathname + location.search); });
dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
$('#c0x').addEventListener('click', () => dlg.close());
$('#door').addEventListener('click', openC0);
addEventListener('hashchange', () => { if (location.hash === '#case-000') openC0(); });

/* ------------------------------------------------------------ smooth anchors: an eased glide down the thread */
let gid = 0, gActive = 0;
['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(ev => addEventListener(ev, () => { gActive = 0; }, { passive: true }));
function glide(to, ms) {
  const from = scrollY, dist = to - from, id = (gActive = ++gid), t0 = performance.now();
  const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const step = now => {
    if (gActive !== id) return;
    const t = clamp((now - t0) / ms);
    scrollTo({ top: from + dist * ease(t), behavior: 'instant' });
    t < 1 ? requestAnimationFrame(step) : (gActive = 0);
  };
  requestAnimationFrame(step);
}
document.addEventListener('click', e => {
  if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const a = e.target.closest('a[href^="#"]');
  if (!a) return;
  let id; try { id = decodeURIComponent(a.getAttribute('href').slice(1)); } catch { return; }
  const PJ = window.PJTour;
  if (PJ && id === 'main') {   // the skip link goes straight there, not through the film
    e.preventDefault(); const m = $('#main');
    scrollTo({ top: m.getBoundingClientRect().top + scrollY, behavior: 'instant' });
    m.setAttribute('tabindex', '-1'); m.focus({ preventScroll: true }); return;
  }
  const el = id && id !== 'main' && id !== 'case-000' && document.getElementById(id);
  if (!el) return;
  e.preventDefault();
  let top = clamp(el.getBoundingClientRect().top + scrollY - 84, 0, document.documentElement.scrollHeight - innerHeight);
  if (PJ && id === 'top') top = PJ.endY();   // "back to the top" means the case file, not a replay of the film
  if (PJ && scrollY < PJ.endY() - 4 && top >= PJ.endY() - 2) {   // links never fast-forward the film
    scrollTo({ top, behavior: 'instant' });
    history.replaceState(null, '', '#' + id); el.setAttribute('tabindex', '-1'); el.focus({ preventScroll: true }); return;
  }
  const done = () => { history.replaceState(null, '', '#' + id); el.setAttribute('tabindex', '-1'); el.focus({ preventScroll: true }); };
  if (reduce()) { scrollTo({ top, behavior: 'instant' }); done(); return; }
  glide(top, 520 + Math.min(1100, Math.abs(top - scrollY) * .22));
  setTimeout(done, 80);
});

/* ------------------------------------------------------------ the witnesses: live figures
   The page reads stats.json (refreshed on a schedule by scripts/fetch_stats.py) and, where the host allows it,
   asks Codeforces directly. Anything that cannot be reached falls back to the figures last verified by hand. */
const CFG = (() => { try { return JSON.parse($('#cfg').textContent); } catch { return {}; } })();
const SEED = JSON.parse($('#stats-seed').textContent);
const H = CFG.handles || {};
const okHandle = v => typeof v === 'string' && /^[\w.-]{1,40}$/.test(v) && !/^YOUR_/i.test(v);
const PROFILE = { lc: ['leetcode', 'https://leetcode.com/u/'], cf: ['codeforces', 'https://codeforces.com/profile/'], cc: ['codechef', 'https://www.codechef.com/users/'] };
$$('[data-h]').forEach(a => { const [k, base] = PROFILE[a.dataset.h] || []; if (k && okHandle(H[k])) a.href = base + encodeURIComponent(H[k]); });

const fmtN = n => Number(n).toLocaleString('en-US');
const cap1 = w => w ? w[0].toUpperCase() + w.slice(1) : w;
const num = v => (typeof v === 'number' && Number.isFinite(v)) ? v : null;
const ago = iso => {
  const sec = Math.max(0, (Date.now() - Date.parse(iso)) / 1000);
  if (!(sec >= 0)) return 'a while ago';
  if (sec < 90) return 'just now';
  const m = Math.round(sec / 60); if (m < 60) return m + ' minutes ago';
  const h = Math.round(m / 60); if (h < 36) return h + (h === 1 ? ' hour ago' : ' hours ago');
  return Math.round(h / 24) + ' days ago';
};
async function getJSON(url, ms = 7000) {
  const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), ms);
  try { const r = await fetch(url, { signal: ctl.signal }); if (!r.ok) throw new Error('HTTP ' + r.status); return await r.json(); }
  finally { clearTimeout(t); }
}
async function liveCF(handle) {
  const base = 'https://codeforces.com/api/';
  const info = await getJSON(base + 'user.info?handles=' + encodeURIComponent(handle));
  const hist = await getJSON(base + 'user.rating?handle=' + encodeURIComponent(handle));
  if (info.status !== 'OK' || hist.status !== 'OK') throw new Error('Codeforces said no');
  const u = info.result[0] || {}, last = hist.result[hist.result.length - 1];
  if (num(u.rating) === null) throw new Error('unrated');
  return {
    rating: u.rating, maxRating: num(u.maxRating), rank: u.rank || null, maxRank: u.maxRank || null, contests: hist.result.length,
    last: last ? { name: String(last.contestName), change: last.newRating - last.oldRating, at: new Date(last.ratingUpdateTimeSeconds * 1000).toISOString() } : null,
    updated: new Date().toISOString()
  };
}

/* a number that rolls to its new value once it has already counted up; before that, the first view does the counting */
function setNum(el, to) {
  const from = parseFloat(el.textContent) || 0;
  el.dataset.count = to;
  if (from === to) return;
  if (reduce() || !el.dataset.seen) { el.textContent = to; return; }
  const t0 = performance.now(), dur = 1100;
  const step = now => { const t = clamp((now - t0) / dur), e = 1 - Math.pow(1 - t, 3); el.textContent = Math.round(lerp(from, to, e)); if (t < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step);
}
function note(row, sel, text) { const n = $(sel, row); if (!n) return; n.hidden = !text; if (n.textContent !== (text || '')) n.textContent = text || ''; }

const CF_EDGES = [800, 1200, 1400, 1600, 1900], CF_NAMES = ['Newbie', 'Pupil', 'Specialist', 'Expert'];
function applyCF(c) {
  const row = $('[data-live=cf]');
  if (!row || !c || num(c.rating) === null) return;
  const r = Math.round(num(c.maxRating) !== null ? Math.max(c.rating, c.maxRating) : c.rating);
  setNum($('.num', row), r);
  let bi = 0; CF_EDGES.slice(0, 4).forEach((e, i) => { if (r >= e) bi = i; });
  $$('.bands span', row).forEach((b, i) => b.classList.toggle('on', i === bi));
  const p = (clamp((r - 800) / 1100) * 100).toFixed(2) + '%', mk = $('.marker', row);
  mk.dataset.p = p; mk.style.setProperty('--p', p);
  $('.gauge', row).setAttribute('aria-label', r >= 1900
    ? `Codeforces rating ${r}, above the Expert band, which ends at 1899.`
    : `Codeforces rating ${r}, in the ${CF_NAMES[bi]} band, ${bi === 0 ? 'which ends at 1199' : `which runs from ${CF_EDGES[bi]} to ${CF_EDGES[bi + 1] - 1}`}.`);
  // observed (plain facts, from the API) and deduced (one dry line, derived from them)
  const bits = [];
  if (num(c.maxRating) !== null) bits.push(`Peak ${c.maxRating}${typeof c.maxRank === 'string' && c.maxRank ? ' (' + cap1(c.maxRank) + ')' : ''}.`);
  if (num(c.contests) !== null) bits.push(`${c.contests} rated contests.`);
  if (c.last && num(c.last.change) !== null) bits.push(`Last: ${c.last.name}, ${c.last.change > 0 ? '+' : ''}${c.last.change}, ${ago(c.last.at)}.`);
  note(row, '[data-obs]', bits.join(' '));
  let ded = '';
  if (c.last && num(c.last.change) !== null) {
    const atPeak = num(c.maxRating) !== null && r >= c.maxRating;
    ded = c.last.change > 0 ? (atPeak ? 'At its peak. Not an accident.' : 'Moving up.') : c.last.change < 0 ? 'A dip. The next round decides.' : 'Steady.';
  }
  note(row, '[data-ded]', CFG.deductions === false ? '' : ded);
}
function applyLC(l) {
  const row = $('[data-live=lc]');
  if (!row || !l || num(l.rating) === null) return;
  const r = Math.round(num(l.maxRating) !== null ? Math.max(l.rating, l.maxRating) : l.rating);
  setNum($('.num', row), r);
  let label = `LeetCode rating ${r}.`;
  const pc = $('.pct', row), known = num(l.topPercentage) !== null;
  pc.classList.toggle('unknown', !known);          // a fresh rating without a percentile must not sit beside an old percentile
  if (known) {
    const t = +l.topPercentage.toFixed(2), p = (clamp((100 - t) / 100) * 100).toFixed(2) + '%';
    pc.dataset.p = p; pc.style.setProperty('--p', p); $('em', pc).textContent = `top ${t} percent`;
    label = `LeetCode rating ${r}, top ${t} percent of rated participants.`;
  }
  $('.gauge', row).setAttribute('aria-label', label);
  const bits = [];
  if (num(l.contests) !== null) bits.push(`${l.contests} contests attended.`);
  if (num(l.globalRanking) !== null && num(l.totalParticipants) !== null) bits.push(`Global rank ${fmtN(l.globalRanking)} of ${fmtN(l.totalParticipants)}.`);
  if (num(l.solved) !== null) bits.push(`${fmtN(l.solved)} problems solved on the platform.`);
  note(row, '[data-obs]', bits.join(' '));
  note(row, '[data-ded]', '');
}

const sync = $('#sync'), syncT = $('#syncT'), syncN = $('#syncN'), cup = $('#cup');
const TEA = { loading: "kettle's on", warm: 'still warm', cool: 'cooling', cold: 'gone cold' };
function setSync(state, text) {
  sync.dataset.state = state; syncN.textContent = TEA[state];
  if (syncT.textContent !== text) syncT.textContent = text;
}
const join2 = a => a.length < 2 ? a.join('') : a.join(' and ');
let syncBusy = false;
async function refresh(manual) {
  if (syncBusy) return;
  syncBusy = true; cup.setAttribute('aria-disabled', 'true');
  try { await refreshInner(manual); } catch (err) { console.warn('refresh failed', err); setSync('cold', 'Figures as last verified by hand.'); }
  finally { syncBusy = false; setTimeout(() => cup.removeAttribute('aria-disabled'), manual ? 8000 : 0); }
}
async function refreshInner(manual) {
  const t0 = performance.now();
  setSync('loading', manual ? 'Asking them again.' : 'The kettle is on. Asking the witnesses.');
  const data = JSON.parse(JSON.stringify(SEED)), via = { codeforces: 'seed', leetcode: 'seed' };
  let tried = false, silent = false;
  if (CFG.statsUrl) {                                     // 1. the file the scheduled script keeps fresh
    tried = true;
    try {
      const f = await getJSON(CFG.statsUrl + '?v=' + (manual ? Date.now() : Math.floor(Date.now() / 6e5)));
      ['codeforces', 'leetcode'].forEach(k => {
        if (f && f[k] && num(f[k].rating) !== null) { data[k] = Object.assign(data[k], f[k]); if (f[k].updated) via[k] = 'file'; }
      });
    } catch { silent = true; }
  }
  if (CFG.directCodeforces !== false && okHandle(H.codeforces)) {   // 2. Codeforces itself, if this host lets the page ask
    tried = true;
    try { Object.assign(data.codeforces, await liveCF(H.codeforces)); via.codeforces = 'direct'; } catch { silent = silent || via.codeforces === 'seed'; }
  }
  try { applyCF(data.codeforces); applyLC(data.leetcode); } catch (err) { console.warn('stats not applied', err); }
  const wait = 900 - (performance.now() - t0); if (wait > 0) await sleep(wait);
  const names = { codeforces: 'Codeforces', leetcode: 'LeetCode' };
  const fresh = Object.keys(via).filter(k => via[k] !== 'seed'), cold = Object.keys(via).filter(k => via[k] === 'seed');
  if (!fresh.length) {
    setSync('cold', tried && silent && okHandle(H.codeforces) ? 'The witnesses did not answer. Figures as last verified by hand.' : 'Figures as last verified by hand.');
  } else {
    const newest = Math.max(...fresh.map(k => Date.parse(data[k].updated)));
    const hours = (Date.now() - newest) / 36e5;
    const text = cold.length
      ? `${join2(fresh.map(k => names[k]))} asked ${ago(new Date(newest).toISOString())}. ${join2(cold.map(k => names[k]))} stayed silent, so its last figure stands.`
      : `${join2(fresh.map(k => names[k]))}, asked ${ago(new Date(newest).toISOString())}.`;
    setSync(hours < 24 ? 'warm' : hours < 72 ? 'cool' : 'cold', text);
  }
}
cup.addEventListener('click', () => { if (!syncBusy && !cup.hasAttribute('aria-disabled')) refresh(true); });
refresh(false);
setInterval(() => { if (!document.hidden) refresh(false); }, Math.max(2, +CFG.refreshMinutes || 10) * 60000);

/* ------------------------------------------------------------ boot */
function boot() {
  syncTheme(); onScrollBar(); trackDepth(); drawHero(); layoutRail();
}
let rzT = 0;
const relayout = () => { clearTimeout(rzT); rzT = setTimeout(() => { drawHero(); layoutRail(); placeInk(curSec); }, 90); };
addEventListener('resize', relayout);
new ResizeObserver(relayout).observe(page);
RM.addEventListener?.('change', () => paintRail(true));
// Fonts and the load event both move things, but they usually land together: lay out once now, then once more, coalesced.
let bootRaf = 0;
const bootSoon = () => { cancelAnimationFrame(bootRaf); bootRaf = requestAnimationFrame(boot); };
(document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(bootSoon);
boot();
addEventListener('load', bootSoon);
if (location.hash === '#case-000') setTimeout(openC0, 400);

console.log('%cYou opened the console. Of course you did.', 'font:18px Georgia,serif;color:#B01E2F');
console.log('There is a small red face at the very end of the thread. It opens Case 000.');
}) ();