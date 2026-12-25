from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "8-python-automation"))

import allow_list  # noqa: E402


def test_removes_consecutive_entries():
    # Deleting from a list while looping over it skips the second of two neighbours.
    result = allow_list.revoke(["192.0.2.1", "192.0.2.2", "192.0.2.3"], ["192.0.2.1", "192.0.2.2"])
    assert result.lines == ["192.0.2.3"]


def test_does_not_match_part_of_an_address():
    assert allow_list.revoke(["192.0.2.10"], ["192.0.2.1"]).lines == ["192.0.2.10"]


def test_revoked_network_removes_the_addresses_inside():
    assert allow_list.revoke(["198.51.100.7"], ["198.51.100.0/24"]).removed == ["198.51.100.7/32"]


def test_network_with_a_revoked_address_is_reported():
    result = allow_list.revoke(["10.20.1.0/24"], ["10.20.1.57"])
    assert result.lines == ["10.20.1.0/24"]
    assert result.partial == ["10.20.1.0/24"]


def test_comments_and_ip_versions():
    result = allow_list.revoke(["# office", "", "2001:db8::1", "192.0.2.1"], ["2001:db8::/32"])
    assert result.lines == ["# office", "", "192.0.2.1"]


def test_invalid_entry_changes_nothing(tmp_path, capsys):
    target, revoked = tmp_path / "list.txt", tmp_path / "revoked.txt"
    target.write_text("192.0.2.1\n192.0.2.999\n")
    revoked.write_text("192.0.2.1\n")
    assert allow_list.main([str(target), "--remove", str(revoked)]) == 2
    assert target.read_text() == "192.0.2.1\n192.0.2.999\n"
    assert "line 2" in capsys.readouterr().err


def test_failed_write_changes_nothing(tmp_path, capsys, monkeypatch):
    def full_disk(*_):
        raise OSError("No space left on device")

    target, revoked = tmp_path / "list.txt", tmp_path / "revoked.txt"
    target.write_text("192.0.2.1\n")
    revoked.write_text("192.0.2.1\n")
    monkeypatch.setattr(allow_list.os, "replace", full_disk)
    assert allow_list.main([str(target), "--remove", str(revoked)]) == 2
    output = capsys.readouterr()
    assert output.out == ""
    assert "Nothing was changed" in output.err
    assert target.read_text() == "192.0.2.1\n"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["list.txt", "revoked.txt"]


@pytest.mark.parametrize("dry_run", [True, False])
def test_example_files(tmp_path, dry_run):
    folder = ROOT / "8-python-automation"
    target = tmp_path / "allow_list.txt"
    original = (folder / "allow_list.txt").read_text()
    target.write_text(original)
    target.chmod(0o640)
    arguments = [str(target), "--remove", str(folder / "revoked.txt")] + ["--dry-run"] * dry_run
    assert allow_list.main(arguments) == 1
    assert (target.read_text() == original) is dry_run
    assert target.stat().st_mode & 0o777 == 0o640
    assert [p.name for p in tmp_path.iterdir()] == ["allow_list.txt"]
    if not dry_run:
        assert "192.0.2.77" not in target.read_text()
