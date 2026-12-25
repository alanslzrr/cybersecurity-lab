"""Remove addresses from an allow list, safely and with a record of what changed.

usage: allow_list.py LIST --remove REVOKED [--dry-run]

Both files contain one IPv4 or IPv6 address or network per line. Empty lines
and comments that start with "#" are kept in LIST and ignored in REVOKED.
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
from dataclasses import dataclass, field
from ipaddress import IPv4Network, IPv6Network, ip_network
from pathlib import Path

Network = IPv4Network | IPv6Network


class InvalidEntry(ValueError):
    """A line that is not an address or a network."""


@dataclass
class Result:
    lines: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    partial: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)


def parse(line: str, number: int) -> Network | None:
    """Return the network of a line, or None for comments and empty lines."""
    text = line.split("#", 1)[0].strip()
    if not text:
        return None
    try:
        return ip_network(text)
    except ValueError as error:
        raise InvalidEntry(f"line {number}: {error}") from error


def networks(lines: list[str]) -> list[Network]:
    return [n for i, line in enumerate(lines, 1) if (n := parse(line, i)) is not None]


def revoke(allowed: list[str], revoked: list[str]) -> Result:
    """Remove every allowed entry covered by a revoked one.

    An allowed network that only contains a revoked address is not split. It is
    reported in `partial`, because someone has to decide what to do with it.
    """
    result, targets = Result(), networks(revoked)
    used: set[Network] = set()
    for number, line in enumerate(allowed, 1):
        entry = parse(line, number)
        if entry is None:
            result.lines.append(line)
            continue
        same = [t for t in targets if t.version == entry.version]
        covering = [t for t in same if entry.subnet_of(t)]
        if covering:
            used.update(covering)
            result.removed.append(str(entry))
            continue
        inside = [t for t in same if t.subnet_of(entry)]
        if inside:
            used.update(inside)
            result.partial.append(str(entry))
        result.lines.append(line)
    result.missing = [str(t) for t in targets if t not in used]
    return result


def write_atomically(path: Path, lines: list[str]) -> None:
    """Replace the file in one step, so that a reader never sees half a list."""
    handle, name = tempfile.mkstemp(dir=path.parent, prefix=path.name)
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            file.write("\n".join(lines) + "\n")
        os.chmod(name, path.stat().st_mode & 0o777)
        os.replace(name, path)
    except BaseException:
        Path(name).unlink(missing_ok=True)
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("list", type=Path)
    parser.add_argument("--remove", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        allowed = args.list.read_text(encoding="utf-8").splitlines()
        result = revoke(allowed, args.remove.read_text(encoding="utf-8").splitlines())
        if result.removed and not args.dry_run:
            write_atomically(args.list, result.lines)
    except (InvalidEntry, OSError) as error:
        print(f"error: {error}. Nothing was changed.", file=sys.stderr)
        return 2
    for label, entries in (("removed", result.removed), ("needs a decision", result.partial),
                           ("not in the list", result.missing)):
        for entry in entries:
            print(f"{label}: {entry}")
    before, after = len(networks(allowed)), len(networks(result.lines))
    print(f"entries: {before} -> {after}" + (" (dry run)" if args.dry_run else ""))
    return 1 if result.partial else 0


if __name__ == "__main__":
    sys.exit(main())
