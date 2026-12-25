"""Load the synthetic logs into Splunk, run the investigation and check the answers."""

from __future__ import annotations

import base64
import json
import ssl
import subprocess
import sys
import time
import urllib.parse
import urllib.request

from checks import Report, truth

API = "https://127.0.0.1:18089"
LOGIN = "admin:lab-Admin-2024"
SOURCES = {"mail01": ("mail01-auth.log", "linux_secure"),
           "web01": ("web01-access.log", "access_combined"),
           "web02": ("web02-access.log", "access_combined")}

VOLUME = "index=lab | stats count BY host, sourcetype"
FAILED_ROOT = 'index=lab host=mail01 "Failed password for root" | stats count'
BY_SOURCE = (r'index=lab host=mail01 "Failed password for root" | rex "from (?<src>\S+) port" '
             "| stats count, min(_time) AS first, max(_time) AS last BY src "
             '| where count > 20 | eval first=strftime(first, "%F %T"), last=strftime(last, "%F %T")')
SUCCESS_AFTER_FAILURES = (
    r'index=lab host=mail01 ("Failed password" OR "Accepted") '
    r'| rex "(?<result>Failed|Accepted) \w+ for (invalid user )?(?<user>\S+) from (?<src>\S+)" '
    '| stats count(eval(result="Failed")) AS failures, count(eval(result="Accepted")) AS accepted, '
    'max(eval(if(result="Accepted", _time, null()))) AS success BY user, src '
    '| where failures > 5 AND accepted > 0 | eval success=strftime(success, "%F %T")')
ENUMERATION = ('index=lab sourcetype=access_combined uri_path="/orders/*" status=200 '
               "| stats count, dc(uri_path) AS distinct_orders, values(host) AS server, values(useragent) AS agent BY clientip "
               "| where distinct_orders > 50")


def call(path: str, **data: str) -> bytes:
    context = ssl._create_unverified_context()  # self-signed certificate on localhost
    request = urllib.request.Request(API + path, urllib.parse.urlencode(data).encode() if data else None)
    request.add_header("Authorization", "Basic " + base64.b64encode(LOGIN.encode()).decode())
    return urllib.request.urlopen(request, context=context, timeout=60).read()


def search(query: str) -> list[dict]:
    raw = call("/services/search/jobs/export", search="search " + query, output_mode="json",
               earliest_time="0", latest_time="now", preview="false")
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    return [r["result"] for r in rows if "result" in r]


def load(total: int) -> None:
    def cli(*args: str) -> None:
        subprocess.run(["docker", "compose", "exec", "-T", "-u", "splunk", "splunk", "/opt/splunk/bin/splunk",
                        *args, "-auth", LOGIN], check=True, capture_output=True)
    # No usage data leaves the laboratory, and the notice about it does not cover the screenshots.
    call("/servicesNS/nobody/splunk_instrumentation/admin/telemetry/general", showOptInModal="0",
         optInVersionAcknowledged="4", sendAnonymizedUsage="false", sendAnonymizedWebAnalytics="false",
         sendSupportUsage="false", sendLicenseUsage="false")
    cli("add", "index", "lab")
    for host, (name, kind) in SOURCES.items():
        cli("add", "oneshot", f"/data/{name}", "-index", "lab", "-host", host, "-sourcetype", kind)
    for _ in range(60):
        rows = search("index=lab | stats count")
        if rows and int(rows[0]["count"]) == total:
            return
        time.sleep(1)
    raise SystemExit("Splunk did not index every event")


def main() -> None:
    planted, report = truth(), Report("7.2-splunk.txt")
    total = sum(planted["events"][name] for name, _ in SOURCES.values())
    if "--load" in sys.argv and not search("index=lab | head 1"):
        load(total)
    rows = report.add("Volume by host", VOLUME, search(VOLUME))
    report.expect("indexed events", sum(int(r["count"]) for r in rows), total)
    ssh, web = planted["ssh"], planted["web"]
    rows = report.add("Failed root logins on the mail server", FAILED_ROOT, search(FAILED_ROOT))
    report.expect("failed root logins", int(rows[0]["count"]), ssh["failed_root"])
    rows = report.add("Sources with more than 20 failures", BY_SOURCE, search(BY_SOURCE))
    report.expect("brute force", [(r["src"], int(r["count"])) for r in rows],
                  [(ssh["brute_force_ip"], ssh["failed_root_brute_force"])])
    rows = report.add("Accounts opened after repeated failures", SUCCESS_AFTER_FAILURES, search(SUCCESS_AFTER_FAILURES))
    report.expect("compromised account", [(r["user"], r["src"], int(r["failures"])) for r in rows],
                  [(ssh["compromised_account"], ssh["success_ip"], ssh["failures_before_success"])])
    rows = report.add("Clients that read many different orders", ENUMERATION, search(ENUMERATION))
    report.expect("order enumeration", [(r["clientip"], int(r["distinct_orders"]), r["server"]) for r in rows],
                  [(web["enumeration_ip"], web["enumerated_orders"], web["host"])])
    report.save()


if __name__ == "__main__":
    main()
