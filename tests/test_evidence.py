"""The figures quoted in the documents must exist in the recorded evidence."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = [p for p in ROOT.rglob("*.md") if "build" not in p.parts and ".venv" not in p.parts]


def test_relative_links_exist():
    broken = []
    for document in DOCUMENTS:
        for target in re.findall(r"\]\((?!https?:|#|mailto:)([^)#]+)", document.read_text()):
            if not (document.parent / target).exists():
                broken.append(f"{document.relative_to(ROOT)}: {target}")
    assert not broken


def test_siem_data_is_deterministic_and_matches_the_evidence(tmp_path):
    for name in ("a", "b"):
        subprocess.run([sys.executable, ROOT / "lab/siem/generate_logs.py", tmp_path / name], check=True, capture_output=True)
    for file in (tmp_path / "a").iterdir():
        assert file.read_bytes() == (tmp_path / "b" / file.name).read_bytes()
    truth = json.loads((tmp_path / "a" / "ground_truth.json").read_text())
    splunk = (ROOT / "evidence/7.2-splunk.txt").read_text()
    assert re.search(rf"count\n-+\n{truth['ssh']['failed_root']}\n", splunk)
    assert truth["ssh"]["success_time"].replace("T", " ").rstrip("Z") in splunk
    elastic = (ROOT / "evidence/7.3-elastic.txt").read_text()
    assert all(user in elastic for user in truth["phishing"]["visitors"])


def test_sql_data_is_up_to_date():
    sys.path.insert(0, str(ROOT / "lab/sql"))
    import generate

    assert (ROOT / "lab/sql/init/02-data.sql").read_text() == generate.build()
