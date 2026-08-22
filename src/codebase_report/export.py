"""Write report content as Markdown or PDF."""

from __future__ import annotations

import re
from io import BytesIO
from pathlib import Path

import markdown
from xhtml2pdf import pisa


_OUTER_FENCE = re.compile(
    r"^\s*```(?:markdown|md)?\s*\n(.*)\n```\s*$",
    re.DOTALL | re.IGNORECASE,
)

# xhtml2pdf's built-in Helvetica/Courier fonts lack box-drawing glyphs,
# which show up as black rectangles in PDF trees.
_TREE_SEQUENCES = (
    ("├──", "|--"),
    ("└──", "`--"),
    ("│   ", "|   "),
    ("│\t", "|\t"),
    ("…", "..."),
    ("≥", ">="),
    ("≤", "<="),
    ("→", "->"),
    ("←", "<-"),
    ("⇒", "=>"),
    ("✓", "[x]"),
    ("✔", "[x]"),
    ("✗", "[ ]"),
    ("✘", "[ ]"),
    ("☐", "[ ]"),
    ("☑", "[x]"),
)

_PDF_SAFE_CHARS = str.maketrans(
    {
        "│": "|",
        "┃": "|",
        "┊": "|",
        "┆": "|",
        "╎": "|",
        "║": "|",
        "─": "-",
        "━": "-",
        "╌": "-",
        "╍": "-",
        "═": "=",
        "├": "|",
        "┤": "|",
        "┬": "+",
        "┴": "+",
        "┼": "+",
        "┏": "+",
        "┓": "+",
        "┗": "+",
        "┛": "+",
        "┣": "|",
        "┫": "|",
        "┳": "+",
        "┻": "+",
        "╋": "+",
        "┌": "+",
        "┐": "+",
        "└": "+",
        "┘": "+",
        "•": "*",
        "·": "*",
        "–": "-",
        "—": "-",
        "‘": "'",
        "’": "'",
        "“": '"',
        "”": '"',
        "\u00a0": " ",
    }
)


def strip_outer_fence(text: str) -> str:
    """Remove a single outer markdown fence if the agent wrapped the whole reply."""
    match = _OUTER_FENCE.match(text.strip())
    if match:
        return match.group(1).strip() + "\n"
    return text if text.endswith("\n") else text + "\n"


def ascii_for_pdf(text: str) -> str:
    """Replace glyphs that Helvetica cannot render with ASCII stand-ins."""
    for src, dst in _TREE_SEQUENCES:
        text = text.replace(src, dst)
    return text.translate(_PDF_SAFE_CHARS)


def write_markdown(text: str, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(strip_outer_fence(text), encoding="utf-8")


def write_pdf(text: str, output_path: Path) -> None:
    body = ascii_for_pdf(strip_outer_fence(text))
    html_body = markdown.markdown(
        body,
        extensions=["extra", "sane_lists", "tables"],
    )
    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<style>
body {{ font-family: Helvetica, Arial, sans-serif; font-size: 11pt; line-height: 1.4; }}
h1 {{ font-size: 18pt; }}
h2 {{ font-size: 14pt; }}
h3 {{ font-size: 12pt; }}
code, pre {{ font-family: Courier, monospace; font-size: 9pt; }}
pre {{ background: #f5f5f5; padding: 8px; }}
</style>
</head>
<body>
{html_body}
</body>
</html>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    buffer = BytesIO()
    status = pisa.CreatePDF(html, dest=buffer, encoding="utf-8")
    if status.err:
        raise RuntimeError("Failed to convert Markdown report to PDF")
    output_path.write_bytes(buffer.getvalue())
