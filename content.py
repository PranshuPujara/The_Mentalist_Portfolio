"""Loads profile.json, validates it, and offers the small text helpers every generator shares.

Everything personal about the site lives in one file, profile.json. The generators (build.py, gen.py, tour_art.py,
tour_scene.py) never hard-code a name, a number or a link: they ask this module.

    import content
    content.load("path/to/profile.json")     # optional; the default is ./profile.json
    P = content.get()                        # the parsed profile
"""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PATH = os.path.join(HERE, "profile.json")

_P = None
_PATH = DEFAULT_PATH

PLACEHOLDER = re.compile(r"YOUR_[A-Z0-9_]+")


class ProfileError(Exception):
    """Raised with a message that says which field is wrong and how to fix it."""


def load(path=None):
    global _P, _PATH
    _PATH = os.path.abspath(path or os.environ.get("PJ_PROFILE") or DEFAULT_PATH)
    try:
        with open(_PATH, encoding="utf-8") as f:
            _P = json.load(f)
    except FileNotFoundError:
        raise ProfileError(f"Cannot find {_PATH}. Copy profile.json from the repository root, or pass --profile PATH.") from None
    except json.JSONDecodeError as e:
        raise ProfileError(f"{_PATH} is not valid JSON: {e.msg} at line {e.lineno}, column {e.colno}. "
                           "The usual cause is a missing comma, or a comma after the last item in a list.") from None
    return _P


def get():
    if _P is None:
        load()
    return _P


def path():
    return _PATH


def base_dir():
    """Folder the profile sits in. Relative image paths inside the profile resolve against it."""
    return os.path.dirname(_PATH)


# ------------------------------------------------------------------ text helpers
def esc(s):
    """Escape text for an HTML text node or a double-quoted attribute value. Apostrophes are left alone so the source stays readable."""
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def xesc(s):
    """Escape text for an SVG <text> node."""
    return html.escape(str(s), quote=False)


_COUNT = re.compile(r"\[\[(.+?)\]\]")
_MARK = re.compile(r"==(.+?)==")


def rich(s, counts=False, marks=False):
    """Escape a profile string, then turn the two inline markers into markup.

    [[70+]]   a bold number that counts up when it scrolls into view (case findings only)
    ==text==  highlighter-pen emphasis (the words block only)
    """
    out = esc(s)
    if counts:
        def num(m):
            t = m.group(1)
            mm = re.match(r"^(\D*?)(\d[\d,]*)(\D*)$", t)
            if not mm:
                return f"<b>{t}</b>"
            pre, digits, suf = mm.groups()
            attrs = f' data-count="{digits.replace(",", "")}"' + (f' data-prefix="{pre}"' if pre else "") + (f' data-suffix="{suf}"' if suf else "")
            return f"<b{attrs}>{t}</b>"
        out = _COUNT.sub(num, out)
    if marks:
        out = _MARK.sub(r"<mark>\1</mark>", out)
    return out


def js_str(s):
    """A single-quoted JavaScript string literal."""
    return "'" + str(s).replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ") + "'"


def number_parts(value):
    """'950+' -> (950, '', '+'); '#733' -> (733, '#', ''); '2nd' -> None (shown as written, not counted up)."""
    m = re.match(r"^(#?)(\d[\d,]*)(\+?)$", str(value).strip())
    if not m:
        return None
    return int(m.group(2).replace(",", "")), m.group(1), m.group(3)


def placeholders(obj, prefix=""):
    """Every leftover YOUR_* placeholder in the profile, as (json path, text)."""
    found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            found += placeholders(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            found += placeholders(v, f"{prefix}[{i}]")
    elif isinstance(obj, str):
        for m in PLACEHOLDER.finditer(obj):
            found.append((prefix, m.group(0)))
    return found
