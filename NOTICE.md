# Notice

What the [MIT licence](LICENSE) covers, and what it does not.

## Covered by the MIT licence

The code (`build.py`, `content.py`, `gen.py`, `metrics.py`, `tour_art.py`, `tour_scene.py`, `validate.py`, `scripts/`, everything in `src/` except the fonts), the documentation in `docs/`, the workflows, and the made-up example in `examples/sheldon/`. Use it, change it, publish it, including commercially.

## Not covered: the author's own content

`profile.json` and everything in `images/` are Pranshu Pujara's own words, name, details and pictures, published to be read on his portfolio, not to be reused. Do not copy them into your own site or present them as yours. Forking this project means replacing them; the deploy workflow will not publish while text from the original remains.

## Fonts

Three typefaces are embedded in the page as web-format (WOFF2) copies, each under its own licence, which is not the MIT licence:

| Typeface | Used for | Author | Licence |
|---|---|---|---|
| IM Fell English (roman and italic) | headlines and titles | Igino Marini, [iginomarini.com](https://www.iginomarini.com) | SIL Open Font License 1.1 |
| Special Elite | typewriter text and numerals | Brian J. Bonislawsky (Astigmatic) | Apache License 2.0 |
| La Belle Aurore | handwriting | Kimberly Geswein | SIL Open Font License 1.1 |

Full texts: [openfontlicense.org](https://openfontlicense.org) and [apache.org/licenses/LICENSE-2.0](https://www.apache.org/licenses/LICENSE-2.0). The original families are available from [Google Fonts](https://fonts.google.com). If you replace or modify a font, follow its licence; the OFL, for example, reserves the font's name.

## The sound of the tour

`src/rain-thunder.mp3` is the recording that loops under the tour when the visitor turns sound on. It was supplied by the site's author (rain and thunder, raised in level and re-encoded to keep it small). It is not covered by the MIT licence: confirm the licence of the original recording before you publish, check the licence of every recording you use in a fork, and keep the file small (under about 700 KB), since it is downloaded when a visitor turns the sound on.

## *The Mentalist*

The mood of this project is inspired by the television series *The Mentalist*. It is an unofficial fan homage, not affiliated with or endorsed by the show's creators or rights holders. It contains no footage, artwork, quotations, character names or likenesses from the series, and every figure in the film is an original, faceless drawing. Forks should keep to that: please do not add the show's characters, names or imagery.

## Third-party services

The optional live figures read public data from Codeforces (its documented API) and LeetCode (an unofficial web endpoint that its owners may change or restrict without notice). Both are used lightly, a few requests every six hours. If you fork, you are responsible for using them within their terms.

## No warranty

As the MIT licence says: provided as it is, without warranty of any kind.
