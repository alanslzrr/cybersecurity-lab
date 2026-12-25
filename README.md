# Cybersecurity Lab

[![Checks](https://github.com/alanslzrr/cybersecurity-lab/actions/workflows/checks.yml/badge.svg)](https://github.com/alanslzrr/cybersecurity-lab/actions/workflows/checks.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Security problems that can be reproduced, corrected and tested again.**

This laboratory comes from the need to check a security measure with evidence instead of only describing it. Its main value is that the results can be checked: anyone can repeat the attack, apply the correction and see that the problem is gone.

The exercises take place in a small company that runs in Docker. Each exercise starts from a problem, reproduces it, corrects it and repeats the test. The commands, the network captures and the results are in the repository.

**Technologies:** Linux · Docker · tcpdump · Wireshark · Suricata · Splunk · Elasticsearch and Kibana · MariaDB · nginx · OpenSSL · Python

![Architecture of the laboratory](assets/diagram-laboratory.svg)

## Results

| Exercise | Finding | After the correction |
|---|---|---|
| [SYN flood](2-network-security/2.2-syn-flood.md) | New customers: 0 of 3 requests answered, while known clients notice nothing | 3 of 3 during the same flood |
| [Administration panel](2-network-security/2.3-administration-panel.md) | Opened with the seventh password of a list | Every attempt from the same origin rejected |
| [Database](4-assets-threats-vulnerabilities/4.7-database-vulnerability-assessment.md) | 60 employee records readable without a password | Access denied, and the shop keeps working |
| [Suricata](7-security-monitoring/7.1-suricata.md) | Six rules detect the attacks in three captures | No alerts in the capture of a normal visit |
| [Splunk](7-security-monitoring/7.2-splunk.md) | A slow attack that succeeded, hidden behind a noisy one that failed | Three alerts proposed |
| [Elastic](7-security-monitoring/7.3-elastic.md) | Nine recipients, two stolen passwords and a second domain | Response in six steps |

## Contents

| Section | Exercises | PDF |
|---|---|---|
| **1. Security audit** | [Audit with NIST CSF 2.0](1-security-audit/1.1-internal-security-audit.md) | [PDF](pdf/1-security-audit.pdf) |
| **2. Network security** | [DNS failure](2-network-security/2.1-dns-failure.md) · [SYN flood](2-network-security/2.2-syn-flood.md) · [Administration panel](2-network-security/2.3-administration-panel.md) · [Risk assessment](2-network-security/2.4-network-risk-assessment.md) · [Incident report](2-network-security/2.5-incident-report-csf.md) | [PDF](pdf/2-network-security.pdf) |
| **3. Linux and SQL** | [Permissions](3-linux-and-sql/3.1-file-permissions.md) · [Files and logs](3-linux-and-sql/3.2-files-and-logs.md) · [Accounts](3-linux-and-sql/3.3-user-accounts.md) · [SQL filters](3-linux-and-sql/3.4-sql-filters.md) · [SQL joins](3-linux-and-sql/3.5-sql-joins.md) | [PDF](pdf/3-linux-and-sql.pdf) |
| **4. Assets, threats and vulnerabilities** | [Inventory](4-assets-threats-vulnerabilities/4.1-asset-inventory.md) · [Risk register](4-assets-threats-vulnerabilities/4.2-risk-register.md) · [Data leak](4-assets-threats-vulnerabilities/4.3-data-leak-analysis.md) · [File integrity](4-assets-threats-vulnerabilities/4.4-file-integrity.md) · [Encryption](4-assets-threats-vulnerabilities/4.5-encryption.md) · [Access control](4-assets-threats-vulnerabilities/4.6-access-control-review.md) · [Database](4-assets-threats-vulnerabilities/4.7-database-vulnerability-assessment.md) · [Removable media](4-assets-threats-vulnerabilities/4.8-removable-media.md) · [Threat model](4-assets-threats-vulnerabilities/4.9-threat-model-pasta.md) | [PDF](pdf/4-assets-threats-vulnerabilities.pdf) |
| **5. Incident response** | [Final report](5-incident-response/5.1-final-report-data-theft.md) · Journals: [ransomware](5-incident-response/5.2-journal-ransomware.md), [data theft](5-incident-response/5.3-journal-data-theft.md), [phishing](5-incident-response/5.4-journal-phishing.md) | [PDF](pdf/5-incident-response.pdf) |
| **6. Traffic analysis** | [tcpdump](6-traffic-analysis/6.1-tcpdump.md) · [Wireshark](6-traffic-analysis/6.2-wireshark.md) | [PDF](pdf/6-traffic-analysis.pdf) |
| **7. Security monitoring** | [Suricata](7-security-monitoring/7.1-suricata.md) · [Splunk](7-security-monitoring/7.2-splunk.md) · [Elastic](7-security-monitoring/7.3-elastic.md) | [PDF](pdf/7-security-monitoring.pdf) |
| **8. Automation with Python** | [Allow list update](8-python-automation/README.md) | [PDF](pdf/8-python-automation.pdf) |
| **9. Threat analysis and risk** | [APT34 and risk register](9-threat-analysis-and-risk/README.md) · [Workbook](9-threat-analysis-and-risk/risk-assessment.xlsx) | [PDF](pdf/9-threat-analysis-and-risk.pdf) |

The PDF files are built from the same documents.

## Reproduce the exercises

Requirements: Docker with Compose, Python 3.12 or later, `make` and `jq`. The tests and the tools need `pip install -r requirements-dev.txt`.

| Command | Result |
|---|---|
| `make network` | Network scenarios of sections 2, 6 and 7, with new captures |
| `make linux` | Permissions, files and accounts |
| `make database` | SQL queries and vulnerability assessment |
| `make crypto` | Integrity and encryption |
| `make suricata` | Alerts of each capture |
| `make elastic` | Phishing investigation. Kibana opens at `http://127.0.0.1:15601` |
| `make splunk SPLUNK_GENERAL_TERMS=--accept-sgt-current-at-splunk-com` | Log investigation. The option accepts the [Splunk General Terms](https://www.splunk.com/en_us/legal/splunk-general-terms.html) |
| `make test` | Tests |
| `make pdf` | PDF files. Requires pandoc, LaTeX and `rsvg-convert` |
| `make clean` | Removes the containers and their data |

`make splunk` and `make elastic` need about 2 GB of free memory each. Splunk only publishes an image for x86-64, so on Apple silicon it runs with emulation.

## How the results are checked

- [`tests/`](tests) verifies the Python program, the links between documents and that the generated data is always the same.
- The Suricata alerts are compared with a [list of expected alerts](lab/suricata/expected.txt).
- The logs for Splunk and Elastic are synthetic and contain known incidents. The scripts compare each answer with them and stop if one is different.

The first two checks run on GitHub for each change.

## Structure

```text
1-… to 9-…        Documents of each section
evidence/         Output of the commands, as recorded
captures/         Network captures (.pcap)
lab/              Containers, scenarios, rules, queries and data generators
tools/            Diagrams, screenshots and PDF files
pdf/              One PDF for each section
```

## Scope

- Brisa Outdoor and its employees are fictional. The laboratory uses names and public addresses reserved for documentation (`.example`, RFC 5737).
- The attacks only run inside a container network without Internet access. The passwords in the files belong to that network.
- The sequence of topics follows the Google Cybersecurity Professional Certificate. Section 9 follows the Datacom simulation on Forage.
- The product icons in the diagrams come from [theSVG](https://github.com/GLINCKER/thesvg) and are trademarks of their owners.

## License

[MIT](LICENSE) © Alan Salazar
