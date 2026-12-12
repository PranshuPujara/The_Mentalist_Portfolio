# Profile reference

Every field in [`profile.json`](../profile.json), what it controls, and its limits. The file is plain JSON:

- Text goes in `"double quotes"`. Lists go in `[ ]`, objects in `{ }`.
- Items are separated by commas, with **no comma after the last item**. A stray comma is the most common mistake, and the build points at the line.
- To put a double quote inside text, write `\"`. Apostrophes and accents are fine as they are.
- Run `python3 build.py --check` at any time to validate. The same checks run in the deploy.
- Editors that read [`profile.schema.json`](../profile.schema.json) (VS Code does automatically, because of the `$schema` line at the top) autocomplete field names and underline mistakes.

Two small markers work inside some text:

| Marker | Where | Effect |
|---|---|---|
| `==a phrase==` | `subject.words` | Highlighter-pen emphasis. |
| `[[70+]]` | `cases[].finds` | The number counts up from zero when it scrolls into view. Works with a `#` in front (`[[#12]]`), a `+` after, or commas (`[[2,400]]`). Anything that is not a plain number (`[[91%]]`, `[[2nd]]`) is just made bold and shown as written. |

Contents: [person](#person) · [handles](#handles) · [sync](#sync) · [site](#site) · [hero](#hero) · [subject](#subject) · [cases](#cases) · [toolkit](#toolkit) · [ledger](#ledger) · [palace](#palace) · [fieldNotes](#fieldnotes) · [tour](#tour)

---

## person

Who you are and how to reach you.

| Field | Required | What it does |
|---|---|---|
| `first` | yes | First line of the big headline on the first screen. It is set in capitals at a very large size, so it must fit on one line: about 9 or 10 average-width capital letters (an `I` is narrow, a `W` is wide). The build measures it and refuses names that would overflow. |
| `last` | yes | Second line of the headline. Same limit. If you go by one name, put a short word of your own on the second line. |
| `initials` | yes | Two or three letters for the round badge in the navigation bar and the browser-tab icon. |
| `email` | no | Shown under the contact buttons and used for the Email button. Empty hides both. |
| `github` | yes\* | Your username only (`octocat`, not a link). Used for the GitHub button and to build each project's repository link. \*Not needed if every case's `repo` is a full link. |
| `linkedin` | no | The part after `linkedin.com/in/`. Empty hides the button. |
| `x` | no | Your X username (`octocat`, with or without the @). Empty or missing hides the button. |
| `instagram` | no | Your Instagram username (with or without the @). Empty or missing hides the button. |
| `resume` | no | A full `https://` link to your resume. Empty hides the button. |

## handles

Competitive-programming usernames. They link the "Cross-examine the witnesses" line under the evidence and feed the live figures ([Deploying](deploy.md#live-figures)).

| Field | What it does |
|---|---|
| `codeforces`, `leetcode`, `codechef` | Your username on each. Empty, or still `YOUR_...`, hides that link and skips that platform's live figures. Letters, digits, `.`, `_` and `-` only. |

## sync

Optional. Tunes the live figures. Leave it out to use the defaults.

| Field | Default | What it does |
|---|---|---|
| `directCodeforces` | `true` | Also ask Codeforces from each visitor's browser, so a visitor sees today's rating even between scheduled refreshes. `false` relies on the scheduled refresh only. |
| `refreshMinutes` | `10` | How often a tab left open re-reads the figures. 1 to 1440. |
| `deductions` | `true` | The small handwritten "observed" and "deduced" notes next to each live figure. `false` hides them. |

## site

| Field | What it does |
|---|---|
| `title` | The browser-tab title, and the title in link previews. |
| `description` | The sentence search engines and link previews show. About 160 characters reads best; the build warns above 200. |
| `url` | Optional. The address the site will live at, starting with `https://` (for GitHub Pages: `https://name.github.io/repo/`). With it, a shared link shows a picture: the build adds the canonical address and the preview tags, and copies `images/og.jpg` next to `index.html`. Without it the build warns and shared links show text only. Draw the picture with `python3 scripts/og.py`. |

## hero

The first screen: a case file with your name blacked out until the visitor opens it.

| Field | What it does |
|---|---|
| `typed` | **Two** typewriter lines above your name. |
| `role` | **Two** lines under your name, blacked out and revealed with it. Each must fit on one line, about 68 characters. |
| `quote` | **Two** lines of handwriting that appear when the file opens. |
| `stamp` | **Two** words for the red stamp in the corner, each under 14 characters. |
| `tape` | The short line on the strip of tape at the bottom. |

The film's whiteboard shows a miniature of this same sheet, drawn from these same fields, so the camera's cut from the whiteboard to the real page lines up. You do not have to do anything for that.

## subject

The "Subject" section: your dossier, and a paragraph in your own words.

| Field | What it does |
|---|---|
| `lede` | One sentence under the section title. |
| `filedBy` | A typed line above the dossier. **Mind the pronoun**: "as filed by the subject himself / herself / themself". |
| `fields` | The dossier rows, top to bottom. 4 to 8 reads best (the validator warns outside that range). Each row is `{ "label": "...", "value": "..." }`. |
| `fields[].circle` | Optional. A piece of `value` to circle in red ink, such as a grade. It must appear inside `value`. |
| `fields[].note` | Optional. A handwritten word after the circled value (`"noted."`). |
| `words` | A paragraph in your own words. Wrap a phrase in `==` to highlight it. |
| `wordsCredit` | The line under the paragraph: `"In her own words."` |

## cases

Your three projects. **Exactly three**: the first screen, the film and the case section are composed around that number.

| Field | Required | What it does |
|---|---|---|
| `title` | yes | The project's name. Under about 24 characters; longer names are shrunk on the whiteboard. |
| `stamp` | yes | One or two short words for the red stamp beside the title (`["Deployed"]`, `["Open", "source"]`). |
| `brief` | yes | Two sentences: what it is, and why anyone would want it. |
| `tools` | yes | The technology, as a short sentence. Appears as "Built with ...". |
| `finds` | yes | 2 to 5 short findings. They appear one at a time as the visitor scrolls past, and (with a hand-drawn exhibit) drive its animation. Use [[ ]] to count a number up. |
| `repo` | yes | The repository's **name** under your GitHub account (the link is built from `person.github`), or a full `https://` link. |
| `live` | no | A link to the running project. `null` hides the "Visit the scene" button. |
| `exhibit` | yes | `"card"` shows your own screenshot. The other three values are the hand-drawn exhibits of the original portfolio, each usable once; see below. |
| `image` | with `card` | A path to a PNG, JPEG, WebP or GIF, relative to `profile.json` (`images/my-project.webp`). About 1400 px wide and under 300 KB. It is embedded in the page, so every visitor downloads it: the build warns above 350 KB and refuses above 2 MB. Leave it out to show a sealed evidence sheet. |
| `imageAlt` | with `image` | One sentence describing the screenshot, for people who cannot see it. Required. |
| `caption` | no | A handwritten caption under the screenshot. |
| `visitorLikes` | yes | One sentence addressed to a visitor who lingers on this case, which the closing "cold read" turns into an observation: `"You like systems that explain themselves."` |
| `board.line` | no | A short typed line under the project's title on the whiteboard. Empty for none. |

**The hand-drawn exhibits** (`forgesolve`, `restaurant`, `rescuel`) are drawings made for the three original projects: a problem grid with a streak, a set of analytics charts, and a crash-detection trace. They are included so the original keeps working, and are not meant for other projects. If you want to build your own, see [Architecture](architecture.md#adding-an-exhibit-kind).

## toolkit

Your skills, grouped. 1 to 6 groups, and a visitor can filter them by project.

| Field | What it does |
|---|---|
| `title` | The group's label (`"Primary Instruments"`). |
| `icon` | One of `nib`, `square`, `lens`, `compass`, `flask`, `watch`, `book`, `reel`, `gear`, `tree`, `brain`. |
| `big` | `true` makes this the large group. Use it on one group, usually your main language. |
| `also` | A small line under the group (`"also HTML, CSS"`). |
| `items` | A list of `["Name", "1 3"]`: the skill, and the project numbers that used it (`""` for none). The numbers drive the project filter. |

## ledger

"The Evidence Room": your numbers as labelled exhibits, lettered A, B, C in order. 3 to 10 rows. Each row has a `kind`:

| `kind` | Fields | What is drawn |
|---|---|---|
| `leetcode` | `rating`, `topPercent` | A rating and a percentile bar. `topPercent` is the share of rated users above you: `13.47` means the top 13.47 percent. One row at most. **If you do not know your percentile, do not guess one: leave this row out and use a `stat` row instead** (`value`, `label`, `note`), for example `"value": "1892", "label": "LeetCode contest rating"`. |
| `codeforces` | `rating` | A rating on a band gauge. Bands and titles (Newbie to Legendary Grandmaster) are worked out from the rating. One row at most. |
| `codechef` | `peak` | Your peak rating on a star-band gauge. One row at most. |
| `rank` | `value`, `rank`, `of`, `label`, `note` | A placing: `rank` out of `of`, drawn as a bar. `value` is the headline as shown, such as `"#14"`. |
| `stat` | `value`, `label`, `note` | A plain figure. `value` is shown as written. A plain number (`"26"`), a `+` number (`"950+"`) or a `#` number counts up; anything else (`"2nd"`) does not. |

`label` can be set on the rating rows too, to replace the default ("LeetCode rating"). `note` is the small handwritten line beside a figure. Fields not listed for a kind are ignored.

The `leetcode` and `codeforces` rows are the ones the live figures update. A row you do not have a figure for: delete it.

## palace

The "memory palace": six rooms for the things you keep returning to. **Exactly six**.

| Field | What it does |
|---|---|
| `name` | The room's name (`"The Laboratory"`). |
| `note` | A line about it. |
| `icon` | One of `flask`, `watch`, `book`, `reel`, `gear`, `tree`, `nib`, `square`, `lens`, `compass`, `brain`. |

## fieldNotes

1 to 5 short notes above the contact buttons. Each is `{ "label": "...", "text": "..." }`, for example "Field work", "Under study", "The next case".

## tour

The film that plays before the page. See [Writing the film](make-it-yours.md#writing-the-film) for how to approach it.

| Field | What it does |
|---|---|
| `question` | The handwritten question on the whiteboard, such as `"who is she?"`. Under 18 characters. |
| `city` | The label on the small map pinned to the whiteboard. Capitals look best. |
| `summary` | One sentence of facts for screen readers: the film's text alternative, since a visitor using one cannot see it. Include your name and your headline numbers. |
| `dialogue` | **Nine** exchanges, each `["question", "answer"]`. Keep every line under 60 characters, starting with `— `. |
| `slips` | **Four** slips of paper pinned to the whiteboard. Each is `{ "label": "...", "value": "..." }`: a small red capitalised label and a figure. Text is shrunk to fit its slip. |
| `monitors.left` | The large monitor: `label`, `value`, `note`, and `fill` (0 to 1: the length of the bar under the value). |
| `monitors.right` | A small monitor beside it: `label`, `value`, `note`. |
| `monitors.commits` | A grid of green squares with two lines of text: `line1`, `line2`. |
| `monitors.rank` | A dark monitor: `label`, `value`, `note`. |

The monitors accept any text, not only coding platforms: `"label": "STARS"`, `"value": "5.2K"`, `"note": "on one repo"` is fine. Keep values short; they are shrunk to fit, but a long one shrinks to unreadable.

---

## The checks the build runs

Beyond the field rules above, the build also:

- measures `person.first`, `person.last` and `hero.role` and stops if one cannot fit its line;
- confirms every image exists, is a real image, and is not too large;
- warns if a rating in `ledger` is never mentioned in `tour`;
- with `--strict` (the deploy), also stops on any value still beginning `YOUR_`, and on any leftover text from the original portfolio ("Pranshu", "Nirma", "ForgeSolve" and so on). That second check is skipped while `person.first` is still the original author's, so the original's own site can build.

Every message names the exact field, for example `cases[1].imageAlt: describe the screenshot in one sentence, for people who cannot see it.`
