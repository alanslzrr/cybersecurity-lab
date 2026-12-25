"""Load mail, DNS and proxy events into Elasticsearch and investigate the phishing campaign."""

from __future__ import annotations

import json
import sys
import urllib.request

from checks import DATA, Report, truth

API, KIBANA = "http://127.0.0.1:19200", "http://127.0.0.1:15601"
INDEX = "lab-events"
KEYWORD = ["event.dataset", "host.name", "user.name", "dns.question.name", "url.domain", "url.path",
           "http.request.method", "email.from.address", "email.to.address", "email.subject"]
DOMAIN = "signin.brisa-support.example"

RECIPIENTS = f'''FROM lab-events
| WHERE event.dataset == "mail" AND url.domain == "{DOMAIN}"
| STATS messages = COUNT(*), recipients = COUNT_DISTINCT(user.name) BY email.from.address, email.subject'''
VISITORS = f'''FROM lab-events
| WHERE event.dataset == "proxy" AND url.domain == "{DOMAIN}"
| STATS visits = COUNT(*), first_seen = MIN(@timestamp) BY user.name, host.name
| SORT first_seen'''
SUBMITTED = f'''FROM lab-events
| WHERE event.dataset == "proxy" AND url.domain == "{DOMAIN}" AND http.request.method == "POST"
| KEEP @timestamp, user.name, host.name, url.path, http.request.body.bytes
| SORT @timestamp'''
ADDRESS = f'''FROM lab-events
| WHERE event.dataset == "dns" AND dns.question.name == "{DOMAIN}"
| STATS queries = COUNT(*) BY dns.resolved_ip'''
PIVOT = '''FROM lab-events
| WHERE event.dataset == "dns" AND dns.resolved_ip == "203.0.113.80"
| STATS queries = COUNT(*), users = COUNT_DISTINCT(user.name) BY dns.question.name
| SORT queries DESC'''
SIBLING = '''FROM lab-events
| WHERE event.dataset == "proxy" AND destination.ip == "203.0.113.80" AND url.domain != "signin.brisa-support.example"
| KEEP @timestamp, user.name, host.name, url.domain, url.path, http.request.method'''


def call(url: str, body: bytes | None = None, method: str | None = None, kind: str = "application/json") -> dict:
    request = urllib.request.Request(url, body, {"Content-Type": kind, "kbn-xsrf": "lab"}, method=method)
    return json.loads(urllib.request.urlopen(request, timeout=60).read() or b"{}")


def load() -> None:
    fields = {name: {"type": "keyword"} for name in KEYWORD}
    fields |= {name: {"type": "ip"} for name in ("source.ip", "destination.ip", "dns.resolved_ip")}
    fields |= {"@timestamp": {"type": "date"}, "http.request.body.bytes": {"type": "long"},
               "http.response.status_code": {"type": "short"}}
    call(f"{API}/{INDEX}", json.dumps({"settings": {"number_of_replicas": 0}, "mappings": {"properties": fields}}).encode(), "PUT")
    lines = (DATA / "phishing.ndjson").read_text().splitlines()
    body = "".join('{"index":{}}\n' + line + "\n" for line in lines).encode()
    if call(f"{API}/{INDEX}/_bulk?refresh=true", body, "POST", "application/x-ndjson")["errors"]:
        raise SystemExit("Elasticsearch rejected some events")
    view = {"data_view": {"id": "lab", "title": INDEX, "name": "lab-events", "timeFieldName": "@timestamp"}, "override": True}
    call(f"{KIBANA}/api/data_views/data_view", json.dumps(view).encode(), "POST")


def query(text: str) -> list[dict]:
    answer = call(f"{API}/_query", json.dumps({"query": text}).encode(), "POST")
    names = [c["name"] for c in answer["columns"]]
    return [dict(zip(names, row)) for row in answer["values"]]


def main() -> None:
    if "--load" in sys.argv:
        load()
    planted, report = truth(), Report("7.3-elastic.txt")
    case = planted["phishing"]
    report.expect("indexed events", call(f"{API}/{INDEX}/_count")["count"], planted["events"]["phishing.ndjson"])
    rows = report.add("Who received the message", RECIPIENTS, query(RECIPIENTS))
    report.expect("recipients", rows[0]["recipients"], len(case["recipients"]))
    rows = report.add("Who opened the site", VISITORS, query(VISITORS))
    report.expect("visitors", sorted(r["user.name"] for r in rows), case["visitors"])
    rows = report.add("Who submitted the form", SUBMITTED, query(SUBMITTED))
    report.expect("submitted", sorted(r["user.name"] for r in rows), case["submitted"])
    rows = report.add("Address of the site", ADDRESS, query(ADDRESS))
    report.expect("address", rows[0]["dns.resolved_ip"], case["ip"])
    rows = report.add("Other domains on the same address", PIVOT, query(PIVOT))
    report.expect("sibling domain", rows[-1]["dns.question.name"], case["sibling_domain"])
    rows = report.add("Traffic to the second domain", SIBLING, query(SIBLING))
    report.expect("sibling visitor", [r["user.name"] for r in rows], [case["sibling_visitor"]])
    report.save()


if __name__ == "__main__":
    main()
