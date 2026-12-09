# Troubleshooting

Find your symptom, then follow the fix. If your problem is not here, open an issue and include the exact error text.

Contents: [Build errors](#build-errors) · [Deploy problems](#deploy-problems) · [The page looks wrong](#the-page-looks-wrong) · [The live figures](#the-live-figures) · [Still stuck](#still-stuck)

---

## Build errors

The build prints one line per problem, beginning with the field's name. Fix them top to bottom; fixing one often clears the next.

### `... is not valid JSON: ... at line N, column M`

A typo in `profile.json`, found at that line. The usual causes, in order of how often they happen:

- a **missing comma** between two items, or a **comma after the last item** of a list or object;
- a **straight double quote inside text** that is not written `\"`;
- a missing closing `]` or `}`.

Open the file in an editor that highlights JSON (VS Code does; so does GitHub's own editor) and look at the line named, and the line above it.

### `cases: ... exactly 3 cases; you have N`, or the same for `palace`, `tour.dialogue`, `tour.slips`

The scene is composed around fixed numbers: three cases, six palace rooms, nine dialogue exchanges, four slips. Add or remove entries to match. The [reference](profile-reference.md) says what each is for.

### `person.first: 'X' is too wide for the big headline`

The two name lines are set in very large capitals and must each fit on one line, about 9 capital letters. Use a shorter form (`"Alex"` rather than `"Alexandria"`), or move a long name to the other line if the other is short. The same limit applies to each line of `hero.role` (about 68 characters).

### `cases[N].image: cannot find 'images/x.png'`

The path is relative to the folder `profile.json` is in, and file names are case-sensitive on GitHub's servers even if they are not on your computer (`Atlas.PNG` is not `atlas.png`). Check the spelling and that the file is committed.

### `cases[N].imageAlt: describe the screenshot ...`

Add one sentence describing what the picture shows. It is what screen readers read out.

### `... KB. It is embedded in the page ...`

A warning, not an error, until 2 MB. The image is inside the page, so every visitor downloads it. Resize to about 1400 pixels wide and save as WebP or a compressed JPEG; under 300 KB is a good target.

### `... still the placeholder YOUR_...`

Only an error with `--strict`, which is what the deploy uses. Replace the value with yours, or, for an optional link you do not have, set it to `""` (or `null` for a project's `live` link).

### `... that is the sample portfolio's text`

Also `--strict` only. The named field still contains words from the original author's portfolio. Rewrite it in your own words.

### `person.github: needed to build the repository links ...`

Either fill in `person.github` or write each project's `repo` as a full `https://` link.

### `The film never mentions the codeforces rating 1204 ...`

A warning. A figure in `ledger` is missing from every part of `tour`. Not wrong, but a visitor who sees different numbers in the film and the page will wonder. See [Keep your numbers in step](make-it-yours.md#keep-your-numbers-in-step).

---

## Deploy problems

### The workflow ran but I get a 404

- **Settings, then Pages, then Source** must say **GitHub Actions**. With any other setting the workflow publishes nowhere visible.
- The address depends on the repository name: `https://<username>.github.io/<repository>/`, with the trailing slash, or just `https://<username>.github.io/` if the repository is named `<username>.github.io`.
- Give it a minute, then try a private window; the browser may be showing a cached 404.

### There is no "Build and deploy" in the Actions tab, or nothing runs

On a new fork GitHub may show a notice that workflows are disabled. Press **I understand my workflows, go ahead and enable them**. Then **Run workflow**.

### `Get Pages site failed` in the "configure-pages" step

Pages is not switched on for the repository yet. Set **Source** to **GitHub Actions** (above), then re-run.

### The "Build the page" step fails

That is the gate working as intended: open the step and read the message; it names the field. Fix `profile.json`, commit, and the workflow starts again by itself. To see the same errors before pushing, run `python3 build.py --strict` on your computer.

### The "Refresh live figures" step shows a warning or a red cross but the deploy succeeded

It is allowed to fail: Codeforces or LeetCode may be down, or a handle may be wrong. The site is published with the last figures it had. See [the live figures](#the-live-figures).

### My changes are not showing

- Did the workflow run? Check the Actions tab for a green tick after your commit.
- Your browser caches pages. Hard-refresh (Ctrl or Cmd + Shift + R), or open a private window.
- A custom domain takes time to settle after a DNS change: see [Deploying](deploy.md#a-custom-domain).

---

## The page looks wrong

### The film is missing, and the page starts straight at the first screen

By design, in two cases: the visitor's system asks for reduced motion, or the address contains a `#` (such as `/#cases`), which means they came for a section. Remove the `#...` from the address, and turn off "reduce motion" in the operating system's accessibility settings, to see it.

### The film stutters on my computer

It is a 3D scene made from CSS, the heaviest thing on the page. Check that hardware acceleration is on in the browser's settings, and that no other tab is using the GPU heavily. On very small graphics budgets the page lowers its own resolution automatically. If it is slow on a recent machine, please open an issue with the browser, operating system and screen size.

### A rectangle of wall, floor or ceiling is missing or black after scrolling fast

This is the kind of fault the [rendering rules](architecture.md#rendering-rules) exist to prevent, and the page already repairs itself a moment after scrolling stops. If it does not, or it happens often, open an issue with the browser, version, window size, display scaling and screenshot. It is worth knowing about.

### A name, a number or a title overflows its box

Text in the film is shrunk automatically to fit, but only down to a point. Shorten the text. The build warns about the lines it can predict (`tour.dialogue`, `hero.role`, `site.description`).

### The whiteboard text does not match the page

The whiteboard is drawn from `tour` (and from `hero` for the little sheet), not from `ledger`. See [Keep your numbers in step](make-it-yours.md#keep-your-numbers-in-step).

### I see a console error about `stats.json`

When you open `dist/index.html` by double-clicking it, the browser blocks the page from reading its neighbour file. Harmless. Preview with `python3 -m http.server -d dist` instead, as in [Make it yours](make-it-yours.md#route-b-on-your-computer).

### The colours are not what I expected

The page opens in its dark look. The round contrast button in the top bar switches it to light, and the browser remembers the choice on that device.

---

## The live figures

### They never change from what I typed

- Check `handles` in `profile.json`: a handle left as `YOUR_...` or empty is skipped, and a misspelt one finds nothing.
- Check the Actions tab: the **Refresh live figures** step should be green. Open it to read the platform-by-platform result, which says either `ok, rating N` or why it failed.
- LeetCode needs the username that appears in your profile's address (`leetcode.com/u/<username>`), not your display name.
- LeetCode only reports a **contest rating** if you have entered contests. Without one, there is nothing to show.

### They stopped updating weeks ago

GitHub switches scheduled workflows off in a public repository after 60 days with no activity. A commit, or **Run workflow**, turns them back on. Details in [Deploying](deploy.md#live-figures).

### The film shows an old rating

The film is drawn at build time and keeps the numbers in `profile.json`. Update them there. See [Live figures](deploy.md#live-figures).

---

## Still stuck

Open an issue. The things that make it quick to solve:

1. The exact error text, copied, not paraphrased.
2. What you changed last.
3. For a visual problem: browser and version, operating system, window size, and a screenshot. `python3 scripts/screenshots.py` makes a set.
4. Whether `python3 build.py --profile examples/sheldon/profile.json` works on your machine. If it does, the problem is in your profile; if it does not, the problem is in your setup.
