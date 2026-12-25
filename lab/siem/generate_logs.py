"""Generate one week of synthetic logs for the SIEM exercises.

The output is deterministic. The incidents that an analyst has to find are
planted here, and `ground_truth.json` records them so that the answers obtained
with Splunk and Elastic can be checked.
"""

from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

SEED = 731
START = datetime(2024, 5, 6, tzinfo=timezone.utc)
DAYS = 7
STAFF = [
    "nvidal", "mleal", "iprado", "trivas", "sotero", "abello", "bcano", "cduarte",
    "degea", "fferro", "ggil", "hharo", "iibarra", "jjurado", "karce", "lbello",
    "mcano", "nduarte", "oegea", "pferro", "rgil", "sharo", "tibarra", "ujurado",
]
BRUTE_FORCE_IP = "203.0.113.45"
SPRAY_IP = "198.51.100.23"
LURE = "signin.brisa-support.example"
LURE_IP = "203.0.113.80"
SIBLING = "billing.brisa-invoices.example"


def stamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def office_time(rng: random.Random, day: int) -> datetime:
    return START + timedelta(days=day, hours=rng.randint(7, 18), seconds=rng.randrange(3600))


def any_time(rng: random.Random) -> datetime:
    return START + timedelta(seconds=rng.randrange(DAYS * 86400))


def workstation(user: str) -> tuple[str, str]:
    n = STAFF.index(user) + 10
    return f"ws-{n:03d}", f"10.20.0.{n}"


def ssh_logs(rng: random.Random, truth: dict) -> list[tuple[datetime, str]]:
    """Authentication log of the mail server."""
    rows: list[tuple[datetime, str]] = []

    def add(when: datetime, text: str) -> None:
        rows.append((when, f"{stamp(when)} mail01 sshd[{rng.randint(2000, 60000)}]: {text}"))

    def failed(when: datetime, user: str, ip: str, known: bool = True) -> None:
        name = user if known else f"invalid user {user}"
        add(when, f"Failed password for {name} from {ip} port {rng.randint(1025, 65000)} ssh2")

    for day in range(DAYS):
        for _ in range(60):
            when, user = office_time(rng, day), rng.choice(STAFF[:6])
            add(when, f"Accepted publickey for {user} from {workstation(user)[1]} port {rng.randint(1025, 65000)} ssh2")
            add(when + timedelta(minutes=rng.randint(1, 50)), f"pam_unix(sshd:session): session closed for user {user}")
    background = 0
    for _ in range(420):
        ip = f"192.0.2.{rng.randint(1, 254)}"
        user = rng.choice(["root", "admin", "test", "oracle", "ubuntu"])
        background += user == "root"
        failed(any_time(rng), user, ip, known=user == "root")
    begin = START + timedelta(days=3, hours=2, minutes=4)
    attempts = 412
    for n in range(attempts):
        failed(begin + timedelta(seconds=6 * n + rng.randint(0, 3)), "root", BRUTE_FORCE_IP)
    slow = START + timedelta(days=1, hours=1)
    tries = 37
    for n in range(tries):
        failed(slow + timedelta(minutes=97 * n + rng.randint(0, 20)), "backup", SPRAY_IP)
    entry = slow + timedelta(minutes=97 * tries + 5)
    add(entry, f"Accepted password for backup from {SPRAY_IP} port 40122 ssh2")
    truth["ssh"] = {
        "failed_root": background + attempts,
        "failed_root_brute_force": attempts,
        "brute_force_ip": BRUTE_FORCE_IP,
        "compromised_account": "backup",
        "failures_before_success": tries,
        "success_ip": SPRAY_IP,
        "success_time": stamp(entry),
    }
    return rows


def web_logs(rng: random.Random, truth: dict) -> dict[str, list[tuple[datetime, str]]]:
    """Access logs of both shop servers, including the enumeration of orders."""
    out: dict[str, list[tuple[datetime, str]]] = {"web01": [], "web02": []}
    pages = ["/", "/catalogue", "/catalogue/boots", "/catalogue/ropes", "/cart", "/account", "/static/app.css"]

    def add(host: str, when: datetime, ip: str, path: str, status: int, agent: str = "Mozilla/5.0") -> None:
        line = (f'{ip} - - [{when:%d/%b/%Y:%H:%M:%S +0000}] "GET {path} HTTP/1.1" {status} '
                f'{rng.randint(400, 24000)} "-" "{agent}"')
        out[host].append((when, line))

    for _ in range(12000):
        path = rng.choice(pages)
        if rng.random() < 0.04:
            path = f"/orders/{rng.randint(41000, 48999)}"
        add(rng.choice(list(out)), any_time(rng), f"192.0.2.{rng.randint(1, 254)}", path,
            rng.choices([200, 304, 404, 500], [90, 6, 3.5, 0.5])[0])
    begin = START + timedelta(days=4, hours=22, minutes=11)
    orders = 1800
    for n in range(orders):
        add("web02", begin + timedelta(seconds=n * 2), "203.0.113.177", f"/orders/{43000 + n}", 200, "python-requests/2.31")
    truth["web"] = {"enumerated_orders": orders, "enumeration_ip": "203.0.113.177", "host": "web02"}
    return out


