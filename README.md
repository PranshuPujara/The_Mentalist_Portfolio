# Pranshu Pujara: portfolio

**Live site: https://pranshu.tech/**

A portfolio built as a case file. A short film plays first: a late-night case room, agents talking about one open file, and a camera that settles on a whiteboard where three projects are pinned. Scroll to move through it; the page opens up behind it.

![The hero: a case file with the name blacked out](docs/img/hero.jpg)

It is one self-contained HTML file, generated from one data file. There is no framework, no bundler and nothing to install. It is open source: **fork it and make it yours.**

---

## Make it yours in one prompt

You do not need to write code, and you do not need to understand any of it. You fork the repository, open it in an AI coding assistant, paste one prompt, and answer questions about yourself. The assistant fills in a single file, checks it, shows you the result, and walks you through publishing it. Plan on 20 to 30 minutes, most of it spent answering.

**1. Fork.** Press **Fork** at the top right of this page, then **Create fork**.

**2. Open your fork in an AI assistant.** Clone it and open the folder in any assistant that can edit files and run commands: Claude Code, Cursor, Windsurf, GitHub Copilot's agent mode, Codex, Gemini CLI and the like.

**3. Paste this.** Use the copy button at the top right of the box.

```text
I forked this repository to turn it into my own portfolio website. You are working inside my fork.

First read AGENTS.md, README.md, docs/profile-reference.md and docs/make-it-yours.md. They explain how this project works and the rules for changing it.

Then do this, in order:

1. Interview me. Ask in small batches, not one long list: who I am and what I do now, my three best projects, my numbers (ratings, contests, open-source work, awards), my links, and what I want a visitor to remember. I can paste a resume, a LinkedIn "About" or links instead of typing. If I don't know something, leave it out. Never invent a fact, number, date, employer or link.

2. Write my answers into profile.json, replacing every piece of the original author's text, including the film's dialogue. Edit only profile.json and add my screenshots to images/. Do not touch the code, the workflows or the docs. Keep to the exact counts and length limits the validator enforces. Use examples/sheldon/profile.json only as a guide to structure and tone, and never copy its text.

3. Run `python3 build.py --check` and fix everything it reports. Tell me in plain words about anything you couldn't fix.

4. Build it, serve it locally, and tell me how to open it. Take my feedback and repeat until I say it's done.

5. When I'm happy, `python3 build.py --strict` must pass. Then walk me through publishing it with GitHub Pages (docs/deploy.md), one click at a time.

Rules: everything in profile.json becomes public, so leave out phone numbers, home addresses and anything I haven't confirmed. Don't commit or push unless I tell you to. Don't use names, characters or quotes from any TV show. At the end, list everything that is still a placeholder or unconfirmed.
```

That is the whole job. The assistant reads [`AGENTS.md`](AGENTS.md) on its own, which holds the detailed rules, so even a one-line request such as "make this my portfolio" works.

**Have these ready** (or tell the assistant where to find them):

- Your name, and a few lines on what you do or study.
- Three projects, each with one result you are proud of, and a screenshot (PNG, JPEG or WebP, about 1400 pixels wide, under 300 KB).
- Your numbers, if you have them: ratings, ranks, open-source contributions, awards.
- Your links: GitHub, LinkedIn, email, a resume, a repository for each project.

<details>
<summary><b>No coding assistant? Use a normal chat window instead.</b></summary>

<br>

Any chat assistant can do the writing; you do the pasting. Open a chat, paste the prompt below, then paste the text of two files from this repository after it (on GitHub, open each file, press **Raw**, select all, copy): [`profile.json`](profile.json) and [`docs/profile-reference.md`](docs/profile-reference.md).

