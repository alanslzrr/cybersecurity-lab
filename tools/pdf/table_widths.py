"""Give each table column a width that suits its content.

Pandoc sizes the columns of a pipe table by the number of dashes in the separator
line. The documents use equal separators, so this step rewrites them in the build
copy: each column gets at least its longest word, and the rest is shared according
to the average length of the cells.
"""

import re
import sys
from pathlib import Path

TOTAL_DASHES = 120
# Characters of \small that fit in the text width (16.5 cm).
LINE_CHARS = 92
# Wide tables are set in \footnotesize (see build.py).
WIDE_TABLE = 6
LINE_CHARS_FOOTNOTE = 102
SEPARATOR = re.compile(r"^\|(\s*:?-+:?\s*\|)+\s*$")
CODE_BREAKS = re.compile(r"[/._\-:,=]")


def split_row(line: str) -> list[str]:
    cells, current, in_code, prev = [], [], False, ""
    for ch in line.strip().strip("|"):
        if ch == "`":
            in_code = not in_code
        if ch == "|" and not in_code and prev != "\\":
            cells.append("".join(current))
            current = []
        else:
            current.append(ch)
        prev = ch
    cells.append("".join(current))
    return [c.strip() for c in cells]


def visible(cell: str) -> str:
    text = re.sub(r"\$[^$]*\$", "x", cell)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return text.replace("**", "").replace("*", "")


def longest_token(cell: str, hyphenate: bool = False) -> int:
    """Longest word that should not be split.

    Code is only cut at separators, and identifiers of up to 14 characters are
    kept whole. With `hyphenate`, long words of running text count only in part,
    because LaTeX can divide them.
    """
    longest = 0
    for part in re.split(r"(`[^`]*`)", visible(cell)):
        if part.startswith("`"):
            for word in part.strip("`").split():
                if len(word) <= 14:
                    longest = max(longest, len(word))
                else:
                    longest = max([longest] + [len(p) + 1 for p in CODE_BREAKS.split(word)])
        else:
            for word in part.replace("`", "").split():
                size = len(word)
                if hyphenate and size > 9:
                    size = max(9, round(size * 0.6))
                longest = max(longest, size)
    return longest


def widths(header: list[str], rows: list[list[str]]) -> list[float]:
    columns = len(header)
    weights = []
    for i in range(columns):
        cells = [r[i] for r in rows if i < len(r)]
        lengths = [len(visible(c)) for c in cells] or [1]
        mean = sum(lengths) / len(lengths)
        strict = max(longest_token(c) for c in [header[i], *cells])
        # Long words may be divided in columns of running text.
        long_text = mean > 2.5 * strict
        floor = max(longest_token(c, long_text) for c in [header[i], *cells])
        weights.append((mean, max(floor, 4)))
    total_mean = sum(m for m, _ in weights) or 1
    # The longest word comes first, with room for bold and cell margins. The rest
    # is shared according to the average length.
    capacity = LINE_CHARS_FOOTNOTE if columns >= WIDE_TABLE else LINE_CHARS
    floors = [f * 1.12 + 1.5 for _, f in weights]
    spare = max(capacity - sum(floors), 0)
    return [f + spare * m / total_mean for (m, _), f in zip(weights, floors)]


def rewrite(text: str) -> str:
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        if not SEPARATOR.match(line) or idx == 0 or not lines[idx - 1].startswith("|"):
            continue
        header = split_row(lines[idx - 1])
        rows, j = [], idx + 1
        while j < len(lines) and lines[j].startswith("|"):
            rows.append(split_row(lines[j]))
            j += 1
        specs = split_row(line)
        if len(specs) != len(header):
            continue
        # A separator with uneven dashes already sets the widths by hand.
        if len({spec.strip(":").count("-") for spec in specs}) > 1:
            continue
        raw = widths(header, rows)
        scale = TOTAL_DASHES / sum(raw)
        cells = []
        for spec, w in zip(specs, raw):
            dashes = max(3, round(w * scale))
            left, right = spec.startswith(":"), spec.endswith(":")
            cells.append((":" if left else "") + "-" * dashes + (":" if right else ""))
        lines[idx] = "|" + "|".join(cells) + "|"
    return "\n".join(lines)

