"""Shared helpers: run a query, print the answer and compare it with the planted incident."""

from __future__ import annotations

import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "build" / "siem"
EVIDENCE = Path(__file__).resolve().parents[2] / "evidence"


def truth() -> dict:
    return json.loads((DATA / "ground_truth.json").read_text())


def table(rows: list[dict]) -> str:
    if not rows:
        return "(no results)"
    names = list(rows[0])
    cells = [[str(r.get(n, "")) for n in names] for r in rows]
    width = [max(len(n), *(len(c[i]) for c in cells)) for i, n in enumerate(names)]
    lines = ["  ".join(v.ljust(w) for v, w in zip(row, width)).rstrip() for row in [names, *cells]]
    return "\n".join([lines[0], "  ".join("-" * w for w in width), *lines[1:]])


class Report:
    """Collects the transcript and fails when an answer differs from the truth."""

    def __init__(self, name: str) -> None:
        self.path, self.parts = EVIDENCE / name, []

    def add(self, title: str, query: str, rows: list[dict]) -> list[dict]:
        self.parts.append(f"# {title}\n{query}\n\n{table(rows)}\n")
        return rows

    @staticmethod
    def expect(label: str, found: object, planted: object) -> None:
        if found != planted:
            raise SystemExit(f"{label}: found {found!r}, planted {planted!r}")
        print(f"ok  {label}: {found}")

    def save(self) -> None:
        self.path.write_text("\n".join(self.parts))
