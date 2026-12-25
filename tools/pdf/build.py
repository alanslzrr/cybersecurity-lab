"""Build one PDF for each section from the same Markdown files that GitHub shows.

usage: build.py [section number ...]

Requires pandoc, latexmk with pdflatex, and rsvg-convert.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from table_widths import rewrite

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
URL = "https://github.com/alanslzrr/cybersecurity-lab/blob/main/"
SECTIONS = {
    "1-security-audit": ("Security audit", "Scope, controls and priorities of an online shop"),
    "2-network-security": ("Network security", "Incidents, hardening and network design"),
    "3-linux-and-sql": ("Linux and SQL", "Permissions, accounts, logs and data queries"),
    "4-assets-threats-vulnerabilities": ("Assets, threats and vulnerabilities", "Inventory, risks, cryptography and threat modelling"),
    "5-incident-response": ("Incident response", "Final report and incident journals"),
    "6-traffic-analysis": ("Traffic analysis", "tcpdump and Wireshark"),
    "7-security-monitoring": ("Security monitoring", "Suricata, Splunk and Elastic"),
    "8-python-automation": ("Automation with Python", "Safe update of an allow list"),
    "9-threat-analysis-and-risk": ("Threat analysis and risk assessment", "Research on APT34 and risk register"),
}


def shrink_wide_tables(match: re.Match[str]) -> str:
    block = match.group(0)
    if block.split(r"\toprule", 1)[0].count("p{(") >= 6:
        return "{\\renewcommand{\\tablefont}{\\footnotesize}\n" + block + "\n}"
    return block


def finish(tex: str) -> str:
    tex = re.sub(r"\\includesvg(?:\[[^\]]*\])?\{([^}]+?)\.svg\}", r"\\includegraphics[width=\\linewidth]{\1.pdf}", tex)
    tex = re.sub(r"\\pandocbounded\{((?:[^{}]|\{[^{}]*\})*)\}", r"\1", tex)
    tex = re.sub(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}",
                 r"\\includegraphics[width=\\linewidth,height=0.62\\textheight,keepaspectratio]{\1}", tex)
    tex = tex.replace(r"\arraybackslash}p{", r"\arraybackslash\hspace{0pt}}p{")
    tex = tex.replace(r"\begin{minipage}[b]{\linewidth}\raggedright", r"\begin{minipage}[b]{\linewidth}\raggedright\hspace{0pt}\ignorespaces")
    return re.sub(r"\\begin\{longtable\}.*?\\end\{longtable\}", shrink_wide_tables, tex, flags=re.S)


def build(section: str) -> str:
    title, subtitle = SECTIONS[section]
    work = ROOT / "build" / "pdf" / section
    work.mkdir(parents=True, exist_ok=True)
    documents = sorted((ROOT / section).glob("[0-9]*.md")) or [ROOT / section / "README.md"]
    text = "\n\n".join(d.read_text() for d in documents)
    for name in set(re.findall(r"\]\(\.\./assets/([^)]+)\)", text)):
        target = work / name
        if name.endswith(".svg"):
            subprocess.run(["rsvg-convert", "-f", "pdf", ROOT / "assets" / name, "-o", target.with_suffix(".pdf")], check=True)
        else:
            target.write_bytes((ROOT / "assets" / name).read_bytes())
    (work / "document.md").write_text(rewrite(text.replace("](../assets/", "](")))
    names = work / "names.tex"
    names.write_text(f"\\newcommand{{\\DocumentTitle}}{{{title}}}\n\\newcommand{{\\DocumentSubtitle}}{{{subtitle}}}\n")
    subprocess.run(
        ["pandoc", "document.md", "--from=markdown-yaml_metadata_block",
         "--to=latex", "--standalone", "--toc", f"--toc-depth={1 if len(documents) > 5 else 2}", f"--lua-filter={HERE / 'typography.lua'}",
         f"--include-in-header={names}", f"--include-in-header={HERE / 'preamble.tex'}",
         "-V", "documentclass=article", "-V", "classoption=11pt,a4paper", "-V", "colorlinks=true",
         "-V", "linkcolor=accent", "-V", "urlcolor=accent", "-V", f"title-meta={title}", "-V", "author-meta=Alan Salazar",
         "-V", "lang=en-GB", "-o", "document.tex"],
        cwd=work, check=True, env={**os.environ, "SECTION_DIR": section, "REPOSITORY_URL": URL})
    tex = work / "document.tex"
    tex.write_text(finish(tex.read_text()))
    run = subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "-quiet", "document.tex"],
                         cwd=work, capture_output=True, text=True, env={**os.environ, "SOURCE_DATE_EPOCH": "1798156800"})
    if run.returncode:
        raise SystemExit(f"{section}:\n" + (work / "document.log").read_text(errors="replace")[-2500:])
    log = (work / "document.log").read_text(errors="replace")
    wide = [float(w) for w in re.findall(r"Overfull \\hbox \(([\d.]+)pt", log)]
    output = ROOT / "pdf" / f"{section}.pdf"
    output.write_bytes((work / "document.pdf").read_bytes())
    pages = re.search(r"Output written on .*?\((\d+) pages?", log, re.S).group(1)
    return f"{output.relative_to(ROOT)}: {pages} pages, widest overflow {max(wide, default=0):.0f}pt"


if __name__ == "__main__":
    chosen = [s for s in SECTIONS if not sys.argv[1:] or s[0] in sys.argv[1:]]
    with ThreadPoolExecutor(5) as pool:
        for line in pool.map(build, chosen):
            print(line)
