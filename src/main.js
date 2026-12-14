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

  /* The friends-only switch is a real switch: click it, or focus it and press Enter or Space. The findings still move it as the reader scrolls (step 2 turns it on);
     what the reader does with it wins until the next finding takes over. */
  const fsw = forge && $('.fswitch', forge);
  const forgeSwitch = on => {
    forge.dataset.fo = on ? 'on' : 'off';
    fsw.setAttribute('aria-checked', on);
  };
  if (fsw) {
    fsw.setAttribute('role', 'switch'); fsw.setAttribute('tabindex', '0'); fsw.setAttribute('aria-checked', 'false'); fsw.setAttribute('aria-label', 'Friends only');
    forge.setAttribute('role', 'group');
    const flip = () => {
      const c = forge.closest('.case,[data-step]'), step = c ? +c.dataset.step : 0;
      const isOn = forge.dataset.fo ? forge.dataset.fo === 'on' : step === 2;
      forgeSwitch(!isOn);
    };
    fsw.addEventListener('mousedown', e => e.preventDefault());   // a mouse click never focuses the switch, so no browser focus ring appears; the keyboard still can
    fsw.addEventListener('click', flip);
    fsw.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); flip(); } });
  }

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
  const ex3 = $('.ex-crash'), trace = ex3 && $('.trace', ex3), route = $('#route'), rider = ex3 && $('.rider', ex3), sosG = ex3 && $('.sos', ex3), mapG = ex3 && $('.streets', ex3), hits = ex3 ? $$('.hit', ex3) : [];
  const st3 = $('#st3'), stTxt = $('#stTxt'), replay = $('#replay');
  const fs = ex3 ? +ex3.dataset.fs : 0, RLEN = route ? route.getTotalLength() : 0;
  const msgs = { riding: 'Riding. Watching GPS and motion.', impact: 'Impact detected.', sos: 'SOS alert sent.' };
  const setS = s => { st3.dataset.s = s; stTxt.textContent = msgs[s]; };
  function crashFinal() {
    trace.style.strokeDashoffset = 0;
    const p = route.getPointAtLength(RLEN);
    rider.setAttribute('cx', p.x); rider.setAttribute('cy', p.y);
    sosG.style.opacity = 1; hits.forEach(h => h.style.opacity = 1); mapG.style.opacity = 1; setS('sos');
  }
  let crashBusy = false;
  function crashPlay() {
    if (crashBusy) return;
    if (reduce()) { crashFinal(); return; }
    crashBusy = true; replay.disabled = true;
    sosG.style.opacity = 0; hits.forEach(h => h.style.opacity = 0); mapG.style.opacity = '';
    trace.style.strokeDashoffset = 1; setS('riding');
    const D = 4600, t0 = performance.now(); let phase = 0;
    const step = now => {
      const p = clamp((now - t0) / D);
      trace.style.strokeDashoffset = 1 - p;
      const pt = route.getPointAtLength(RLEN * clamp(p / fs));
      rider.setAttribute('cx', pt.x); rider.setAttribute('cy', pt.y);
      if (p >= fs && phase < 1) { phase = 1; setS('impact'); hits.forEach(h => h.style.opacity = 1); }
      if (p >= fs + .06 && phase < 2) {
        phase = 2; setS('sos'); sosG.style.opacity = 1; mapG.style.opacity = 1;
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
    sosG.style.opacity = 0; hits.forEach(h => h.style.opacity = 0); mapG.style.opacity = ''; setS('riding');
  }
  onSee($('#ex3'), () => { if (!wide.matches) crashPlay(); }, .55);
  if (replay) replay.addEventListener('click', crashPlay);

  /* ------------------------------------------------------------ the findings drive the exhibits (wide screens; narrower ones show the exhibit first, then the list) */
  const badge = ex2 && $('.badge', ex2);
  // which exhibit a case carries decides how its findings drive it (a case with a plain screenshot has nothing to drive)
  const onStep = {
    forgesolve: i => { i === 0 ? forge.dataset.hot = 'cf' : delete forge.dataset.hot; if (fsw) { delete forge.dataset.fo; fsw.setAttribute('aria-checked', i === 2); } },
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
  // The key to Case 000 is the small red face at the very end of the thread, and a visitor who never scrolls that far would never know it was there. So the way to it is laid
  // out in steps: the card itself says the key is small and red; each press on the card says a little more (where it hangs) and the third takes the visitor there;
  // and once the footer has been in view for a moment the face says what it is (a handwritten note and a ring), until it has been opened.
  const door = $('#door'), foot = $('.foot'); let hunt = 0, opened = false, seenT = 0;
  const HINTS = ['Sealed. The key is small and red. Look closer.', 'It hangs where the thread ends: the very bottom of the file.'];
  function showNote() { if (!opened) { foot.classList.add('hint-on'); door.classList.add('nudge'); } }
  $('#sealed').addEventListener('click', () => {
    if (hunt < HINTS.length) { say2(HINTS[hunt++]); return; }
    say2('There. The small red face.');
    door.scrollIntoView({ behavior: reduce() ? 'auto' : 'smooth', block: 'center' });
    setTimeout(showNote, reduce() ? 0 : 900);
  });
  door.addEventListener('click', () => { opened = true; foot.classList.remove('hint-on'); door.classList.remove('nudge'); });
  new IntersectionObserver(es => es.forEach(e => {
    clearTimeout(seenT);
    if (e.isIntersecting && !opened) seenT = setTimeout(showNote, hunt ? 500 : 1800);   // someone already hunting for it gets the answer sooner
  }), { threshold: .6 }).observe(foot);

  /* ------------------------------------------------------------ toolkit filter */
  const kit = $('#kit');
  $$('#kitPick button').forEach(b => b.addEventListener('click', () => {
    $$('#kitPick button').forEach(o => o.setAttribute('aria-pressed', o === b));
    b.dataset.f ? kit.dataset.f = b.dataset.f : delete kit.dataset.f;
  }));

  /* ------------------------------------------------------------ palace walk */
  const plan = $('#plan'), rooms = $$('#palace-rooms .room'), pace = $('#pace'), walkBtn = $('#palace-walk'), walkSay = $('#walkSay');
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

  /* ------------------------------------------------------------ Case 000: a cold read from what this page can see
     Everything here is read from this window and stays in it. The only thing kept is a small note in localStorage (visit count,
     last visit, the score of my own bets), which the visitor can clear from the sheet. */
  const TITLES = {{TITLES}};
  const LIKES = {{LIKES}};

// what the visitor has done on this page so far
const dwell = {}; const entered = {};
$$('.case').forEach(c => {
  const n = c.id.replace('case-00', '');
  // "in view" means more than half of the case, or more than half of the window when the case is taller than the window
  new IntersectionObserver(es => es.forEach(e => {
    const on = e.isIntersecting && (e.intersectionRatio >= .55 || e.intersectionRect.height >= innerHeight * .5);
    if (on) { if (!entered[n]) entered[n] = performance.now(); }
    else if (entered[n]) { dwell[n] = (dwell[n] || 0) + performance.now() - entered[n]; entered[n] = 0; }
  }), { threshold: [0, .2, .4, .55, .8, 1] }).observe(c);
});
let maxDepth = 0;
function trackDepth() { maxDepth = Math.max(maxDepth, (scrollY + innerHeight) / document.documentElement.scrollHeight); }

const sig = { hid: 0, away: 0, awayMs: 0, back: 0, up: 0, counted: false, lastY: scrollY, lastT: 0, dist: 0, act: 0, keys: 0, taps: 0, clicks: 0, hover: {} };
document.addEventListener('visibilitychange', () => {
  if (document.hidden) sig.hid = performance.now();
  else if (sig.hid) { sig.away++; sig.awayMs += performance.now() - sig.hid; sig.hid = 0; }
});
addEventListener('scroll', () => {
  const y = scrollY, t = performance.now(), dy = y - sig.lastY; sig.lastY = y;
  if (t - sig.lastT < 250) { sig.act += t - sig.lastT; sig.dist += Math.abs(dy); }
  sig.lastT = t;
  if (dy < 0) { sig.up -= dy; if (sig.up > 380 && !sig.counted) { sig.back++; sig.counted = true; } }
  else if (dy > 60) { sig.up = 0; sig.counted = false; }
}, { passive: true });
addEventListener('keydown', e => { if (e.key === 'Tab' || e.key.startsWith('Arrow')) sig.keys++; }, { passive: true });
addEventListener('pointerdown', e => { if (e.pointerType === 'touch') sig.taps++; else sig.clicks++; }, { passive: true });
$$('.ctag').forEach(a => {
  const n = a.getAttribute('href').replace('#case-00', ''); let t0 = 0;
  const on = () => { t0 = performance.now(); };
  const off = () => { if (t0) { sig.hover[n] = (sig.hover[n] || 0) + performance.now() - t0; t0 = 0; } };
  ['pointerenter', 'focus'].forEach(ev => a.addEventListener(ev, on));
  ['pointerleave', 'blur'].forEach(ev => a.addEventListener(ev, off));
});

// what is kept between visits: this browser only
const MEM = 'pj-cold';
let mem;
{
  let old = null, again = false;
  try { old = JSON.parse(localStorage.getItem(MEM) || 'null'); again = !!sessionStorage.getItem(MEM); sessionStorage.setItem(MEM, '1'); } catch { /* storage may be blocked */ }
  const t = Date.now();
  mem = old && typeof old === 'object' ? old : { visits: 0, first: t, hit: 0, miss: 0 };
  if (!again) { mem.before = mem.last || 0; mem.visits = (mem.visits || 0) + 1; mem.last = t; }
  else if (mem.before === undefined) mem.before = 0;
}
const saveMem = () => { try { localStorage.setItem(MEM, JSON.stringify(mem)); } catch { /* storage may be blocked */ } };
saveMem();

// how fast the screen redraws: the fastest frames in the first moments, snapped to a real refresh rate
let hz = 0;
{
  const ts = []; const RATES = [48, 60, 72, 75, 90, 100, 120, 144, 165, 240];
  const frame = t => {
    ts.push(t);
    if (ts.length < 150) { requestAnimationFrame(frame); return; }
    const d = ts.slice(1).map((v, i) => v - ts[i]).filter(v => v > 3 && v < 60).sort((a, b) => a - b);
    if (d.length < 40) return;
    const fast = 1000 / d[Math.floor(d.length * .1)], near = RATES.reduce((a, b) => Math.abs(b - fast) < Math.abs(a - fast) ? b : a);
    if (Math.abs(near - fast) / near < .12) hz = near;
  };
  requestAnimationFrame(frame);
}

// what the device volunteers (some of it arrives asynchronously, some only in Chromium)
const dev = { bat: null, uach: null, gpu: undefined };
try { navigator.getBattery && navigator.getBattery().then(b => { dev.bat = b; }, () => { }); } catch { /* not offered */ }
try { navigator.userAgentData && navigator.userAgentData.getHighEntropyValues(['platformVersion', 'model', 'architecture']).then(v => { dev.uach = v; }, () => { }); } catch { /* not offered */ }
function gpuName() {
  if (dev.gpu !== undefined) return dev.gpu;
  dev.gpu = '';
  try {
    const gl = document.createElement('canvas').getContext('webgl'); const x = gl && gl.getExtension('WEBGL_debug_renderer_info');
    if (x) {
      let r = String(gl.getParameter(x.UNMASKED_RENDERER_WEBGL) || '');
      const m = r.match(/^ANGLE \((.*)\)$/); if (m) { const p = m[1].split(', '); r = p.length > 1 ? p[1] : p[0]; }
      r = r.replace(/ANGLE Metal Renderer:\s*/i, '').replace(/Direct3D\d*.*$/i, '').replace(/\(0x[0-9a-f]+\)/ig, '').replace(/Unspecified Version/i, '').replace(/\/PCIe\/SSE2/g, '').replace(/\s+/g, ' ').trim();
      if (r && !/swiftshader|llvmpipe|software|basic render/i.test(r)) dev.gpu = r.slice(0, 42);
    }
  } catch { /* blocked: that is a fair answer too */ }
  return dev.gpu;
}

const ALIAS = { Calcutta: 'Kolkata', Saigon: 'Ho Chi Minh City', Katmandu: 'Kathmandu', Rangoon: 'Yangon', Kiev: 'Kyiv' };
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;
const spanOf = ms => { const s = Math.round(ms / 1000); return s < 90 ? plural(s, 'second', 'seconds') : plural(Math.round(s / 60), 'minute', 'minutes'); };
const longAgo = ms => { const d = ms / 864e5; return d < 1 ? 'earlier today' : d < 2 ? 'yesterday' : d < 14 ? `${Math.round(d)} days ago` : d < 60 ? `${Math.round(d / 7)} weeks ago` : `${Math.round(d / 30)} months ago`; };
function source() {
  let host = ''; try { host = document.referrer ? new URL(document.referrer).hostname.replace(/^www\./, '') : ''; } catch { host = ''; }
  if (!host || host === location.hostname) return { kind: 'none', name: '' };
  const T = [[/mail\.google|gmail/, 'mail', 'Gmail'], [/linkedin|lnkd\.in/, 'work', 'LinkedIn'], [/github/, 'code', 'GitHub'], [/google\.|bing\.|duckduckgo|ecosia|yahoo\./, 'search', 'a search engine'],
  [/^t\.co$|twitter|x\.com/, 'social', 'X'], [/whatsapp|wa\.me|telegram|discord|slack/, 'chat', 'a chat app'], [/reddit|news\.ycombinator|dev\.to|medium\./, 'forum', host]];
  const hit = T.find(([re]) => re.test(host));
  return hit ? { kind: hit[1], name: hit[2] } : { kind: 'other', name: host };
}
function device() {
  const ua = navigator.userAgent, uad = navigator.userAgentData, both = ((uad && uad.platform) || '') + ' ' + ua, u = dev.uach || {};
  const touchy = matchMedia('(pointer: coarse)').matches;
  let os = '';
  if (/iPhone/.test(ua)) os = 'an iPhone';
  else if (/iPad/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)) os = 'an iPad';
  else if (/Android/.test(both)) os = /Mobile/.test(ua) || touchy ? (u.model && u.model.length > 2 ? `an Android phone (${u.model})` : 'an Android phone') : 'an Android tablet';
  else if (/CrOS/.test(ua)) os = 'a Chromebook';
  else if (/Mac/.test(both)) os = u.architecture === 'arm' ? 'a Mac with Apple silicon' : 'a Mac';
  else if (/Windows/.test(both)) os = u.platformVersion && parseInt(u.platformVersion, 10) >= 13 ? 'a Windows 11 machine' : 'a Windows machine';
  else if (/Linux|X11/.test(both)) os = 'a Linux machine';
  const br = /Edg\//.test(ua) ? 'Edge' : /OPR\//.test(ua) ? 'Opera' : /Firefox\//.test(ua) ? 'Firefox' : /Chrome\/|CriOS/.test(ua) ? 'Chrome' : /Safari\//.test(ua) ? 'Safari' : '';
  const g = gpuName(), c = navigator.hardwareConcurrency;
  return { os, br, g, c, phone: /iPhone|Android.*Mobile/.test(ua) || (touchy && innerWidth < 700) };
}

function coldRead() {
  const now = new Date(), h = now.getHours(), day = now.getDay(), weekend = day === 0 || day === 6;
  const time = now.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  const weekday = now.toLocaleDateString([], { weekday: 'long' });
  const onPage = performance.now(), dur = spanOf(onPage);
  const coarse = matchMedia('(pointer: coarse)').matches;
  const depth = Math.round(clamp(maxDepth) * 100);
  const longest = Object.entries(dwell).sort((a, b) => b[1] - a[1])[0];
  const stayed = longest && longest[1] > 2500;
  const src = source(), D = device();
  const sysDark = matchMedia('(prefers-color-scheme: dark)').matches;
  const roam = Object.entries(sig.hover).sort((a, b) => b[1] - a[1])[0];
  const lingered = roam && roam[1] > 1400 ? roam : null;
  const tz = (Intl.DateTimeFormat().resolvedOptions().timeZone || '').split('/').pop().replace(/_/g, ' ');
  const off = -now.getTimezoneOffset(), offTxt = `UTC${off < 0 ? '-' : '+'}${Math.floor(Math.abs(off) / 60)}${Math.abs(off) % 60 ? ':' + String(Math.abs(off) % 60).padStart(2, '0') : ''}`;
  const langs = (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || 'en']).slice(0, 3);
  let names = langs; try { const dn = new Intl.DisplayNames(['en'], { type: 'language', languageDisplay: 'standard' }); names = langs.map(l => dn.of(l) || l); } catch { /* unknown language code: keep it as is */ }
  const dpr = Math.round(devicePixelRatio * 100) / 100;
  const share = Math.round(clamp((innerWidth * innerHeight) / (screen.availWidth * screen.availHeight || 1)) * 100);
  const speed = sig.act > 2000 ? sig.dist / (sig.act / 1000) : 0;
  const bat = dev.bat && Number.isFinite(dev.bat.level) ? dev.bat : null;
  const batPct = bat ? Math.round(bat.level * 100) : 0;
  const wide = matchMedia('(color-gamut: p3)').matches, hdr = matchMedia('(dynamic-range: high)').matches;
  const con = navigator.connection && navigator.connection.effectiveType ? navigator.connection : null;

  // observed: facts, each with the call that gave it away. w is how surprising it is; the seven highest are kept
  const O = {
    time: { w: 10, t: `It is ${time} on a ${weekday}${tz ? `, and your clock is set to ${ALIAS[tz] || tz} (${offTxt})` : ''}.`, how: 'new Date() and Intl.DateTimeFormat().resolvedOptions().timeZone' },
    device: { w: 9, t: D.os ? `You are on ${D.os}${D.br ? `, in ${D.br}` : ''}${D.c ? `, with ${D.c} cores` : ''}${D.g ? `, and the graphics chip calls itself ${D.g}` : ''}.` : `You are in ${D.br || 'a browser I could not place'}.`, how: 'navigator.userAgentData, navigator.hardwareConcurrency and the WebGL renderer string' },
    window: { w: 4, t: coarse ? `You are on a touchscreen, ${innerWidth}px wide.` : `You are using a pointer, in a window ${innerWidth}px wide.`, how: "matchMedia('(pointer: coarse)') and window.innerWidth" },
    lang: { w: names.length > 1 ? 3 : 2, t: names.length > 1 ? `Your browser speaks ${names[0]} and offers ${names.slice(1).join(' and ')} as well.` : `Your browser speaks ${names[0]}.`, how: 'navigator.languages' },
    display: (hz >= 90 || (wide && hdr)) && { w: hz >= 90 ? 8 : 5, t: hz >= 90 ? `Your screen redraws ${hz} times a second. Most screens manage 60.` : 'Your display shows wide-gamut colour and HDR, which most screens cannot.', how: hz >= 90 ? 'the gaps between requestAnimationFrame callbacks' : "matchMedia('(color-gamut: p3)') and matchMedia('(dynamic-range: high)')" },
    theme: { w: sysDark !== isDark() ? 8 : 5, t: sysDark !== isDark() ? `Your system asks for ${sysDark ? 'dark' : 'light'}, and you chose the ${isDark() ? 'night' : 'day'} file anyway.` : `Your system prefers ${sysDark ? 'dark' : 'light'}, and the page is in the ${isDark() ? 'night' : 'day'} file.${reduce() ? ' You also asked for less motion, and the page listened.' : ''}`, how: "matchMedia('(prefers-color-scheme: dark)') and the theme you toggled" },
    focus: { w: onPage > 20000 ? 7 : 4, t: `You have been here ${dur} and read ${depth}% of the file.${stayed ? ` You stayed longest on Case 00${longest[0]}, ${TITLES[longest[0]]}.` : ' You have not stopped for long on any case yet.'}`, how: 'performance.now(), your scroll position and an IntersectionObserver on each case' },
    src: src.kind === 'none' ? { w: 3, t: 'No page sent you here: a link pasted into a message, a bookmark, or an address typed by hand.', how: 'document.referrer, which was empty' } : { w: 8, t: `You arrived from ${src.name}.`, how: 'document.referrer' },
    hover: lingered && { w: 9, t: `Before you pressed anything, your pointer rested on Case 00${lingered[0]} for ${spanOf(lingered[1])}.`, how: 'pointerenter and pointerleave on the case tags' },
    away: sig.away > 0 && { w: 8, t: `You left this tab ${plural(sig.away, 'time', 'times')}, for ${spanOf(sig.awayMs)} in all, and came back.`, how: "document.addEventListener('visibilitychange')" },
    bat: bat && { w: 8, t: `Your battery is at ${batPct}%${bat.charging ? ' and charging' : ' and not charging'}${!bat.charging && Number.isFinite(bat.dischargingTime) && bat.dischargingTime > 0 ? `, with about ${Math.floor(bat.dischargingTime / 3600)} h ${Math.round(bat.dischargingTime % 3600 / 60)} min left` : ''}.`, how: 'navigator.getBattery()' },
    net: con && { w: 4, t: `Your connection reports ${con.effectiveType}${con.downlink ? `, about ${con.downlink} Mbit/s` : ''}${con.saveData ? ', with data saver on' : ''}.`, how: 'navigator.connection' },
    style: (sig.dist > 3000 && sig.act > 2000) && { w: 6, t: `${speed > 2200 ? 'You scroll in quick flicks' : speed > 900 ? 'You scroll at a steady pace' : 'You scroll slowly, the way people do when they are reading'}${sig.back ? `, and have gone back up ${plural(sig.back, 'time', 'times')}` : ', and have not gone back up once'}.`, how: 'scroll events, with their timestamps' },
    again: mem.visits > 1 && { w: 10, t: `This is visit number ${mem.visits}.${mem.before ? ` The last one was ${longAgo(Date.now() - mem.before)}.` : ''}`, how: 'localStorage, in this browser only' }
  };
  const ORDER = ['again', 'device', 'time', 'src', 'hover', 'theme', 'bat', 'display', 'away', 'style', 'net', 'focus', 'window', 'lang'];
  const keep = Object.entries(O).filter(([, v]) => v).sort((a, b) => b[1].w - a[1].w).slice(0, 7).map(([k]) => k);
  const obs = ORDER.filter(k => keep.includes(k)).map(k => ({ t: O[k].t, how: O[k].how }));

  // deduced: three inferences drawn from the facts above, one about why you came, one about your attention, one about the moment
  const intent = [];
  if (mem.visits > 1) intent.push({ w: 10, c: 'sure', t: 'You came back. People who return are deciding, not browsing.' });
  if (src.kind === 'work') intent.push({ w: 8, c: 'probably', t: 'LinkedIn sent you. You are weighing a person, not a repository, so the first screen matters more than the last.' });
  if (src.kind === 'code') intent.push({ w: 8, c: 'probably', t: 'GitHub sent you. You want proof, so I would start at the evidence.' });
  if (src.kind === 'search') intent.push({ w: 7, c: 'a guess', t: 'You searched for a name. People do that after someone mentioned it, which means someone already speaks well of this file.' });
  if (src.kind === 'chat' || src.kind === 'mail') intent.push({ w: 7, c: 'probably', t: 'Someone sent you this on purpose. A personal link is the best introduction there is.' });
  if (src.kind === 'none') intent.push({ w: 5, c: 'a guess', t: 'No referrer. Someone handed you this link directly, which is the best kind of introduction.' });
  if (lingered) intent.push({ w: 9, c: 'probably', t: `Your pointer went to Case 00${lingered[0]} before anything else. That is the one you came to judge.` });
  const attn = [];
  if (bat && batPct < 25 && !bat.charging) attn.push({ w: 9, c: 'sure', t: 'Low battery and unplugged. You are reading on borrowed time, so I will be quick.' });
  if (D.phone) attn.push({ w: 7, c: 'probably', t: 'A small screen and one thumb. You will skim, so the numbers are in the evidence section.' });
  else if (innerWidth >= 1100 && share >= 70) attn.push({ w: 6, c: 'probably', t: 'A large window, a pointer, and nothing else beside it. You read rather than skim. Good.' });
  if (!D.phone && share < 60) attn.push({ w: 7, c: 'probably', t: 'The window is not maximised, so something else is open next to it. I am competing with that. I like the odds.' });
  if (sig.away > 0) attn.push({ w: 8, c: 'a guess', t: 'You left and came back. Whatever you checked, I hope it was a comparison.' });
  if (speed > 2200) attn.push({ w: 6, c: 'probably', t: 'You scroll fast. You are scanning for a reason to stay. The evidence section is that reason.' });
  const moment = [];
  if (h < 5) moment.push({ w: 6, c: 'a guess', t: 'The small hours. People who read portfolios now usually have a project of their own that they are avoiding. I will not ask which.' });
  else if (h < 12) moment.push({ w: 6, c: 'a guess', t: weekend ? 'A weekend morning, and you opened a portfolio. Either you are hiring, or you like this sort of thing. Both are respectable.' : 'Morning. Either you are hiring, or you are putting off the first task of the day. Both are respectable.' });
  else if (h < 17) moment.push({ w: 6, c: 'a guess', t: weekend ? 'A weekend afternoon. Nobody reads portfolios out of duty on a weekend. You are curious.' : 'Daytime, between other things. A tab you meant to close, and have not. Keep it.' });
  else if (h < 21) moment.push({ w: 6, c: 'a guess', t: 'Evening. The work is done and you are still looking at other people’s work. A good sign.' });
  else moment.push({ w: 6, c: 'a guess', t: 'Late. You are either very curious or very close to a deadline.' });
  if (stayed) moment.push({ w: 8, c: 'probably', t: LIKES[longest[0]] });
  moment.push({ w: stayed ? 5 : 7, c: 'sure', t: depth < 45 ? 'You have not reached the evidence yet. That is where the numbers are.' : depth > 88 ? 'You read nearly to the end. That is rarer than it should be.' : 'You read with some patience. It shows.' });
  const used = new Set(), take = L => { const d = L.sort((a, b) => b.w - a.w).find(x => !used.has(x.t)); if (d) used.add(d.t); return d; };
  const dedu = [take(intent) || take(moment), take(attn) || take(moment), take(moment)].filter(Boolean);

  // the bet: which case you will stop on next. A real guess, scored against what you do.
  const nums = Object.keys(TITLES);
  const pick = lingered ? lingered[0] : (stayed ? longest[0] : nums[0]);
  const basis = lingered ? 'because your pointer rested there' : stayed ? 'because you stayed there longest' : 'because most people start at the start';
  return { obs, ded: dedu, bet: { pick, basis, sure: lingered ? 'better than even' : stayed ? 'about even' : 'one in three, honestly' } };
}

/* ------------------------------------------------------------ Case 000, inline: the redaction bars lift, then the reading is marked */
const cs = $('#coldSheet'), csGo = $('#coldGo'), csObs = $('#coldObs'), csDed = $('#coldDed'), csBet = $('#coldBet');
const csHow = $('#coldHow'), csKeep = $('#coldKeep'), csLead = $('#coldLead');
let readTok = 0, betWatch = 0;
csHow.addEventListener('click', () => {
  const on = cs.dataset.how !== 'on';
  cs.dataset.how = on ? 'on' : 'off'; csHow.setAttribute('aria-expanded', String(on)); csHow.textContent = on ? 'Hide how I knew' : 'Show how I knew';
});
function watchBet(pick) {
  clearInterval(betWatch); const since = performance.now();
  betWatch = setInterval(() => {
    const t = performance.now();
    const hit = Object.keys(TITLES).find(n => entered[n] && t - Math.max(entered[n], since) > 2500);
    if (!hit) return;
    clearInterval(betWatch);
    const ok = hit === pick; if (ok) mem.hit++; else mem.miss++; saveMem();
    const rec = mem.hit + mem.miss > 1 ? ` (${mem.hit} for ${mem.hit + mem.miss} so far)` : '';
    csBet.dataset.res = ok ? 'hit' : 'miss';
    csBet.replaceChildren(Object.assign(document.createElement('strong'), { textContent: ok ? 'Called it.' : 'Wrong.' }), document.createTextNode(` Case 00${hit}${ok ? '' : `, not 00${pick}`}${rec}.`));
    say2(ok ? `Called it: Case 00${hit}.` : `Wrong: you chose Case 00${hit}. Noted.`);
  }, 400);
}
async function runCold() {
  const tok = ++readTok, { obs, ded, bet } = coldRead(), gap = reduce() ? 0 : 520;
  csObs.replaceChildren(...obs.map(o => {
    const li = document.createElement('li'), t = Object.assign(document.createElement('span'), { className: 't', textContent: o.t });
    const how = Object.assign(document.createElement('small'), { className: 'how', textContent: o.how });
    const bar = Object.assign(document.createElement('i'), { className: 'bar' }); bar.style.setProperty('--w', '100%'); li.append(t, how, bar); return li;
  }));
  csDed.hidden = true; csBet.hidden = true; csBet.removeAttribute('data-res'); clearInterval(betWatch);
  csGo.textContent = 'Reading'; csGo.disabled = true; csLead.textContent = 'Subject: you. Source: this window. Open.';
  await sleep(reduce() ? 0 : 200);
  for (const li of $$('li', csObs)) { if (tok !== readTok) return; li.classList.add('on'); await sleep(gap); }
  await sleep(reduce() ? 0 : 250); if (tok !== readTok) return;
  csDed.replaceChildren(...ded.map(d => {
    const p = document.createElement('p'); p.className = 'wr';
    const s = document.createElement('span'); s.className = 'dt'; s.textContent = d.t;
    const c = document.createElement('span'); c.className = 'cf'; c.textContent = `(${d.c})`;
    p.append(s, ' ', c); return p;
  }));
  csDed.hidden = false;
  $$('.wr', csDed).forEach((p, i) => { p.style.setProperty('--d', (i * .8) + 's'); p.classList.remove('play'); void p.offsetWidth; p.classList.add('play'); });
  await sleep(reduce() ? 0 : ded.length * 800 + 900); if (tok !== readTok) return;
  csBet.replaceChildren(document.createTextNode(`My bet: Case 00${bet.pick} next.`));
  csBet.hidden = false; csBet.classList.remove('play'); void csBet.offsetWidth; csBet.classList.add('play');
  watchBet(bet.pick);
  csGo.textContent = 'Read me again'; csGo.disabled = false; cs.dataset.state = 'read';
  csHow.hidden = false; csKeep.hidden = false;
}
csGo.addEventListener('click', runCold);
$('#coldForget').addEventListener('click', () => {
  try { localStorage.removeItem(MEM); } catch { /* storage may be blocked */ }
  mem = { visits: 1, first: Date.now(), last: Date.now(), before: 0, hit: 0, miss: 0 };
  say2('Cleared. Next time I start from nothing.');
});

const dlg = $('#c0');
/* The print: a fingerprint drawn from what this browser reports. Same browser, same print;
   no request is made. Strings in, numbers out, seeded noise shapes the ridges. */
const NS = 'http://www.w3.org/2000/svg';
function printFacts() {
  const n = navigator, s = screen, tz = (() => { try { return Intl.DateTimeFormat().resolvedOptions().timeZone; } catch { return ''; } })();
  return [n.userAgent, n.platform, (n.languages || [n.language]).join(','), tz, n.hardwareConcurrency, s.width + 'x' + s.height, s.colorDepth, devicePixelRatio, n.maxTouchPoints, new Date().getTimezoneOffset()].filter(v => v !== undefined && v !== '');
}
function hash(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
function rng(seed) { let a = seed; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function drawPrint() {
  const facts = printFacts(), seed = hash(facts.join('|')), r = rng(seed);
  const rings = $('#c0rings'), min = $('#c0min'); rings.replaceChildren(); min.replaceChildren();
  const sx = .78 + r() * .3, sy = 1.02 + r() * .3, twist = (r() - .5) * .5, drift = (r() - .35) * 2.6, lean = (r() - .5) * 2.4;
  const waves = [1, 2, 3, 5].map(j => ({ j, a: .25 + r() * .55, p: r() * 6.283 }));
  const cx = 60 + (r() - .5) * 10, cy = 74 + (r() - .5) * 12, R = 24, gap = 3.9, N = 64, cores = [];
  for (let k = 1; k <= R; k++) {
    const pts = [];
    for (let i = 0; i < N; i++) {
      const a = i / N * 6.2832 + k * twist * .08;
      let d = 0; for (const w of waves) d += w.a * Math.sin(w.j * a + w.p + k * twist) * Math.min(1, k / 7);
      const rad = k * gap + d * 1.6;
      pts.push([cx + rad * sx * Math.cos(a) + lean * k * .35, cy + rad * sy * Math.sin(a) - drift * k * .5 + (Math.sin(a) < 0 ? 0 : k * .12)]);
    }
    if (k === 3 || k === 9 || k === 15) { const p = pts[Math.floor(r() * N)]; if (((p[0] - 60) / 44) ** 2 + ((p[1] - 75) / 58) ** 2 < 1) cores.push(p); }
    const mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
    let d = ''; const m0 = mid(pts[N - 1], pts[0]); d = `M${m0[0].toFixed(1)} ${m0[1].toFixed(1)}`;
    for (let i = 0; i < N; i++) { const c = pts[i], e = mid(c, pts[(i + 1) % N]); d += `Q${c[0].toFixed(1)} ${c[1].toFixed(1)} ${e[0].toFixed(1)} ${e[1].toFixed(1)}`; }
    const path = document.createElementNS(NS, 'path'); path.setAttribute('d', d + 'Z'); path.setAttribute('pathLength', '1'); path.style.setProperty('--i', k);
    rings.append(path);
  }
  cores.forEach((p, i) => { const c = document.createElementNS(NS, 'circle'); c.setAttribute('cx', p[0].toFixed(1)); c.setAttribute('cy', p[1].toFixed(1)); c.setAttribute('r', 4.2); c.style.setProperty('--m', i); min.append(c); });
  $('#c0no').textContent = '000-' + seed.toString(16).toUpperCase().padStart(8, '0').slice(0, 4);
  $('#c0why').textContent = `Drawn from ${facts.length} things your browser told me. Yours alone.`;
  const f = $('#c0print'); f.classList.remove('go'); void f.getBoundingClientRect(); f.classList.add('go');
}
function openC0() {
  if (dlg.open) return;
  const { obs, ded } = coldRead();
  $('#c0obs').replaceChildren(...obs.slice(0, 3).map(o => { const li = document.createElement('li'); li.textContent = o.t; return li; }));
  $('#c0ded').replaceChildren(...ded.slice(0, 2).map(d => { const p = document.createElement('p'); p.textContent = d.t; return p; }));
  document.body.style.overflow = 'hidden';
  dlg.showModal();
  drawPrint();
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
// Links that leave the page open in a new tab (build.py does this for the markup; this covers anything set here, such as the profile links just above).
$$('a[href]').forEach(a => {
  if (a.target || !/^https?:$/.test(a.protocol) || a.origin === location.origin && !/\.(pdf|docx?|rtf|txt)$/i.test(a.pathname)) return;
  a.target = '_blank'; a.rel = 'noopener noreferrer';
  if (!a.dataset.nt) { a.dataset.nt = '1'; if (!a.hasAttribute('aria-label')) { const s = document.createElement('span'); s.className = 'vh'; s.textContent = ' (opens in a new tab)'; a.append(s); } }
});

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
/* The fonts come last in the file: ask for every one of them now (a browser only starts a face once it has laid something out in it), and measure the text once they are in. */
(document.fonts && document.fonts.load ? Promise.all([...document.fonts].map(f => f.load().catch(() => 0))).then(() => document.fonts.ready) : Promise.resolve()).then(bootSoon, bootSoon);
boot();
addEventListener('load', bootSoon);
if (location.hash === '#case-000') setTimeout(openC0, 400);

console.log('%cYou opened the console. Of course you did.', 'font:18px Georgia,serif;color:#B01E2F');
console.log('There is a small red face at the very end of the thread. It opens Case 000.');
}) ();