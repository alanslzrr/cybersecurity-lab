# 9. Threat analysis and risk assessment

This section follows the structure of the [Datacom cybersecurity simulation on Forage](https://www.theforage.com/simulations/datacom/cybersecurity-zm6d): first, research on a threat group, and then a risk assessment for a client.

## Part 1. Research on APT34

### Background

A technology company has suffered an attack attributed to APT34. Before estimating the effect, the client needs to know who they are and how they work.

### Findings

| Aspect | Details |
|---|---|
| Other names | OilRig, Helix Kitten |
| Active since | At least 2014 |
| Association | Security vendors link the group to the interests of the Iranian government |
| Target sectors | Energy, finance, telecommunications and government agencies, mainly in the Middle East |
| Motive | Espionage and long-term access, more than immediate financial gain |

### Techniques and defence

| Phase | Technique (MITRE ATT&CK) | Defence | Exercise |
|---|---|---|---|
| Initial access | Spear phishing, T1566 | Second factor resistant to phishing, attachment analysis | [5.4](../5-incident-response/5.4-journal-phishing.md), [7.3](../7-security-monitoring/7.3-elastic.md) |
| Execution | PowerShell and other interpreters, T1059 | Script logging and signed scripts only | |
| Credentials | Password spraying, T1110.003 | Search for successful logins after many failures | [7.2](../7-security-monitoring/7.2-splunk.md) |
| Persistence | Valid accounts, T1078 | Review of accounts of former employees | [4.6](../4-assets-threats-vulnerabilities/4.6-access-control-review.md) |
| Command and control | DNS, T1071.004 | Record DNS queries and look for unusual names | [7.1](../7-security-monitoring/7.1-suricata.md) |

A group that seeks to stay unnoticed is not found with alerts for noisy attacks. The defence depends on keeping logs for long enough and comparing them. In 7.2, the attack that succeeded was the slow one.

**Source:** [MITRE ATT&CK, OilRig (G0049)](https://attack.mitre.org/groups/G0049/).

## Part 2. Risk assessment

### Client

Brisa Outdoor has basic physical security: a fence, a locked server room and cameras. The assessment covers its information systems.

### Method

1. Identify what has to be protected ([asset inventory](../4-assets-threats-vulnerabilities/4.1-asset-inventory.md)).
2. Describe scenarios with cause, event and consequence.
3. Estimate probability and impact, first without measures, then with the existing ones and finally with the proposed ones.
4. Compare the result with the level that the client accepts.

### Risk matrix

![Position of the eight risks today and with the proposed measures](../assets/diagram-risk-matrix.svg)

| Value | Level | Treatment |
|---|---|---|
| 1 to 4 | Low | Accept and review once a year |
| 5 to 9 | Medium | Measure planned within six months |
| 10 to 16 | High | Measure started within one month |
| 17 to 25 | Critical | Measure started the same day |

### Workbook

[`risk-assessment.xlsx`](risk-assessment.xlsx) contains the scenarios, three evaluations of each risk, the person responsible and the term. Risk and level are calculated with formulas, so a change in probability or impact updates the rest. It is generated with [`build_workbook.py`](build_workbook.py).

### Conclusions

- Two risks are critical today, R1 and R2. Both can be corrected in one week without buying anything.
- With the proposed measures, no risk stays above medium.
- The existing physical security does not reduce any of the eight risks. All of them come through the network or through an account.

## Additional resources

- [NIST SP 800-30 Rev. 1, Guide for Conducting Risk Assessments](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-30r1.pdf)
- [CISA, Guide to Getting Started with a Cybersecurity Risk Assessment](https://www.cisa.gov/sites/default/files/video/22_1201_safecom_guide_to_cybersecurity_risk_assessment_508-r1.pdf)
