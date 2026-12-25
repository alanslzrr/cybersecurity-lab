"""Risks of sections 4.2 and 9. The workbook and the matrix are generated from this list."""

# id, scenario, consequence, without measures (P, I), existing measure, today (P, I),
# proposed measure, afterwards (P, I), responsible, term
RISKS = [
    ("R1", "The account of a former employee stays active and somebody uses it", "Access to internal data", (5, 4),
     "None", (5, 4), "Disable on the last day and compare every month with staff records", (1, 4), "Human Resources", "1 week"),
    ("R2", "The administration panel is opened with a guessed password", "Changed prices, control of the shop", (5, 5),
     "Password", (4, 5), "HTTPS, restricted origin, rate limit and second factor", (1, 5), "Operations", "1 week"),
    ("R3", "The shop account is used to copy the database", "Exposure of personal data", (4, 5),
     "Database without public address", (3, 5), "Least privilege and mandatory TLS", (1, 5), "Operations", "2 weeks"),
    ("R4", "A look-alike domain obtains staff passwords", "Access to mail and files", (5, 4),
     "Mail filter", (4, 4), "Second factor resistant to phishing and block on DNS", (2, 4), "IT", "1 month"),
    ("R5", "Orders are read by changing the number in the address", "Notification to customers and authority", (5, 4),
     "Login required", (4, 4), "Check the owner of the order in each request", (1, 4), "Development", "2 weeks"),
    ("R6", "A SYN flood stops the shop", "Lost sales", (4, 4),
     "Provider contract", (3, 4), "SYN cookies and filtering by the provider", (1, 4), "Operations", "1 month"),
    ("R7", "Ransomware encrypts the servers", "Prolonged stop", (4, 5),
     "Daily backup, never tested", (3, 5), "Offline copy and quarterly restore test", (2, 3), "Operations", "1 month"),
    ("R8", "The only DNS server fails", "The company cannot use any system by name", (4, 3),
     "Manual restart", (3, 3), "Second server and monitoring", (1, 3), "Operations", "2 months"),
]


def level(value: int) -> str:
    return "Low" if value <= 4 else "Medium" if value <= 9 else "High" if value <= 16 else "Critical"
