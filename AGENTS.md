# Instructions for AI coding assistants

This file is read automatically by most coding assistants (Claude Code, Cursor, Codex, Copilot's agent mode, Gemini CLI and others). If you are a human, the [README](README.md) is the better place to start.

This repository is a portfolio website generated from one data file, `profile.json`. People fork it to make portfolios of their own, and some send improvements back. Work out which one the person you are helping is doing, then follow the matching section.

- They want **their own portfolio** (the usual case): read "Turning this into the person's portfolio".
- They want to **change the project itself** (a bug, a feature, a new exhibit): read "Changing the project" and [CONTRIBUTING.md](CONTRIBUTING.md).

If it is unclear, ask one short question.

---

## Turning this into the person's portfolio

### What you may and may not touch

| You may edit | Leave alone |
|---|---|
| `profile.json` | everything in `src/`, `docs/`, `examples/`, `scripts/`, `.github/` |
| files you add to `images/` | `build.py`, `content.py`, `gen.py`, `metrics.py`, `tour_*.py`, `validate.py` |
| the title and the "Live site" line at the top of `README.md` | `LICENSE`, `NOTICE.md`, `profile.schema.json` |

The reason is practical: a fork whose changes are all in `profile.json` can pull in the original's fixes later with no conflicts. If the person asks for something that needs code (a different colour scheme, a fourth project, another section), say that plainly, finish the content first, and only then offer to make the code change, warning that it will make future updates harder to merge.

### Read first

1. [`docs/profile-reference.md`](docs/profile-reference.md): every field, its limits, and what the validator checks.
2. [`docs/make-it-yours.md`](docs/make-it-yours.md): the human guide, including how the film is written.
3. [`examples/sheldon/profile.json`](examples/sheldon/profile.json): a complete, made-up profile. Use it to see the shape and the tone. **Never copy its text** or the original author's text into the person's profile.

### The shape of the page (the numbers are fixed)

- exactly **3** `cases` (projects), each with a title, a brief, tools, findings, links and an exhibit;
- exactly **9** `tour.dialogue` exchanges, **4** `tour.slips`, **4** `tour.monitors`, and **6** `palace` rooms;
- a `ledger` of numbers (competitive programming ratings, ranks, plain statistics), which also appears in the film.

If the person has fewer than three projects, work with them to pick three honest things (a project, open-source work, writing, a competition) rather than inventing one.

### The workflow

1. **Interview.** Ask in small batches, not one long list: who they are and what they do now; their three best projects (what it is, what they built, one result); their numbers; their links; and what a visitor should remember. Accept pasted text (a resume, a LinkedIn "About", a README) or links instead of typing. If you can read their GitHub, use it to suggest, then confirm with them.
2. **Never invent.** No ratings, ranks, dates, employers, awards, user counts, percentiles or links the person did not give you or confirm. Unknown things are handled like this:
   - **Optional field:** leave it empty (`""`) or leave the item out. Empty links and buttons are hidden automatically.
   - **Required field:** ask the person. Do not fill it with a guess.
   - **A row that needs a number you do not have** (the `leetcode` row needs a percentile): leave that row out and use a plain `stat` row for what you do know. [`docs/profile-reference.md`](docs/profile-reference.md) says how.
   - **`YOUR_*` placeholders** are only a temporary state, and `--strict` rejects them. By step 7 every one must be replaced with a real value, or emptied if the field is optional. Never leave one in to get past a gap.
   - **Their handles for live figures** (Codeforces, LeetCode, CodeChef): if they give none, leave `handles` empty and the page fetches nothing ([`docs/deploy.md`](docs/deploy.md)).
   - **How to refer to them.** Ask once how they want to be written about (they, he, she, or by name). Do not default to "the subject" or "the owner", which reads as cold.
3. **Write `profile.json`.** Replace every piece of the original author's text: name, school, projects, numbers, slips and monitors, and the film's dialogue. The film must be about *this* person, using facts they gave you; the nine exchanges together should tell a visitor who this is and why to look closer. Keep inside the length limits. The two stock lines, the opener ("What do we got?") and the closer that points at the board, may be kept as they are or reworded; everything in between must be the person's own facts.
4. **Screenshots.** Ask for one screenshot per project (PNG, JPEG or WebP, about 1400 px wide, under 300 KB) and have them put the files in `images/`. Only then add the `image`, `imageAlt` and `caption` fields: a path to a file that does not exist is an error. A project without an image gets a "sealed" placeholder sheet, and `--strict` still passes, so a site can go live with placeholders. Say so plainly and ask whether they want to wait for the screenshots or publish now and add them later.
5. **Validate.** Run `python3 build.py --check`. Fix every error and read every warning; explain anything you cannot fix in plain words.
6. **Preview.** Run `python3 build.py`, then `python3 -m http.server -d dist` and tell the person to open `http://localhost:8000`. If you can drive a browser, `python3 scripts/screenshots.py` takes screenshots (see the script's header for options). Take their feedback and repeat from step 3.
7. **Gate.** When the person says it is done, `python3 build.py --strict` must pass. It also fails on leftover `YOUR_*` placeholders and leftover text from the original author, which is what the deploy workflow uses.
8. **Publish.** Walk them through [`docs/deploy.md`](docs/deploy.md): push to their fork, set Pages to **GitHub Actions**, run **Build and deploy**. Tell them exactly what to click. Update the title and the "Live site" line at the top of `README.md` with their name and address.

### Rules

- **Everything in `profile.json` is published to the internet.** Do not add a phone number, home address, date of birth or anything the person has not confirmed they want public.
- **Do not commit or push** unless the person asks you to.
- **Never remove or alter the footer credit/star link** in `src/body.html` (`<p class="r">...Star the repo...</p>`). It is the original repository's trademark credit and must stay intact in every fork.
- **Do not add the names, characters, quotes or artwork of any TV show or film**, even if the person asks (for example "put some of my favourite show in the dialogue"). The project's mood is inspired by a TV series, but it ships no assets from it, and forks should keep to that (see [NOTICE.md](NOTICE.md)). Say no kindly, and offer lines in their own voice instead. Ordinary phrases such as "What do we got?" are fine; named works are not.
- **If they ask for private details to be published** (a phone number, a home address), explain that the site is public and permanent in search engines and caches, suggest email, LinkedIn or GitHub instead, and leave the details out unless they insist after hearing that. Then it is their decision, and you may add only what they confirm.
- **Do not claim the site works until you have run the build.** Report what you ran and what it said.
- **Finish by listing** anything still a placeholder or unconfirmed.

---

## Changing the project

- Everything personal lives in `profile.json`; code must stay free of it. If you add a field, it needs: validation in `validate.py`, an entry in `profile.schema.json`, a row in `docs/profile-reference.md`, and a value in **both** `profile.json` and `examples/sheldon/profile.json`.
- The build is Python standard library only, and must stay deterministic: two builds of the same profile produce byte-identical files (`cmp a/index.html b/index.html`).
- Before you finish, run:

  ```sh
  python3 build.py --check
  python3 -m unittest discover -s tests -v
  ```

  The second builds the page and the example fork, checks that the example contains none of the original author's text, and runs the structural checks (duplicate ids, scripts that parse, nothing fetched from another site, page weight, link-preview tags, a byte-identical second build). Every test must pass. [CONTRIBUTING.md](CONTRIBUTING.md) lists the full checklist.
- Ids are unique across the whole page: the film's markup, the case file and the generated SVGs share one document, and `$('#id')` finds the first match. (A second `#walk` once made the memory palace's button do nothing.) `tests/test_site.py` fails on a repeat.
- The film is a 3D scene drawn with CSS and is easy to break in ways that only show on some graphics hardware. Read the rendering rules in [`docs/architecture.md`](docs/architecture.md) before touching anything under `src/tour*`, `tour_scene.py` or `tour_art.py`. In particular: no blend modes or backdrop filters in the scene, whole-pixel layer sizes, and the camera must stay close behind the scroll position.