def phishing_logs(rng: random.Random, truth: dict) -> list[dict]:
    """Mail, DNS and proxy events in JSON for the phishing investigation."""
    events: list[dict] = []

    def add(when: datetime, dataset: str, **fields: object) -> None:
        events.append({"@timestamp": stamp(when), "event.dataset": dataset, **fields})

    def visit(when: datetime, user: str, domain: str, ip: str, method: str, path: str, size: int) -> None:
        host, source = workstation(user)
        add(when, "dns", **{"host.name": host, "source.ip": source, "user.name": user,
                            "dns.question.name": domain, "dns.resolved_ip": ip})
        add(when + timedelta(seconds=1), "proxy", **{
            "host.name": host, "source.ip": source, "user.name": user, "url.domain": domain,
            "url.path": path, "http.request.method": method, "http.response.status_code": 200,
            "http.request.body.bytes": size, "destination.ip": ip})

    normal = [("intranet.brisa.example", "10.20.0.80"), ("shop.brisa.example", "10.20.0.80"),
              ("weather.example", "192.0.2.10"), ("news.example", "192.0.2.20"), ("maps.example", "192.0.2.30")]
    for day in range(DAYS):
        for _ in range(500):
            domain, ip = rng.choice(normal)
            visit(office_time(rng, day), rng.choice(STAFF), domain, ip, rng.choices(["GET", "POST"], [9, 1])[0], "/", rng.randint(0, 900))
        for _ in range(90):
            user = rng.choice(STAFF)
            add(office_time(rng, day), "mail", **{
                "email.from.address": f"{rng.choice(STAFF)}@brisa.example", "email.to.address": f"{user}@brisa.example",
                "user.name": user, "email.subject": rng.choice(["Stock report", "Meeting notes", "Supplier order"])})
    sent = START + timedelta(days=2, hours=9, minutes=12)
    recipients = rng.sample(STAFF, 9)
    visitors, submitted = recipients[:5], recipients[:2]
    for n, user in enumerate(recipients):
        add(sent + timedelta(seconds=3 * n), "mail", **{
            "email.from.address": f"it-support@{LURE.split('.', 1)[1]}", "email.to.address": f"{user}@brisa.example",
            "user.name": user, "email.subject": "Your mailbox will be closed today", "url.domain": LURE})
    for n, user in enumerate(visitors):
        when = sent + timedelta(minutes=4 + 7 * n)
        visit(when, user, LURE, LURE_IP, "GET", "/login", 0)
        if user in submitted:
            visit(when + timedelta(seconds=48), user, LURE, LURE_IP, "POST", "/login", 61 + n)
    late = recipients[7]
    visit(sent + timedelta(days=1, hours=3), late, SIBLING, LURE_IP, "GET", "/invoice", 0)
    truth["phishing"] = {
        "domain": LURE, "ip": LURE_IP, "recipients": sorted(recipients), "visitors": sorted(visitors),
        "submitted": sorted(submitted), "sibling_domain": SIBLING, "sibling_visitor": late,
    }
    return sorted(events, key=lambda e: e["@timestamp"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path)
    out: Path = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    rng, truth = random.Random(SEED), {}
    files = {"mail01-auth.log": ssh_logs(rng, truth)}
    files |= {f"{host}-access.log": rows for host, rows in web_logs(rng, truth).items()}
    for name, rows in files.items():
        (out / name).write_text("\n".join(r[1] for r in sorted(rows, key=lambda r: r[0])) + "\n")
    events = phishing_logs(rng, truth)
    (out / "phishing.ndjson").write_text("".join(json.dumps(e) + "\n" for e in events))
    truth["events"] = {name: len(rows) for name, rows in files.items()} | {"phishing.ndjson": len(events)}
    (out / "ground_truth.json").write_text(json.dumps(truth, indent=2) + "\n")
    print(json.dumps(truth["events"]))


if __name__ == "__main__":
    main()
