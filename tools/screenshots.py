"""Take the screenshots of Splunk, Kibana and the terminal transcripts.

usage: screenshots.py splunk|kibana|terminal
"""

from __future__ import annotations

import html
import re
import sys
import urllib.parse
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
sys.path.insert(0, str(ROOT / "lab" / "siem"))
import elastic  # noqa: E402
import splunk  # noqa: E402

START, END = 1714953600, 1715558400  # 6 to 13 May 2024, UTC
TERMINAL = {
    "terminal-tcpdump": ("6.1-browse.txt", "# Contents of the capture", "# Headers"),
    "terminal-syn-flood": ("2.2-syn-flood.txt", "# During the flood", "# Captured traffic"),
    "terminal-permissions": ("3-permissions.txt", "# State before", "# Check with"),
    "terminal-suricata": ("7.1-suricata.txt", "# Alerts", "# One alert"),
}
STYLE = """body{margin:0;background:#fff}pre{margin:0;padding:22px 26px;background:#10151c;color:#d7dee8;
font:14px/1.5 Menlo,monospace;white-space:pre-wrap;word-break:break-all;width:1180px;box-sizing:border-box}
b{color:#7fd1b9;font-weight:600}i{color:#8a97a8;font-style:normal}"""


def splunk_shots(page: Page) -> None:
    page.goto("http://127.0.0.1:18000/en-US/account/login")
    page.fill("input[name=username]", "admin")
    page.fill("input[name=password]", "lab-Admin-2024")
    page.keyboard.press("Enter")
    page.wait_for_url("**/app/**", timeout=60000)
    timeline = 'index=lab host=mail01 "Failed password for root"'
    for name, query, tab in [("splunk-failed-root", timeline, "events"),
                             ("splunk-brute-force", splunk.BY_SOURCE, "statistics"),
                             ("splunk-compromised-account", splunk.SUCCESS_AFTER_FAILURES, "statistics"),
                             ("splunk-order-enumeration", splunk.ENUMERATION, "statistics")]:
        q = urllib.parse.urlencode({"q": "search " + query, "earliest": START, "latest": END,
                                    "display.page.search.tab": tab, "display.page.search.mode": "verbose"})
        page.goto(f"http://127.0.0.1:18000/en-US/app/search/search?{q}")
        page.wait_for_function("/[1-9][0-9,]* events? \\(/.test(document.body.innerText)", timeout=25000)
        for _ in range(3):  # tours offered by a new installation
            page.wait_for_timeout(2000)
            skip = page.locator("button:visible, a:visible").filter(has_text=re.compile(r"^\s*Skip( tour)?\s*$"))
            if not skip.count():
                break
            skip.last.evaluate("element => element.click()")
        height = 440 if tab == "statistics" else 860
        page.screenshot(path=ASSETS / f"{name}.png", clip={"x": 0, "y": 0, "width": 1500, "height": height})


def kibana_shots(page: Page) -> None:
    window = "(time:(from:'2024-05-06T00:00:00Z',to:'2024-05-13T00:00:00Z'))"
    views = {
        "kibana-domain": ("url.domain : signin.brisa-support.example or dns.question.name : signin.brisa-support.example",
                          "event.dataset,user.name,host.name,http.request.method,url.path"),
        "kibana-submissions": ("url.domain : signin.brisa-support.example and http.request.method : POST",
                               "user.name,host.name,http.request.method,url.path,http.request.body.bytes"),
        "kibana-pivot": ("destination.ip : 203.0.113.80 and not url.domain : signin.brisa-support.example",
                         "user.name,host.name,url.domain,url.path"),
    }
    for name, (query, columns) in views.items():
        state = f"(columns:!({columns}),dataSource:(dataViewId:lab,type:dataView),interval:auto,rowHeight:0,query:(language:kuery,query:'{query}'),sort:!(!('@timestamp',asc)))"
        page.goto(f"http://127.0.0.1:15601/app/discover#/?_g={urllib.parse.quote(window)}&_a={urllib.parse.quote(state)}")
        page.reload()
        page.wait_for_selector("[data-test-subj=discoverDocTable], [data-test-subj=euiDataGridBody]", timeout=60000)
        page.wait_for_timeout(3500)
        for close in page.locator("[data-test-subj=toastCloseButton]").all():
            close.click()
        page.evaluate("document.activeElement?.blur()")
        page.mouse.move(700, 850)
        page.wait_for_timeout(500)
        page.screenshot(path=ASSETS / f"{name}.png")


def terminal_shots(page: Page) -> None:
    for name, (source, first, last) in TERMINAL.items():
        text = (ROOT / "evidence" / source).read_text()
        text = text[text.index(first):text.index(last)].strip()
        lines = []
        for line in text.splitlines():
            safe = html.escape(line)
            if line.startswith("# "):
                safe = f"<i>{safe}</i>"
            elif "$ " in line[:12]:
                prompt, command = safe.split("$ ", 1)
                safe = f"{prompt}$ <b>{command}</b>"
            lines.append(safe)
        page.set_content(f"<style>{STYLE}</style><pre>{chr(10).join(lines)}</pre>")
        page.locator("pre").screenshot(path=ASSETS / f"{name}.png")


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    kind = sys.argv[1]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        size = {"width": 1500, "height": 860}
        page = browser.new_page(viewport=size, device_scale_factor=1.5, timezone_id="UTC", locale="en-GB")
        {"splunk": splunk_shots, "kibana": kibana_shots, "terminal": terminal_shots}[kind](page)
        browser.close()


if __name__ == "__main__":
    main()