```text
I'm making a portfolio website from an open-source template. The whole site is generated from one JSON file. I'll paste that file and its field reference below.

Interview me, then write my complete profile.json:

- Ask in small batches: who I am and what I do now, my three best projects, my numbers, my links, and what I want a visitor to remember. I can paste a resume or LinkedIn text instead of typing.
- Never invent a fact, number, date, employer or link. If I don't know something, leave it out or keep the YOUR_ placeholder.
- Replace every piece of the sample author's text. Keep the same keys and structure, the exact counts (3 cases, 9 dialogue exchanges, 4 slips, 4 monitors, 6 palace rooms) and the length limits in the reference.
- The film dialogue (tour.dialogue) must tell a stranger who I am, using only facts I gave you.
- Don't put anything private in it, such as a phone number or home address. Everything in the file is public.
- When I say I'm happy, give me the whole file as one JSON code block, and list anything still unconfirmed.

If GitHub's build later reports an error, I'll paste it here and you will fix the file.

--- profile.json ---
(paste it here)

--- docs/profile-reference.md ---
(paste it here)
```

Then, on GitHub: open `profile.json` in your fork, press the pencil icon, replace everything with the assistant's answer, and commit. Upload your screenshots with **Add file, Upload files** into the `images` folder. Finally, in **Settings, then Pages**, set the source to **GitHub Actions**, and run **Build and deploy** from the **Actions** tab.

</details>

<details>
<summary><b>Prefer to do it by hand?</b></summary>

<br>

Everything personal lives in one file, [`profile.json`](profile.json). You never touch the code.

1. **Fork** this repository.
2. In your fork, open **`profile.json`** and replace the text with yours (the pencil icon edits it in the browser). The file autocompletes and flags mistakes in editors that support JSON Schema.
3. Add a screenshot of each project to `images/`.
4. In **Settings, then Pages**, set the source to **GitHub Actions**.
5. Open the **Actions** tab, enable workflows, and run **Build and deploy**.

Your site appears at `https://<your-username>.github.io/<your-repo>/` a minute later. The full guide, with the browser-only route, previewing on your own computer and how to keep your fork up to date, is [docs/make-it-yours.md](docs/make-it-yours.md).

</details>

