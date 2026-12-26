"""PLT-626 — red TEXT must be readable: the --pds-danger-ink token.

--pds-danger (#FB275D) stays for borders, outlines and marks; it is only
3.2-3.8:1 on the DS surfaces, under the WCAG AA 4.5:1 bar for text. Text uses
--pds-danger-ink instead. Like the other source-level tests here (no browser in
CI), this reads tokens.css, resolves the hex values and computes the WCAG 2.x
contrast in plain Python — no new dependency.
"""

import os
import re

import pytest

import pealton_design_system as pds

STATIC_DIR = pds.static_dir()
TEMPLATES_DIR = pds.templates_dir()
TOKENS_PATH = os.path.join(STATIC_DIR, "tokens.css")

AA_TEXT = 4.5   # WCAG 2.x AA, normal-size text
TEXT_BACKGROUNDS = ["--pds-panel", "--pds-bg", "--pds-panel-2", "--pds-danger-wash"]


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _tokens():
    """Every `--name: #hex;` custom property in tokens.css (hex values only)."""
    css = re.sub(r"/\*.*?\*/", "", _read(TOKENS_PATH), flags=re.S)
    pairs = re.findall(r"(--[\w-]+)\s*:\s*(#[0-9A-Fa-f]{3}(?:[0-9A-Fa-f]{3})?)\s*;", css)
    return dict(pairs)


def _rgb(hex_colour):
    h = hex_colour.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _luminance(hex_colour):
    """WCAG 2.x relative luminance."""
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in _rgb(hex_colour))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(a, b):
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _package_sources():
    """Every CSS / JS / HTML file the package ships."""
    for root in (STATIC_DIR, TEMPLATES_DIR):
        for dirpath, _dirs, files in os.walk(root):
            for name in files:
                if name.endswith((".css", ".js", ".html")):
                    yield os.path.join(dirpath, name)


# --- the maths itself (guards the checker, not the tokens) -------------------

def test_contrast_maths_matches_known_values():
    assert _contrast("#000000", "#FFFFFF") == pytest.approx(21.0)
    assert _contrast("#FFF", "#FFFFFF") == pytest.approx(1.0)
    assert _contrast("#777777", "#FFFFFF") == pytest.approx(4.48, abs=0.01)


# --- the token -------------------------------------------------------------

def test_danger_ink_token_exists():
    assert "--pds-danger-ink" in _tokens(), "tokens.css must define --pds-danger-ink as a hex colour"


@pytest.mark.parametrize("background", TEXT_BACKGROUNDS)
def test_danger_ink_is_readable_on(background):
    tokens = _tokens()
    ink = tokens.get("--pds-danger-ink")
    assert ink, "--pds-danger-ink missing from tokens.css"
    ratio = _contrast(ink, tokens[background])
    assert ratio >= AA_TEXT, (
        f"--pds-danger-ink {ink} on {background} {tokens[background]} is {ratio:.2f}:1, "
        f"needs >= {AA_TEXT}:1"
    )


def test_white_text_on_danger_ink_fill_is_readable():
    """The danger button's hover fill is --pds-danger-ink with white text."""
    ink = _tokens().get("--pds-danger-ink")
    assert ink, "--pds-danger-ink missing from tokens.css"
    ratio = _contrast("#FFFFFF", ink)
    assert ratio >= AA_TEXT, f"white on {ink} is {ratio:.2f}:1, needs >= {AA_TEXT}:1"


# --- usage in the package ----------------------------------------------------

# `color:` as its own property — the lookbehind skips border-color, outline-color,
# background-color, accent-color etc. Matches `var(--pds-danger)` and
# `var(--pds-danger, …)`, never `--pds-danger-ink` / `--pds-danger-wash`.
DANGER_AS_TEXT = re.compile(r"(?<![\w-])color\s*:\s*var\(\s*--pds-danger\s*[,)]")


def test_no_rule_sets_danger_as_text_colour():
    offenders = []
    for path in _package_sources():
        for lineno, line in enumerate(_read(path).splitlines(), 1):
            if DANGER_AS_TEXT.search(line):
                rel = os.path.relpath(path, os.path.dirname(STATIC_DIR))
                offenders.append(f"{rel}:{lineno}: {line.strip()}")
    assert not offenders, (
        "--pds-danger is for borders/outlines/marks; text must use --pds-danger-ink:\n"
        + "\n".join(offenders)
    )


def test_danger_button_hover_fill_uses_ink():
    css = _read(os.path.join(STATIC_DIR, "components.css"))
    block = re.search(r"\.pds-btn--danger:hover[^{]*\{([^}]*)\}", css)
    assert block, "danger button hover rule not found"
    assert re.search(r"background\s*:\s*var\(\s*--pds-danger-ink\s*\)", block.group(1)), (
        "the danger button's hover fill must be --pds-danger-ink so its white text is readable"
    )
