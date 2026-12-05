# Pranshu Pujara: portfolio

**Live site: https://YOUR_GITHUB_USERNAME.github.io/YOUR_REPO/**

A portfolio built as a case file. A short film plays first: a late-night case room, agents talking about one open file, and a camera that settles on a whiteboard where three projects are pinned. Scroll to move through it; the page opens up behind it.

![The hero: a case file with the name blacked out](docs/img/hero.jpg)

It is one self-contained HTML file. There is no framework, no bundler and nothing to install: a Python script reads `profile.json` and writes the page. It is open source, so you can fork it and make it yours.

![The whiteboard at the end of the film](docs/img/film-board.jpg)

## Make one for yourself

Everything personal lives in one file, [`profile.json`](profile.json). You do not need to touch the code.

1. **Fork** this repository (the Fork button, top right).
2. In your fork, open **`profile.json`** and replace the text with yours. The pencil icon edits it right in the browser.
3. Add a screenshot of each project to `images/` (optional, but it makes the page).
4. In **Settings, then Pages**, set the source to **GitHub Actions**.
5. Open the **Actions** tab, enable workflows, and run **Build and deploy**.

Your site appears at `https://<your-username>.github.io/<your-repo>/` a minute later. If something in `profile.json` is wrong or still a placeholder, the build stops and tells you which field to fix, so an unfinished page is never published.

**[Read the full guide: docs/make-it-yours.md](docs/make-it-yours.md)**. It covers the browser-only route, previewing on your own computer, what each field does, and how to keep your fork up to date.

![A fork of this project with a different person's details](docs/img/fork-example-case.jpg)

*A finished fork. [`examples/mira/profile.json`](examples/mira/profile.json) is a made-up person; build it with `python3 build.py --profile examples/mira/profile.json` to see every field in use.*

## The guides

| If you want to... | Read |
|---|---|
| Turn this into your own portfolio | [Make it yours](docs/make-it-yours.md) |
| Know what every field in `profile.json` does and its limits | [Profile reference](docs/profile-reference.md) |
| Publish somewhere other than GitHub Pages, use a custom domain, or understand the live figures | [Deploying](docs/deploy.md) |
| Fix an error message or a page that looks wrong | [Troubleshooting](docs/troubleshooting.md) |
| Understand how the film and the build work before changing the code | [Architecture](docs/architecture.md) |
| Send a fix or an improvement | [Contributing](CONTRIBUTING.md) |

## Build it locally

You need Python 3.8 or newer (tested on 3.11, 3.12 and 3.13). Nothing else: the build uses only the standard library.

```sh
python3 build.py                  # reads profile.json, writes dist/index.html
python3 -m http.server -d dist    # then open http://localhost:8000
```

`python3 build.py --check` only validates `profile.json`. `python3 build.py --strict` also refuses to build while any `YOUR_*` placeholder or leftover sample text remains, which is what the deploy workflow uses.

## What is in here

```
profile.json           all personal content: the one file to edit
profile.schema.json    makes editors autocomplete and check profile.json as you type
images/                your project screenshots go here
build.py               assembles the page (run this)
validate.py            checks profile.json and explains mistakes in plain words
content.py gen.py      read the profile and draw the page's sections as HTML and SVG
tour_scene.py tour_art.py   draw the film's room, figures and whiteboard
metrics.py             text widths for the two typefaces, so the build can fit text without a font library
src/                   page markup, styles, scripts and the three fonts
scripts/               live-figure refresh and a screenshot helper
examples/mira/         a complete example fork with a made-up person
docs/                  the guides
.github/workflows/     build and deploy, and a check for pull requests
```

## Notes

- **Browsers.** Developed and tested in Chrome. The film is a 3D scene drawn with CSS, which current Firefox and Safari also support, but they have had much less testing here; please report anything odd. The film is the heaviest part of the page. It is skipped for visitors who ask their system for reduced motion, and when a link points to a section (`/#cases`).
- **Inspiration.** The mood comes from the television series *The Mentalist*. This project is an unofficial fan homage: it contains no footage, artwork, names or likenesses from the show, and every figure in the film is an original, faceless drawing.
- **Credits and licence.** Code is MIT licensed. The author's own text, name and images are not; fonts keep their own licences. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md) before you copy anything.