![A fork of this project with a different person's details](docs/img/fork-example-case.jpg)

*A finished fork. [`examples/sheldon/profile.json`](examples/sheldon/profile.json) is a made-up person; build it with `python3 build.py --profile examples/sheldon/profile.json` to see every field in use.*

### Why it is safe to hand this to an AI

- **One file changes.** The assistant is told to edit only `profile.json` and your screenshots, so your fork stays easy to update from the original.
- **Mistakes are caught, not published.** The validator explains every problem in plain words, and the deploy refuses to run while a placeholder or any of the original author's text is left in.
- **Nothing goes live by itself.** Publishing is a button you press on GitHub; the assistant is told not to commit or push without you.
- **Nothing private by default.** It is told to leave out phone numbers and addresses and to ask before adding anything you have not confirmed.

---

## For developers

If you are the kind of person who reads the source before forking, this is the short version.

| | |
|---|---|
| **Shape** | `profile.json` → `validate.py` → `build.py` → one static `dist/index.html` (about 900 KB: fonts, images and scripts inlined) with a 630 KB rain-and-thunder recording next to it that is only fetched if a visitor turns the sound on. |
| **Dependencies** | None. Python 3.8+ standard library at build time (tested on 3.11, 3.12 and 3.13); no packages, no bundler, no framework at run time. |
| **Deterministic** | The same profile builds to a byte-identical file, on all three tested Python versions. |
| **Content contract** | `profile.schema.json` for editor autocomplete, plus a validator with plain-English errors. `--strict` also fails on leftover `YOUR_*` placeholders and leftover sample text; the deploy workflow uses it. |
| **Film** | A 3D scene drawn with CSS and SVG, written to avoid compositor tile loss: whole-pixel layers, only what can reach the frame is drawn, no blend modes or backdrop filters in the scene. The camera stays close behind the scroll position. Rules and reasons are in [`docs/architecture.md`](docs/architecture.md). |
| **Page performance** | The hero is pinned with CSS `sticky`, the finished film is switched off with `content-visibility`, and no per-frame writes go to inherited custom properties on large subtrees. |
| **Privacy** | The page itself sets no cookies or trackers. It loads nothing from another site apart from Microsoft Clarity analytics and the optional live Codeforces figure (see [`docs/deploy.md`](docs/deploy.md)). |
| **Motion** | The film is skipped for visitors who ask for reduced motion, and when a link points at a section (`/#cases`). There is a "Skip to the file" button throughout. |
| **CI** | Pull requests and pushes to other branches build your profile and the example, and fail if the example contains any of the original author's text. Pushes to `main` (and a schedule every six hours, for live figures) deploy to GitHub Pages in strict mode. |
| **Staying current** | Keep your changes in `profile.json` and merging upstream is conflict-free; the one expected conflict, `profile.json`, is resolved by keeping yours. See [make-it-yours](docs/make-it-yours.md#keeping-your-fork-up-to-date). |

```sh
python3 build.py                  # reads profile.json, writes dist/index.html
python3 -m http.server -d dist    # then open http://localhost:8000
python3 build.py --check          # only validate profile.json
python3 build.py --strict         # also refuse placeholders and sample text (what deploy runs)
python3 build.py --profile examples/sheldon/profile.json --out /tmp/example
```

### The guides

| If you want to... | Read |
|---|---|
| Turn this into your own portfolio | [Make it yours](docs/make-it-yours.md) |
| Know what every field does, and its limits | [Profile reference](docs/profile-reference.md) |
| Publish somewhere else, use a custom domain, or understand the live figures | [Deploying](docs/deploy.md) |
| Fix an error message or a page that looks wrong | [Troubleshooting](docs/troubleshooting.md) |
| Understand the film and the build before changing the code | [Architecture](docs/architecture.md) |
| Send a fix or an improvement | [Contributing](CONTRIBUTING.md) |
| Point an AI assistant at the right rules | [AGENTS.md](AGENTS.md) (also read as `CLAUDE.md`) |

### What is in here

```
profile.json           all personal content: the one file to edit
profile.schema.json    editor autocomplete and checking for profile.json
images/                your project screenshots go here
build.py               assembles the page (run this)
validate.py            checks profile.json and explains mistakes in plain words
content.py gen.py      read the profile and draw the page's sections as HTML and SVG
tour_scene.py tour_art.py   draw the film's room, figures and whiteboard
metrics.py             text widths for the typefaces, so the build can fit text without a font library
src/                   page markup, styles, scripts and the fonts
scripts/               live-figure refresh, a screenshot helper, and the link-preview picture
tests/                 the test suite (python3 -m unittest discover -s tests -v)
examples/sheldon/      a complete example fork with a made-up person
docs/                  the guides
AGENTS.md CLAUDE.md    rules for AI coding assistants
.github/workflows/     CI (tests, strict build) and deploy
```

Not sure where to start? The short guides live in [`docs/`](docs/): [make it yours](docs/make-it-yours.md), [profile reference](docs/profile-reference.md), [deploying](docs/deploy.md), [troubleshooting](docs/troubleshooting.md) and [architecture](docs/architecture.md). Contribution rules are in [CONTRIBUTING.md](CONTRIBUTING.md); the rules for AI assistants are in [AGENTS.md](AGENTS.md).

### Notes

- **Browsers.** Developed and tested in Chrome. The film is a 3D scene drawn with CSS, which current Firefox and Safari also support, but they have had much less testing here; please report anything odd. The film is the heaviest part of the page.
- **Inspiration.** The mood comes from the television series *The Mentalist*. This project is an unofficial fan homage: it contains no footage, artwork, names or likenesses from the show, and every figure in the film is an original, faceless drawing.
- **Credits and licence.** Code is MIT licensed. The author's own text, name and images are not; fonts keep their own licences. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md) before you copy anything.
