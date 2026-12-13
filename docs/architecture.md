# Architecture

For people who want to change the code, not just the content. If you only want your own portfolio, you do not need this page: [Make it yours](make-it-yours.md) is enough.

Contents: [How a build works](#how-a-build-works) · [Files](#files) · [The film](#the-film) · [Rendering rules](#rendering-rules) · [Fitting text](#fitting-text) · [Adding an exhibit kind](#adding-an-exhibit-kind) · [Changing the number of cases](#changing-the-number-of-cases) · [Testing a change](#testing-a-change)

---

## How a build works

```
profile.json ──► validate.py ──► build.py ──► dist/index.html
                  (plain-English        │         dist/stats.json
                   errors)              │
        content.py (loads, helpers)     ├─ gen.py          ledger, toolkit, rooms, screenshot exhibit, hand-drawn exhibits
        metrics.py (text widths)        ├─ tour_scene.py   the film's room, figures, whiteboard (SVG)
                                        ├─ tour_art.py     the film's props and monitors (SVG)
                                        └─ src/            body.html, *.css, *.js, three fonts
```

1. `content.py` loads `profile.json` (or the file given with `--profile`).
2. `validate.py` checks it and returns errors and warnings. The build stops on errors.
3. `build.py` asks the generators for each piece of HTML and SVG, then fills the `{{...}}` markers in `src/body.html` with them. The scripts in `src/` get the same treatment for the few values they need (`{{TITLES}}`, `{{LIKES}}` in `main.js`, `{{BEATS}}` in `tour.js`).
4. Styles, scripts and fonts (as base64) are placed into one HTML file, so the page has no network dependencies.
5. `dist/stats.json` is written as the starting figures. `scripts/fetch_stats.py` may overwrite it with live ones afterwards.

The build uses **only the Python standard library**, which is deliberate: anyone can run it in seconds with nothing installed. Please keep it that way.

The build is **deterministic**: the same `profile.json` produces a byte-identical page, on Python 3.11, 3.12 and 3.13. Every random-looking detail (the storm's bolt shapes, the pattern on the commits monitor, the scatter on the exhibits) comes from a fixed seed. That makes `diff` a reliable way to see exactly what a change did.

## Files

| File | Role |
|---|---|
| `profile.json` | All personal content. The only file a user edits. |
| `profile.schema.json` | JSON Schema for editor autocomplete. The authoritative checks are in `validate.py`; keep the two in step when you add a field. |
| `build.py` | Entry point and page assembly. Also holds the three hand-drawn exhibits' wrappers and the film's dialogue timing (`BEAT_TIMES`). |
| `validate.py` | Every rule about `profile.json`, with messages written for someone who has never seen the code. |
| `content.py` | Loading, HTML escaping (`esc`, `xesc`), the `[[ ]]` and `==` markers, placeholder detection. |
| `gen.py` | Page sections drawn in HTML and SVG: the three exhibits' art, the evidence ledger and its gauges, the toolkit, the memory-palace rooms, the screenshot exhibit. |
| `tour_scene.py`, `tour_art.py` | The film's room: walls, props, figures, windows, whiteboard, monitors. All SVG strings. |
| `metrics.py` | Advance widths of the typefaces, so the build can fit text without a font library. |
| `src/body.html` | Page markup. Plain text except for `{{MARKERS}}`. |
| `src/style.css`, `rooms.css`, `tour.css` | Styles. Design tokens are the variables at the top of `style.css`; the dark palette is `DARK` in `build.py`. |
| `src/main.js` | The page: scroll reveals, the red thread down the page, exhibits, filters, live figures, the closing cold read. |
| `src/tour.js` | The film: camera, scroll scrubbing, subtitles, the storm, the hand-off into the page. |
| `tests/test_site.py` | The test suite. `python3 -m unittest discover -s tests -v`. The `CI` workflow runs it. |
| `scripts/og.py` | Draws the link-preview picture (`images/og.jpg`) from `profile.json`. |
| `scripts/fetch_stats.py` | Live Codeforces and LeetCode figures. |
| `scripts/screenshots.py` | Pictures of the film and every section, for looking at a change. |

## The film

The film is a 3D room built from CSS, driven by scroll position.

- **A virtual canvas** of 1440 by 900 is scaled to cover the whole window by a factor `K` (the film is full-bleed: there are no letterbox bars). Inside it, `.cam` sets the perspective, `.rig` carries the camera and `.world` moves in the opposite direction to it. Three stacked camera layers (the room's shell, its props, and the front layer) share one camera.
- **The camera path** is a list of keyframes, `KF`, each `[progress, z, x, y, yaw, pitch]`, joined by monotone cubic splines so the motion eases without overshooting. Scroll position becomes `progress` from 0 to 1.
- **Pace.** The film spans `--tl` viewport heights of scrolling (`src/tour.css`, 1310, so about thirteen screens of scrolling, and 900, about nine, on screens up to 760px wide; the stretches before the door and along the board are compressed, see below) and the "Walk in" button plays it in `AUTO_MS` (about 45 s, in `src/tour.js`; the button is deliberately faster than scrolling by hand). The camera eases toward the scroll position with a lag of a fraction of a second, so what is on screen always matches the scrollbar; `VMAX` (0.19 of the film per second, times `boardBoost` along the board) only holds back a violent flick. Do not make the camera much slower than the scroll: if it trails far behind, a visitor can scroll out of the film while it is still mid-scene. Jumps (an anchor link, dragging the scrollbar, the End key) cut straight there. To make the film slower or faster, change `--tl` and `AUTO_MS`.
- **The walking agent is the camera.** The film is her point of view, so there is no separate figure for her. The `KF` camera keyframes in `src/tour.js` keep her walking straight up the aisle, slow her to a stop beside the couch, hold still while she looks at the sleeper for the "Is he asleep?" exchange (`BEAT_TIMES[3]`; the `hold` factor in `camera()` also stops the footfall sway), then turn her back to the aisle to walk on. The seated desk keeps its place and stays solid as she passes (`KEEP` in `tour_scene.py`); on a portrait screen it slides into the wall (`seat` in `layout()`) so it never stands between her and the sleeper. On a portrait screen the `couch` blend centres the camera on the sleeper exactly, because the view is much narrower. If you move the couch or the dialogue beats, retime those keyframes and that blend with them. She leaves the couch on a ramp: several short keyframes lift her speed and bring her gaze back together, and the `hold` factor releases before she moves, so there is no sudden start.
- **Dialogue** is timed in fractions of that same progress (`BEAT_TIMES` in `build.py`); the words are from `profile.json`.
- **The hand-off.** The last keyframes land on the whiteboard's miniature of the hero sheet. `tour.js` measures the real hero in the page and moves the miniature's text and redaction bars to match, so the cut from drawing to page is invisible. The build draws the bars at the 1440-pixel width using `metrics.py`; the script corrects them at runtime for the real window.
- **Skipping.** The film is hidden for visitors who prefer reduced motion, and is never started when the address has a `#section`. A visible "Skip to the file" button ends it.
- **The testing hooks.** `PJTour.snap(p)` jumps to progress `p` (0 to 1), and `PJTour.p()` reports where the camera really is. `scripts/screenshots.py` uses both.

**Keyboard.** Inside the film the down arrow walks in (a press is a step of about 4% of the scroll; holding it keeps walking at the camera's own pace) and the up arrow, PageUp, Home or Shift+Space go back to the last chapter mark through `goBack()` (not on key repeat). Past the film the keys scroll the page as usual.

## The sound of the room

`createRoomSound()` at the top of `src/tour.js` plays one recording, `src/rain-thunder.mp3` (rain and thunder), in a loop under the tour. Nothing else is played or synthesised. `build.py` copies the file next to `index.html` and names it in the page's config (`ambienceUrl`); the page fetches and decodes it the first time sound is turned on, so a visitor who never does never downloads it and the page itself stays light.

- **The loop has no seam.** The file starts and ends in silence, so each pass plays from 0.3 s to 0.6 s before its end (`IN`, `OUT`) and the next pass is faded in over the last 3 s of the one before (`X`, equal-power, because the two passes are not the same sound). `run()` lays the next pass down a few seconds ahead.
- **Level.** The recording is mastered loud (about -19 dBFS RMS); `LEVEL` brings it down to a bed under the picture. Change it there.
- **It starts only when the visitor asks:** the Sound button, Walk in or the M key. The choice is remembered (`pj-sound` in localStorage). It is muted and the audio context suspended while the tab is hidden, and `at(p)` fades it out as the page takes the frame (p .9 to .985), so the case file itself is quiet.
- **If the file cannot be fetched** (offline, or the page opened from a folder) the film simply plays without sound.
- **To change the recording,** replace `src/rain-thunder.mp3` (keep it under about 700 KB), then check the loop and `LEVEL`. Earlier versions synthesised the whole room (rain, printer, clocks, footsteps, spoken lines); that was dropped for the recording.

## Cards on the board

At the end of the film the seven cards pinned to the whiteboard are links. They are live only while the threads are up (progress .78 to .93; `boardState()` sets `data-board` on the stage).

- Mouse: a card lifts, a red-marker circle draws round it and a label says where it goes (`.btip`, placed by `tipAt()`). A click leaves the film and opens that case (`#case-001` to `#case-003`) or `#evidence` in the case file (`openAt()`).
- Keyboard: SVG inside a 3D scene cannot hold focus safely, so each card has a visually hidden twin link in `.bkeys`. Focusing the twin lifts its card and shows the label; Enter opens it.
- The camera's layers (`.rig`, `.cam`) have `pointer-events:none`; only `.bcard` turns it back on, and only while the board is live.
- The subject card and the map are not links: the subject card's geometry drives the hero match cut.
- Focusing anything inside the pinned stage makes the browser scroll to the stage's un-stuck box (the top of the page). A `focusin` guard puts the scroll position from the key press back, so Tab never throws the film.


**Where the cards lead, and when they answer.** The three case cards lead to `#case-001` to `#case-003`. Each of the four slips leads to the ledger row it is about: `slip_target()` in `tour_scene.py` picks the row whose kind, label, figures and note share the most words and numbers with the slip (rows are numbered `ev-1`, `ev-2` ... in `gen.py`, in the order of the ledger in `profile.json`), and falls back to `#evidence` when nothing matches. The row is circled once in red marker (`.ev.hit`). Cards go live between p .78 and .93 (the threads are up). They are about 150 px or wider at the start of that window, so size never limits them; what does is the board outgrowing the screen near the end, so a card only answers when at least 60% of it is on screen (`inView`) and the camera is calm (no hover label for a card sliding past). After a click, `openAt` checks once the scroll has stopped that the target sits under the header, not behind it, and corrects it if the page above settled during the scroll. On a phone held upright the board is wider than the screen and the case cards are never in view, so while the board is live a row of tags along the bottom (`.btray`: the three cases and Evidence) does the same job; it is hidden for assistive technology (the visually hidden links of `.bkeys` already serve them) and never appears on wide screens.
## Rendering rules

These are not style preferences. Each one was learned by breaking something, usually something that looked fine on a developer laptop and fell apart on a different screen or at a particular scroll position. Please do not undo them without testing fast scrolling in and out of the film at several window sizes and pixel densities.

1. **No `mix-blend-mode` and no `backdrop-filter` inside the 3D scene.** Chrome's compositor can drop whole layers when they are combined with 3D transforms: walls vanish mid-scroll. Soft light and glass effects in the room are drawn with plain opacity and gradients.
2. **Every layer is a whole number of pixels.** A layer with a fractional size (a height of 321.43 px, say) can permanently lose rendered tiles at certain scales, which looks like missing rectangles of wall or floor. The room's large surfaces are therefore cut into **slabs** with integer sizes, then scaled to their exact intended size with a non-uniform `scale()`, with the inverse scale applied to their contents. If you add a large surface, do the same.
3. **Large surfaces share one drawing.** Each wall, floor and ceiling is a hidden `<g>` of SVG, referenced with `<use>` by every slab that shows part of it, rather than drawn again per slab. This keeps memory low.
4. **Slabs are culled.** On every frame, each slab's distance from the camera is compared against the camera's view cone; slabs that cannot be seen are switched off. Without this, a fast scroll can exhaust the GPU's tile memory.
5. **Resolution adapts.** `tour.js` chooses a density tier from the device pixel ratio and memory (`navigator.deviceMemory`) and renders flats at a lower resolution on small budgets. Phones and 4K screens get less than a laptop.
6. **The room is rebuilt when scrolling stops.** About 240 ms after the last scroll event, if the camera has moved far enough, the film layer is briefly hidden and shown again in one task, which makes the browser rasterise it fresh. This recovers from the cases above on devices where a tile has gone missing anyway, and is what makes scrolling out of the film and back in safe.
7. **Animate opacity and transform only.** The storm in the windows is opacity-only, never more than three flashes a second, and is scheduled from JavaScript: it runs only while the camera is inside the room and the page is visible.

If you see a rectangle of wall, floor or ceiling that is missing or black after a fast scroll, suspect rule 2 first.

## Keeping the page itself smooth

The same care applies to the page below the film, where most visitors spend their time. The rules that keep it from stuttering when scrolled:

1. **Pin with CSS, not with script.** The hero sits over the film for the film's last tenth with `position: sticky` (`.hero-pin` in `src/tour.css`). Setting a transform from a scroll handler lags the browser's own scrolling by a frame and shows as shaking.
2. **Switch the film off when it is finished.** Once the page has taken over, `.stage[data-gone="1"]` uses `content-visibility: hidden`, so the hidden film's animations stop restyling the whole page on every frame and its layers release GPU memory. It switches back on, behind the opaque hero, before a visitor can scroll back to it.
3. **Never write a custom property to a big element on every frame.** CSS variables are inherited, so setting one on `.hero` restyles everything inside it. The pointer-following lamp and the sheet's parallax write to the two small elements that move (`.wall`, `.sheet`) and use transforms, so a mouse moving over the hero costs a compositor update, not a repaint of the whole hero.
4. **No blend modes on the page-wide grain.** It is a plain overlay. A full-window `mix-blend-mode` forces the page to be composited as a group on every scroll frame.
5. **Redraw only what changes.** The red thread is drawn in one piece per stretch between pins, so only the stretch being drawn repaints. The scroll handler does no work when the film is not moving.
6. **Never tear the scene down while it is on screen.** An earlier version rebuilt every layer of the film (hiding and re-showing it) each time scrolling paused, to repair lost tiles. That re-laid-out and re-rastered everything at once, and was itself the visible hitch, starting with the first pause on the opening screen. Prevention is in how the scene is built (rule 2 above); there is no repair step.
7. **Show the film only once it is drawn.** `.stage.ready` (set by `tour.js` after the first render and the fonts) fades the film in, so the first frame is never half built, and the head script sets `tour-on` so the menu is already hidden at first paint.
8. **Measure before and after.** In Chrome DevTools, record a Performance trace while scrolling the page: long "Recalculate style" or "Layout" bars on every frame mean something is writing styles it should not.

## Fitting text

The whiteboard, the monitors and the hero miniature are drawn as SVG during the build, so the build has to know how wide a piece of text will be. Browsers do that at run time; Python has no font library in its standard library.

`metrics.py` holds the advance width of every printable character in the two typefaces involved, taken from the font files once. `metrics.width(text, face, size)` measures a string and `metrics.fit(text, face, size, max_width)` returns the largest size no bigger than `size` that fits. Kerning is ignored, so a measurement is within about 1 percent of the browser's, which is why callers leave a little room.

If you change the fonts in `src/`, regenerate the tables. The fonts' own metadata gives the widths: with `fontTools`, read each glyph's advance from `hmtx`, divide by `unitsPerEm`, and write the results into `metrics.py`.

## Adding an exhibit kind

An exhibit is the picture beside a project. `"card"` (a screenshot) works for anyone; the three hand-drawn ones belong to the original projects. To add another that a case can choose:

1. **Draw it** as a function in `gen.py` that returns SVG or HTML, in the same style as `gen.forge()` or `gen.crash()`.
2. **Wrap it** in `build.py`: add `exhibit_<name>()` that returns a `<figure class="exhibit" id="ex-<name>">` around it, and register it in `SAMPLE_EXHIBITS`.
3. **Allow it** in `validate.py`: add the name to `SAMPLE_EXHIBITS` there, and to the `enum` of `exhibit` in `profile.schema.json`.
4. **Animate it** (optional) by adding a key with the same name to `onStep` in `src/main.js`. That function runs when the visitor scrolls to each of the case's findings, with the finding's index. `main.js` must tolerate the exhibit being absent: a page that uses other exhibits does not contain this one, so look it up and check for `null` before using it (see how `ex2` and `ex3` are handled).
5. **Check** that a profile using it and a profile not using it both build and run without console errors.

## Changing the number of cases

Three is built into the design, and changing it touches several places, so it is not a setting. If you decide to do it anyway, these are the places that assume three:

- `CASE_COUNT` in `validate.py` and the `minItems` / `maxItems` of `cases` in the schema;
- the three pinned tags on the first screen (`{{TAGS}}` and the `.tags` styles in `style.css`);
- the three case cards on the whiteboard, each with a fixed position, in `tour_scene.py`, and the lines of the camera path that visit them in `tour.js`;
- the hero thread that connects the tags to the cases in `main.js`;
- the project filter buttons under the toolkit and the `data-c` values on its items;
- the cold read in `main.js` (`coldRead`, `runCold`). It reads only this window: clock and time zone, device and graphics chip (`userAgentData`, WebGL renderer string), the screen's refresh rate (timed from `requestAnimationFrame`), window and screen, battery and connection where the browser offers them, `document.referrer`, language, theme, and what the visitor has done on the page (tabs left, scroll style, where the pointer rested on the case tags, which case held them longest). Each fact carries the call that produced it, shown by "Show how I knew". The seven most specific facts are kept, three short deductions are drawn from them, and one bet (which case the visitor stops on next) is scored live against what they do. The only thing stored is `pj-cold` in `localStorage` (visit count, last visit, the bet's score); "Clear what I kept" on the sheet removes it. The page itself makes no request for the read and never uploads it. Anything added around the page, such as an analytics script, sits outside this claim, so the copy on the page says "never uploaded" and not "nothing is sent anywhere". Case dwell counts a case as in view when more than half of it, or more than half of the window for a tall case, is visible.

## Testing a change

The machine-made checks are one test suite, `tests/test_site.py`, run with **`python3 -m unittest discover -s tests -v`** (standard library only; Node is used for the script syntax check if it is installed). It checks that `profile.json` passes strict validation and the example does not need to; that two builds are byte-identical; that every `{{marker}}` was filled and the film's required elements exist; that the example holds none of the original author's text and none of the show's names; that the inline scripts parse; that no id is used twice (the film's `#walk` and the palace's `#palace-walk` must stay distinct), every image has alt text, new-tab links carry `rel="noopener"`, and nothing is fetched from another site; that the page stays under 1 MB; and that the link-preview picture is 1200 by 630 and small, that a site address produces the preview tags, and that a malformed one is rejected. The strict tests insist `profile.json` is finished, so on a fork that still has placeholders they fail until it is filled in; the rest build without `--strict`. The `CI` workflow (`.github/workflows/ci.yml`) runs the suite and a strict build on Python 3.11, 3.12 and 3.13, then compares the three pages. Points 1 and 2 below are covered by it; the rest are for your eyes.

1. **It builds, twice.** Both `python3 build.py` and `python3 build.py --profile examples/sheldon/profile.json --out /tmp/example` finish without errors. The second proves nothing is hard-wired to the original author. The test suite and the `CI` workflow run both automatically.
2. **Nothing leaks.** The example's page must contain none of the original author's text:
   ```sh
   grep -i -e pranshu -e pujara -e nirma /tmp/example/index.html   # should print nothing
   ```
3. **Look at it.** `python3 scripts/screenshots.py` for the desktop frames and `--size 390x844` for a phone. Check the console line it prints, and that "page wider than the window" says no.
4. **Scroll like a person, and like an impatient one.** Scroll the film top to bottom slowly (it should take well over ten seconds); flick it quickly; scroll all the way in, then all the way out, then back in. Anything missing or black is a rendering-rule bug.
5. **Reduced motion.** With the operating system's reduced-motion setting on, the film should not appear and the page should be complete.
6. **A diff check, for a refactor.** If you changed code but meant no change to the output, build before and after and compare: the two `index.html` files should be byte-identical (`cmp a/index.html b/index.html`).

- **The name is unmasked slowly at the cut.** The delays and the `unmask` keyframes at the end of `src/tour.css` hold a beat, lift the first name, then the second, and only then bring in the roles, the case tags, the thread, the quote and the stamp.

- **The second cup.** `cl_couch()` in `tour_scene.py` draws a second cup (`#cup2`) beside the pot, hidden. `tour.js` fades it in and lowers it into place between progress .355 and .40, as she arrives at the couch, and it stays. The film's red-marker doodle sits on the board below the third case; its dots are `.pin` elements, so `#board .pin` resets the page's own `.pin` transform in `tour.css`.

- **The print card turns over.** `#print` in `src/body.html` has two faces (`.pc-front`, `.pc-back`) inside `.pc-flip`; a click, Enter or Space toggles `.flipped` (in `src/main.js`), which rotates it 180 degrees in CSS. The back is original artwork drawn by `print_back()` in `gen.py`: a faceless figure in a three-piece suit with a red pen smile over the head. Its colours are the `--pb-*` variables, set for the light theme in `src/style.css` and for the dark theme in the `DARK` string in `build.py`. To use your own picture instead, replace the `{{PRINT_BACK}}` svg in `src/body.html` with an `<img>` that fills the same box (use only an image you own or may publish).

- **People stay solid while they can be seen.** `cull()` in `src/tour.js` reads each cut-out's world extent and fades it only once its inner edge has left the frame (using the live view width, yaw and camera x), with the older per-figure `zf` as a floor. The distance haze that used to thin people into see-through figures now applies only to the floating dust.
- **Scrolling back out of the page is symmetric**: the hero's entrance is rewound (hero fully faded, so unseen) once the film takes the frame again, so the name is redacted on the card and unmasks slowly on every approach; the film is switched off only when it has left the viewport and switched back on a full screen before it is needed on the way back, so it is drawn again before it can be seen. The doorway leaf and its reveal return a little earlier walking out than they leave walking in. (Floor/wall slabs and the doorway wall keep one threshold in both directions: showing them sooner on reverse lets a slab near the lens into the frame as a warm haze.)
- **The name is never scrolled past**: the hero is pinned for the last tenth of the film and then held for `--hold` (110vh) after the film has ended; its entrance starts as soon as it is opaque (p ≥ .972), runs in about 3 s, plays 2.6× faster once the page starts to move on, and is complete before the hero leaves.
- **Walking back out of the film is rate-limited** (`VBACK` = .07 progress/s, a little over a screen of scrolling per second): ordinary scrolling is untouched, but a fast flick back cannot outrun the scenery behind the lens being drawn again. Forward keeps `VMAX` = .22; the case file below the film is not affected.
- **Render budget while walking back**: each time something big returns (walls, floors, the doorway) the camera brakes to a fraction of `VBACK` for a few hundred ms, smaller cut-outs brake it briefly; ambient SVG motion pauses while the camera travels (`.stage.mv`) so the raster thread only has the scenery to draw; screens at 1.4x or denser draw the cut-outs and slabs lighter (tier 1).
- **First load is drawn before it is shown**: the stage is covered by an almost-opaque veil (`.stage::after`, .997 so the browser still draws what is under it) while `warm()` walks the camera through the gate and first corridor once, off screen; the veil lifts when that is done (about 2 s, with a small caption; the CSS failsafe that drops it regardless is 14 s, and `tour.js` shows the gate as it is after 10 s if the warm-up stalls. It used to be 4 s, which on a slow machine uncovered a half-drawn gate with no Walk in button. While the cover is up `html` is dark too, `html.has-tour:not(.tour-ready)`, so a reload never flashes bright), and the walk back through the gate and first corridor (p .06–.34) is a further 35% slower.
- **Far arrivals dissolve instead of rushing**: when the scroll position lands far from the camera (the scrollbar, Home, or a flick that leaves the camera more than a quarter of the film behind), the film dips to dark, lands, is drawn properly (two approach frames, then a settle), and comes back up (`dissolve()`, ~1 s). Shorter walks still glide, at the reverse speed limit.
- **Walking back is a rewind**: while the camera really travels backwards (faster than ~.015 p/s) the stage is dimmed and scored with scan lines (`.stage.rew`, a compositor-only overlay) with a blinking REWIND label, and it clears ~0.5 s after the camera stops; whatever the browser has not finished drawing is hidden by it. The reverse cap (`VBACK`) is back up to .11 because the overlay, not slowness, is what keeps the walk back clean. Slow, reading-speed scrolling back does not trigger it.
- **The film only goes one way** (this is the fix for reverse-scroll rendering, replacing the rate limits as the primary measure): walking backwards means redrawing at close range everything that was dropped behind the lens, which no browser can do in a frame. `maxP` is the furthest progress reached; scrolling up inside the film is cancelled (wheel, touch, PageUp/ArrowUp/Home/Shift+Space, and a scroll-position clamp as the backstop for the scrollbar and momentum) and `goBack()` lands on the last chapter mark instead (mid-chapter: the mark just passed; standing on a mark: the one before; a 1.4 s cool-down stops momentum chaining jumps; once the reader is past the film, in the case file, going back only shows the note and **Start over** is the way back; at the gate a short note says the walk begins there), and **Start over** (HUD button, the note's button, or the logo link) restarts the walk with a fresh page load (`hardRestart()`: the film dips to dark, the reload waits until that dark has been painted, and the new page opens under its cover); the older soft restart, `enter()`, now serves only the other chapters. What it used to reset in place was: the page goes to the top, everything the film remembers (`maxP`, door/wall visibility, direction, hero state) is reset, the scene is drawn again from the first frame the way it is on a first visit, and the cover lifts on the gate. Input is held at the top throughout (`boot`), so leftover scroll momentum cannot carry the new walk past the title. A watchdog (7 s) or any error falls back to a full reload (`hardRestart`: a `sessionStorage` flag plus `history.state`, `history.scrollRestoration = 'manual'`). The case file below the film scrolls both ways; scrolling up from it stops at the hero. `PJTour.snap` resets `maxP` so test tools can move freely. The dissolve and rewind overlay stay as safety nets for jumps.
- While the film plays the header bar lets clicks through to the HUD (it used to cover Skip and Pause); only its logo takes clicks.
- **Zoom and resize.** A change of browser zoom, window size or screen density covers the film at once, re-measures the layout, puts the walk back at the progress it had before (the scroll position the browser leaves behind is not trusted), redraws the scene at the new scale and only then uncovers it. The one-way lock and scroll handler stand aside while this happens.
- **HUD buttons.** Pause, Start over and Skip to the file sit in one wrapping row (`.hud-act`), so they cannot overlap each other or the logo at any zoom or width; on phones the row sits under the header bar. Skip is the gold primary button; all three have hover, pressed and keyboard-focus states.
- **Scroll-to-film mapping.** The camera covers little ground in the first stretch (85 of ~4700 units in the first 13%), so an even mapping makes the approach to the gate crawl. `toP`/`toT` (`src/tour.js`, built from `autoRate`) map scroll fraction to film progress and back: the approach to the door takes about 47% of the scrolling it would at an even pace, and everything after it keeps its pace. Both hand-scrolling and the Walk in button use the same mapping, and every place that turns progress into a scroll position (`floorY`, `snap`, zoom/resize restore) goes through `toT`. Because the film is shorter by the amount saved on phones, `--tl` is 1310 (900 at 760px and narrower) and `--pin` stays 200vh: the hero is pinned well before the cut, and the surplus overlap is invisible because the hero is transparent (and ignores the pointer) until then. If you change `autoRate`, recompute `--tl` as 100 + 1640 × AW[400] (AW[400] is the film's total in 'even-pace' units, about 0.738 now; 2000 gives the original pace: 1640 makes the film 18% shorter to scroll).
- **The board stretch and the held arrow key.** Between the thread wall and the board (p .62 to .93) the camera covers 4 to 5 times less ground per unit of progress than elsewhere, which read as wading. `boardBoost` (`src/tour.js`) is folded into `autoRate` (so scroll, `toT`/`toP` and Walk in all use it) and raises `VMAX` by the same factor there (up to 1.8x, eased in and out; the camera barely moves in that stretch, so nothing extra has to be drawn). Holding the down arrow used to advance a fixed amount per key-repeat event, so the speed depended on the visitor's OS repeat rate (a slow repeat made it crawl). It now starts a `requestAnimationFrame` loop (`keyWalk`) after 260 ms that walks at `KEYV` = 0.15 of the film per second, times `boardBoost`; a tap is still one step of 4% of the scroll; releasing the key or losing focus stops it.
- **Pinch-zoom is not passed on inside the film.** A trackpad pinch enlarges the picture the browser has already drawn, so every large layer of the scene is scaled or redrawn mid-gesture and the scene (text included) breaks up. Inside the film (not in the case file below it) a pinch is cancelled before anything else sees it: a `wheel` event with `ctrlKey` set while no Ctrl/Cmd key is physically down (Chrome, Edge, Firefox, Brave) and the `gesture*` events (Safari). Deliberate zooming stays: Ctrl/Cmd with `+`/`-` or the wheel is let through, and the film re-lays itself out for it (see *Zoom and resize*). The capture-phase listener stops the event so that a pinch is not read as scrolling back or as input that cancels the Walk in button.
- **Chapters.** Five marks down the left edge, listed from the board at the top down to the gate (The gate, The doorway, Patrick Jane, The record, The board in walk order; `CHAPTERS` in `src/tour.js`, each with the film progress it lands on) are the way back, and ahead, that does not walk the film backwards. A click calls `enter(p)`, the same routine Start over uses (the gate chapter and Start over are `hardRestart()`; the other chapters use `enter(p)`): dip to dark, go to that spot, reset everything the film remembers, draw the scene around the new spot (the layers that come and go are switched on first), lift the cover. The one-way floor (`maxP`) moves to the chapter, so scrolling on works and scrolling back past it jumps to the previous chapter (`goBack()`). The marks are hidden on the title screen and near the end, show the current chapter's name (the others on hover or focus; on phones the name shows for a moment when the chapter changes), and are real buttons with `aria-current="step"`. To change where a chapter starts, edit `CHAPTERS`; to add one, add a pair.
- **Cover waits for the browser.** After the first-load warm-up and after every `enter()` (Start over, chapters), the cover stays down for `settleFor(frame time)` (160 ms on a fast machine, up to 1.4 s on a slow one): the scene is handed to the browser and the cover only lifts once the browser has had time, at this machine's own frame time, to draw it. There is no API that says a layer has finished drawing, so this is a measured delay, not a guarantee.

- **Ids are unique.** The film, the case file and the generated SVGs are one document, and `$('#id')` returns the first match. The film's button is `#walk` and the memory palace's is `#palace-walk`; they used to share an id, which wired the palace walk to the film's button and left its own button dead. `door_leaf()` draws its filter and gradient on the front face only, for the same reason. `scripts/check.py` fails on any repeated id.
- **Link previews on Pages.** The deploy workflow passes `SITE_URL` (the address GitHub Pages reports) to the build, which uses it when `site.url` is empty, so shared links get their canonical address and preview picture without any setting.


## Links that leave the page

Every link to a web address (and the resume) opens in a new tab with `rel="noopener noreferrer"`, so a visitor who follows a case, a profile or a live demo still has the portfolio waiting. `opens_in_new_tab()` in `build.py` does it for the whole markup, so a new link in `build.py`, `gen.py` or `body.html` is covered without thinking about it, and adds "opens in a new tab" to the link's `aria-label` (or a visually hidden note when it has none). `src/main.js` applies the same rule to links set at run time. In-page links (`#...`) and `mailto:` stay in this tab. A test in `tests/test_site.py` checks all of it.

## Finding Case 000

Case 000 (the cold read) opens from a small red face at the very end of the thread, in the footer. A visitor who never scrolls that far would never know, so the way is laid out in steps (`src/main.js`, "the sealed folder"): the sealed card in the cases section says in handwriting that the key is small and red; each press on it says a little more (first "look closer", then where it hangs: the bottom of the file); the third press scrolls to the face and shows the note. Anyone who reaches the footer on their own gets the note too, after the footer has been in view for about two seconds (half a second if they have already pressed the card), with a ring pulsing round the face. Opening Case 000 removes the note. The note is decorative (`aria-hidden`); the face itself is a button labelled "Open Case 000".

## The first line and the print on Case 000

The sheet opens with `tiger tiger!` in red marker (wiped in, then underlined), above the title. Under the title, `drawPrint()` in `src/main.js` draws a fingerprint: it joins ten things the browser reports (user agent, platform, languages, time zone, cores, screen size, colour depth, pixel ratio, touch points, UTC offset), hashes them (FNV-1a), and uses the hash to seed a small PRNG that shapes 24 ridges (width, lean, twist, wave noise). The same browser always gets the same print and case number (`000-XXXX`); nothing leaves the page. Ridges draw ring by ring with `stroke-dashoffset`, then three red marks ping onto the print. Reduced motion shows it finished.


## The red thread and the dark theme

The thread (`#rail`, z-index 1) must sit above each room's wash (`.sec::before`, z-index 0) and below the room's content (z-index 1, later in the DOM). That only holds while `.page>.sec` and `.page>.cold` stay at `z-index:auto`; the rule that resets them in `rooms.css` carries `:not(#rail)` so it matches the specificity of the rule in `style.css` that gives page children `z-index:2`. Without it each room becomes its own stacking context above the rail, and the opaque dark washes hide the thread (the light theme has no washes, so it looked fine there). A test guards the selector.