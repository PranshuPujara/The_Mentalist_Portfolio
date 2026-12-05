# Make it yours

This guide takes you from "I like this" to your own portfolio on your own address. Plan on about an hour, most of it spent writing about yourself.

You change **one file**, `profile.json`, plus a few screenshots. You do not need to edit HTML, CSS or JavaScript, and keeping it that way is what makes it easy to pull in improvements from the original later.

**Fastest: let an AI assistant do it.** The [README](../README.md#make-it-yours-in-one-prompt) has a prompt you paste into any coding assistant; it interviews you and fills in `profile.json` for you. This guide is the manual version, and what the assistant follows.

Two routes, same result:

- **[Route A: in the browser](#route-a-in-the-browser)**. Nothing to install. Good if you have never used git on your own computer.
- **[Route B: on your computer](#route-b-on-your-computer)**. Lets you preview before you publish. Good if you are comfortable in a terminal.

Either way, read [Before you start](#before-you-start) first. It is short and saves most of the rework.

---

## Before you start

**Gather these.** Writing goes faster with them open in another tab:

- Your name, and a few lines about what you do and what you are studying or working on.
- **Three projects** you want to show. The page is composed around exactly three: three tags on the first screen, three pinned cards in the film, three case files. If you have more, choose the three that say the most about you. If you have fewer, pad with something honest, like writing, open-source work or a course project.
- A **screenshot of each project** (PNG, JPEG or WebP, about 1400 pixels wide, under 300 KB each).
- Your numbers, if you have them: competitive-programming ratings, contest results, open-source contributions, hackathon placings. They appear in several places, see [Keep your numbers in step](#keep-your-numbers-in-step).
- Your links: GitHub username, LinkedIn handle, email, a resume link, and a repository name for each project.

**The film talks about you.** Nine short exchanges between agents in a case room, a handful of slips pinned to the whiteboard, and four small monitors. This is the memorable part of the site and also the part most easily left half-edited. It is covered step by step below.

**Use your own words.** The text in this repository is the original author's. Replacing all of it is the point; the build will warn you, and the deploy will refuse to publish, if sample text is still there.

---

## Route A: in the browser

### 1. Fork

On the repository page, press **Fork**, then **Create fork**. You now have your own copy under your account. Name it whatever you like. If you name it `<your-username>.github.io`, your site will live at `https://<your-username>.github.io/`; any other name puts it at `https://<your-username>.github.io/<name>/`.

### 2. Edit `profile.json`

Open `profile.json` in your fork and press the **pencil icon** (Edit this file). Work through it from top to bottom. [Profile reference](profile-reference.md) explains every field, and the file itself autocompletes and flags mistakes as you type.

A good order:

1. `person`, `handles` and `site`: who you are and your links.
2. `hero`: the first screen. Read it aloud; it should sound like you.
3. `subject`: your dossier and the paragraph "in your own words".
4. `cases`: the three projects.
5. `toolkit` and `ledger`: skills and numbers.
6. `palace`, `fieldNotes`: the rest of the page.
7. `tour`: the film. Do this last, because it repeats facts from the other sections.

Leave anything you do not have **empty** (`""`) rather than deleting the line. Empty links and buttons are hidden automatically. A value that still starts with `YOUR_` is a placeholder and will stop the deploy; that is deliberate.

Commit when you reach a good stopping point: **Commit changes** at the top right, straight to `main`. Nothing goes live until you turn Pages on in step 4, so you can take your time.

### 3. Add your screenshots

In your fork, open the `images` folder, choose **Add file, then Upload files**, and drop your screenshots in. Name them plainly: `my-project.webp`.

Then, in each of your three entries under `cases` in `profile.json`:

```json
"exhibit": "card",
"image": "images/my-project.webp",
"imageAlt": "A dark dashboard with a line chart and a list of routes.",
"caption": "the dashboard, as users see it",
```

`imageAlt` is required: it is what screen readers say. A project without an `image` shows a sealed evidence sheet instead, which looks intentional but says nothing.

> The three other `exhibit` values (`forgesolve`, `restaurant`, `rescuel`) are the hand-drawn animated exhibits of the original portfolio and belong to those projects. Use `"card"`.

### 4. Turn on GitHub Pages

In your fork: **Settings, then Pages**. Under **Build and deployment**, set **Source** to **GitHub Actions**.

Then open the **Actions** tab. GitHub may show a notice that workflows are disabled on a new fork; if it does, press the green **I understand my workflows, go ahead and enable them** button. Scheduled runs (the live figures) stay off until you do.

### 5. Publish

In the **Actions** tab, choose **Build and deploy** on the left, then **Run workflow**. It takes about a minute.

- **Green tick:** open the link shown under the job, or go to your Pages address.
- **Red cross:** open the failed run and then the **Build the page** step. The message names the field and says how to fix it, for example `cases[1].imageAlt: describe the screenshot in one sentence`. Fix it in `profile.json`, commit, and the workflow runs again by itself.

From now on, **every commit to `main` publishes**, and the live figures refresh every six hours (see [Deploying](deploy.md#live-figures)).

---

## Route B: on your computer

You need git and Python 3.8 or newer. Nothing else is installed: the build uses only the standard library.

```sh
git clone https://github.com/<your-username>/<your-fork>.git
cd <your-fork>

# edit profile.json in any editor. VS Code will autocomplete it.

python3 build.py --check          # is profile.json valid? plain-English problems, if any
python3 build.py                  # writes dist/index.html
python3 -m http.server -d dist    # open http://localhost:8000
```

Open `http://localhost:8000` and scroll. (Open it through the local server rather than double-clicking `index.html`: the live-figures file cannot load from a `file://` address, and the page will log a harmless error.)

To keep the preview honest, look at it at phone width too: browser developer tools, then the device toolbar.

For screenshots of the film and every section in one go, which is handy when you want to look carefully:

```sh
pip install playwright && playwright install chromium
python3 scripts/screenshots.py                    # desktop, into out/screenshots/
python3 scripts/screenshots.py --size 390x844     # phone
```

When you are happy: `git add -A && git commit -m "My portfolio" && git push`, then do steps 4 and 5 of Route A once.

`python3 build.py --strict` is what the deploy runs. If it passes on your machine, the deploy will pass.

---

## Keep your numbers in step

Some facts appear in more than one place, because the film shows them as drawn text and the page shows them as live, animated figures. Change one and you must change the others. The build warns when a rating in `ledger` is never mentioned in `tour`, but it cannot know about every repeat.

| If you change... | Also check |
|---|---|
| A rating, rank or count in `ledger` | `tour.slips`, `tour.monitors`, `tour.summary`, and the matching lines of `tour.dialogue` |
| A project's name | its `board.line`, and any dialogue that mentions it |
| Your pronouns | `subject.filedBy`, `subject.wordsCredit`, `tour.question`, and every `tour.dialogue` line that says he or she |
| Your city | `tour.city` (the map on the whiteboard) and `tour.dialogue` |
| Which platforms you use | the `ledger` rows and `handles`; delete a row you have no figure for |

Do not have a Codeforces or CodeChef rating? Delete that row from `ledger`. Only the rows you keep are drawn, and the film's monitors accept any label and value you give them (`tour.monitors.left` can read `GITHUB`, `5.2K stars`, for example).

---

## Writing the film

The film is nine exchanges. Each is two lines: a question from one agent and an answer from another. Together they should tell a visitor, in the order a stranger would ask, who you are and why they should keep scrolling.

The original uses this arc, which works for anyone:

1. What do we got? *(a stock opener: keep it or write your own)*
2. Whose is it? Your name, your stage.
3. What do you do? Your field, where.
4. Is the subject awake? *(a joke about thinking: keep or rewrite)*
5. What do you do all day? Your volume of work.
6. What are your ratings or credentials?
7. Anything out in the open? Open source, publications.
8. Are you ranked? A competition, a placing.
9. So what did you build? *(points at the board: keep the idea, change the words if you like)*

Keep each line under 60 characters. Longer ones wrap to two lines on a phone, and the build warns you. The em dash at the start of each line is part of the style; keep it.

Read them aloud. A line that makes you wince will make a stranger wince.

---

## What not to change (yet)

- **The number of cases (three), dialogue exchanges (nine), palace rooms (six), slips (four).** The scene is composed around them. The build says so if a count is wrong.
- **Anything in `src/` or the Python files.** You are free to, it is your fork, but doing so makes it harder to take later improvements. When you are ready to go further, [Going further](#going-further) lists the safe places.

---

## Going further

Once your content is right, these are the usual next steps, from least to most invasive:

- **A custom domain:** [Deploying](deploy.md#a-custom-domain).
- **Colours:** the whole palette is a list of variables at the top of `src/style.css` (`--paper`, `--ink`, `--burg`, `--gold`, and so on) with a dark set in `build.py` (`DARK`). Change a variable and everything that uses it follows.
- **Section titles and the wording around them** ("Three Open Cases", "The Evidence Room", the cold-read at the end): these are in `src/body.html`. Everything there is plain text you can edit, except the `{{...}}` markers: those are filled from your profile, so leave them alone.
- **Fonts:** the three typefaces are embedded from `src/*.woff2`; swap a file for another font of the same role. Note that `metrics.py` holds the widths of the originals, which the build uses to fit text on the whiteboard, so very different fonts will need that table regenerated.
- **A different number of cases, or a new kind of exhibit:** see [Architecture](architecture.md#adding-an-exhibit-kind).

---

## Keeping your fork up to date

If you only edited `profile.json` and `images/`, updates from the original are painless:

```sh
git remote add upstream https://github.com/<original-owner>/<original-repo>.git   # once
git fetch upstream
git merge upstream/main
```

If git reports a conflict in `profile.json` (it will if the original author edited their own content), keep yours:

```sh
git checkout --ours profile.json
git add profile.json
git commit
```

(In a merge, "ours" is your fork.) Then run `python3 build.py --check`: if an update added a new field to the profile, the check tells you which one.

You never have to update. The page keeps working exactly as it is.

---

## Before you share the link

A short pass that catches the things people notice:

- [ ] No `YOUR_` left anywhere (the deploy enforces this).
- [ ] You can read every line of the film without cringing, and every number matches your other sections.
- [ ] Pronouns are right everywhere ([table above](#keep-your-numbers-in-step)).
- [ ] Every project has a real screenshot, not the sealed sheet, and a clear one-sentence `brief`.
- [ ] The repository's **About** box has your site address (the gear icon next to *About*), so the link shows on the repo page.
- [ ] You opened the live site on your phone.

---

## Etiquette

You are welcome to fork, reshape and publish. Please make it yours: your words, your name, your projects. Do not publish someone else's name, photo or achievements as your own, and do not copy the original author's text or images. If you share a screenshot of your finished site, crediting the project is appreciated but not required. [LICENSE](../LICENSE) and [NOTICE.md](../NOTICE.md) have the details.
