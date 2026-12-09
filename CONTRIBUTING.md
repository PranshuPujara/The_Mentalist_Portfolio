# Contributing

Thank you for looking. This repository is two things at once: the author's own portfolio, and a project others can fork. That shapes what is useful to send.

## Welcome

- **Fixes** for bugs in the build, the page or the film, especially rendering faults on a specific browser, device or window size. Include the browser, version, operating system, window size and a screenshot.
- **Clearer guides.** If a step in [Make it yours](docs/make-it-yours.md) confused you, that is a bug in the guide. Say where you got stuck, or fix the wording.
- **Better error messages** in `validate.py`. A message should name the field and say what to do next, in words a person who has never seen the code would understand.
- **Accessibility, performance and browser-support improvements**, with before-and-after evidence.
- **Examples:** another complete profile in `examples/` that exercises something the existing one does not, such as a different mix of ledger rows.

## Please do not send

- **Changes to `profile.json`, `images/` or the author's text anywhere.** That is one person's own content, and it is not open to edit. Fixes to the *structure* of the file are welcome; its words are not.
- **New runtime dependencies.** The build uses only the Python standard library and the page uses no libraries, no framework and no network except the optional live figures. That is the project's main practical advantage: please keep it.
- **Tracking, analytics, cookies or third-party requests** of any kind.
- **Show-specific material.** The page is an atmosphere, not a licensed adaptation: no names, characters, likenesses, footage, artwork or quotations from *The Mentalist* or any other work. Figures in the film are original and faceless.

## Before you open a pull request

Run the checks in [Architecture: Testing a change](docs/architecture.md#testing-a-change). In short:

1. `python3 -m unittest discover -s tests -v` passes. It builds the page and the example fork, checks that the example has none of the original author's text, and runs the structural checks (see [Testing a change](docs/architecture.md#testing-a-change)).
2. You looked at the result: `python3 scripts/screenshots.py`, plus a phone size, plus a fast scroll in and out of the film.
3. If you meant no change to the output (a refactor), the page is byte-identical before and after.

The pull-request checks run the first one for you.

## Conventions

- **Python:** standard library only; readable over clever; a sentence of comment on anything whose reason is not obvious, especially anything that exists because something once broke.
- **JavaScript and CSS:** no build step, no libraries. Respect the [rendering rules](docs/architecture.md#rendering-rules); if you must break one, say why in the pull request and show the fast-scroll test.
- **Adding a field to `profile.json`:** it needs a rule in `validate.py`, an entry in `profile.schema.json`, a row in [`docs/profile-reference.md`](docs/profile-reference.md), and a value in both `profile.json` and `examples/sheldon/profile.json`. A field without all five is unfinished.
- **Messages and documentation** are for readers who are not programmers: plain words, sentence case, active voice, no jargon without an explanation, and an action in every error.

## Reporting a problem

Open an issue with the exact error text or a screenshot, what you expected, what you did, and your browser and operating system. The more specific, the sooner it is fixed.

## Conduct

Be kind, assume good faith, and keep criticism about the work rather than the person.
