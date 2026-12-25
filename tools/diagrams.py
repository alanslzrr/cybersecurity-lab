"""Draw the diagrams of the documents as SVG files in assets/.

The product icons in tools/icons come from theSVG (https://github.com/GLINCKER/thesvg).
They identify each product and remain trademarks of their owners.
"""

from __future__ import annotations

import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "9-threat-analysis-and-risk"))
from risks import RISKS, level  # noqa: E402

INK, MUTED, LINE = "#1b2733", "#566473", "#7b8896"
BLUE, RED, GREEN, AMBER = "#24557f", "#a83c32", "#2a7353", "#94630c"
TINT = {BLUE: "#eaf1f7", RED: "#faecea", GREEN: "#e9f4ee", AMBER: "#fbf2de", LINE: "#f5f7f9"}


class Canvas:
    def __init__(self, width: int, height: int, title: str) -> None:
        self.width, self.height, self.title = width, height, title
        self.items: list[str] = []
        self.icons = 0

    def text(self, x: float, y: float, value: str, size: int = 14, colour: str = INK, weight: int = 400,
             anchor: str = "start", mono: bool = False) -> None:
        family = "Menlo, Consolas, monospace" if mono else "Helvetica, Arial, sans-serif"
        self.items.append(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
                          f'fill="{colour}" text-anchor="{anchor}">{escape(value)}</text>')

    def icon(self, name: str, x: float, y: float, size: int = 28) -> None:
        source = (ROOT / "tools" / "icons" / f"{name}.svg").read_text()
        attributes, body = re.search(r"<svg([^>]*)>(.*)</svg>", source, re.S).groups()
        box = re.search(r'viewBox="([^"]+)"', attributes).group(1)
        fill = re.search(r'\bfill="([^"]+)"', attributes)
        self.icons += 1
        prefix = f"i{self.icons}-"
        body = re.sub(r"<title>.*?</title>", "", body, flags=re.S)
        body = re.sub(r'\bid="([^"]+)"', rf'id="{prefix}\1"', body)
        body = re.sub(r"url\(#([^)]+)\)", rf"url(#{prefix}\1)", body)
        body = re.sub(r'href="#([^"]+)"', rf'href="#{prefix}\1"', body)
        self.items.append(f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{box}"'
                          + (f' fill="{fill.group(1)}"' if fill else "") + f">{body}</svg>")

    def node(self, x: float, y: float, w: float, h: float, title: str, *lines: str, colour: str = BLUE,
             icon: str | None = None, dashed: bool = False) -> None:
        dash = ' stroke-dasharray="6 4"' if dashed else ""
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{TINT[colour]}" '
                          f'stroke="{colour}" stroke-width="1.5"{dash}/>')
        left = x + 14
        if icon:
            self.icon(icon, x + 14, y + h / 2 - 15, 30)
            left += 42
        top = y + h / 2 - (len(lines) * 18) / 2 + 5
        self.text(left, top, title, 15, INK, 700)
        for n, line in enumerate(lines, 1):
            self.text(left, top + 18 * n, line, 13, MUTED)

    def zone(self, x: float, y: float, w: float, h: float, title: str, colour: str = LINE) -> None:
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="none" stroke="{colour}" '
                          'stroke-width="1.5" stroke-dasharray="7 5"/>')
        self.text(x + 16, y + 24, title, 13, colour if colour != LINE else MUTED, 700)

    def arrow(self, points: list[tuple[float, float]], label: str = "", at: tuple[float, float] | None = None,
              colour: str = LINE, dashed: bool = False, anchor: str = "middle") -> None:
        path = "M" + " L".join(f"{x} {y}" for x, y in points)
        dash = ' stroke-dasharray="6 4"' if dashed else ""
        self.items.append(f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="1.8"{dash} '
                          f'marker-end="url(#head{colour[1:]})"/>')
        if label:
            (x1, y1), (x2, y2) = points[0], points[-1]
            x, y = at or ((x1 + x2) / 2, (y1 + y2) / 2 - 8)
            self.text(x, y, label, 12, colour if colour != LINE else MUTED, 600, anchor)

    def save(self, name: str) -> None:
        heads = "".join(
            f'<marker id="head{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
            for c in (LINE, BLUE, RED, GREEN, AMBER))
        body = "\n".join(self.items)
        (ROOT / "assets" / f"diagram-{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {self.width} {self.height}" width="{self.width}" height="{self.height}" role="img">\n'
            f"<title>{escape(self.title)}</title>\n<defs>{heads}</defs>\n"
            f'<rect width="{self.width}" height="{self.height}" rx="14" fill="#ffffff"/>\n{body}\n</svg>\n')


def laboratory() -> None:
    c = Canvas(1080, 620, "Architecture of the laboratory")
    c.zone(30, 30, 660, 380, "Isolated network 10.20.0.0/24, without Internet access")
    c.node(60, 75, 190, 70, "Workstation", "10.20.0.10", icon="debian")
    c.node(60, 175, 190, 70, "New customer", "10.20.0.11", icon="debian")
    c.node(60, 300, 190, 70, "Test attacker", "10.20.0.99", colour=RED, icon="bash")
    c.node(450, 75, 210, 70, "DNS", "10.20.0.53", icon="debian")
    c.node(450, 165, 210, 70, "Online shop", "10.20.0.80", icon="nginx")
    c.node(450, 255, 210, 60, "Database", "10.20.0.30", icon="mariadb")
    c.node(450, 330, 210, 60, "Look-alike site", "10.20.0.66", colour=RED, icon="nginx")
    c.arrow([(250, 100), (450, 100)], "names")
    c.arrow([(250, 122), (350, 122), (350, 190), (450, 190)], "HTTP, HTTPS", (358, 160), anchor="start")
    c.arrow([(250, 210), (450, 210)], "HTTP", (300, 202))
    c.arrow([(250, 325), (400, 325), (400, 224), (450, 224)], "flood, passwords", (258, 317), RED, anchor="start")
    c.arrow([(60, 335), (45, 335), (45, 110), (60, 110)], "scan", (52, 165), RED, anchor="start")
    c.node(740, 75, 310, 70, "Captures", "Five .pcap files with real traffic", colour=GREEN, icon="wireshark")
    c.node(740, 195, 310, 70, "Detection rules", "Suricata, six rules", colour=GREEN)
    c.node(740, 315, 310, 70, "File server", "Separate container without network", icon="debian")
    c.arrow([(690, 110), (740, 110)], colour=GREEN)
    c.arrow([(895, 145), (895, 195)], "read", (905, 175), GREEN, anchor="start")
    c.zone(30, 440, 1020, 150, "Investigation, on localhost only")
    c.node(60, 480, 240, 80, "Log generator", "One week, known incidents", icon="python")
    c.node(400, 480, 240, 80, "Splunk", "SSH and web logs", colour=GREEN, icon="splunk")
    c.node(760, 480, 260, 80, "Elastic", "Mail, DNS and proxy", colour=GREEN, icon="elastic")
    c.arrow([(300, 520), (400, 520)])
    c.arrow([(180, 560), (180, 575), (890, 575), (890, 560)])
    c.save("laboratory")


def segmentation() -> None:
    c = Canvas(1040, 480, "Proposed network zones and permitted connections")
    c.node(40, 60, 170, 80, "Internet", "Customers", colour=LINE)
    c.zone(330, 30, 260, 140, "Public zone", BLUE)
    c.node(355, 70, 210, 75, "Online shop", "nginx", icon="nginx")
    c.zone(740, 30, 260, 140, "Data zone", GREEN)
    c.node(765, 70, 210, 75, "Database", "MariaDB", colour=GREEN, icon="mariadb")
    c.zone(40, 290, 260, 150, "Staff zone", LINE)
    c.node(65, 335, 210, 75, "Workstations", "70 devices", colour=LINE)
    c.zone(400, 290, 220, 150, "Services zone", BLUE)
    c.node(420, 335, 180, 75, "DNS and proxy", "Two servers")
    c.zone(740, 290, 260, 150, "Administration zone", AMBER)
    c.node(765, 335, 210, 75, "Administrators", "Second factor", colour=AMBER, icon="bash")
    c.arrow([(210, 100), (355, 100)], "443", (282, 92))
    c.arrow([(565, 107), (765, 107)], "3306 with TLS", (665, 99))
    c.arrow([(170, 290), (170, 215), (430, 215), (430, 170)], "443", (290, 207))
    c.arrow([(275, 372), (420, 372)], "53, 443", (350, 364))
    c.arrow([(510, 290), (510, 250), (100, 250), (100, 140)], "443 filtered", (320, 243))
    c.arrow([(800, 290), (800, 230), (530, 230), (530, 170)], "443 /admin/, SSH", (665, 222), AMBER)
    c.arrow([(910, 290), (910, 170)], "3306 with TLS", (918, 235), AMBER, anchor="start")
    c.text(520, 466, "Everything that is not drawn is denied.", 13, MUTED, 600, "middle")
    c.save("segmentation")


def syn_flood() -> None:
    c = Canvas(1000, 500, "Connection queue during a SYN flood")
    columns = {"a": 170, "w": 500, "n": 830}
    c.node(70, 30, 200, 62, "10.20.0.200", "Address without a machine", colour=RED)
    c.node(400, 30, 200, 62, "Online shop", "Queue of 32", icon="nginx")
    c.node(730, 30, 200, 62, "New customer", "10.20.0.11", icon="debian")
    for x in columns.values():
        c.items.append(f'<path d="M{x} 92V470" stroke="{LINE}" stroke-dasharray="3 5"/>')
    c.arrow([(170, 130), (494, 130)], "SYN", colour=RED)
    c.arrow([(500, 160), (176, 160)], "SYN, ACK without an answer", colour=LINE, dashed=True)
    c.arrow([(170, 200), (494, 200)], "SYN, about 160 times per second", colour=RED)
    c.node(385, 225, 230, 62, "25 half-open connections", "No room for unknown clients", colour=AMBER)
    c.arrow([(830, 320), (506, 320)], "SYN", colour=BLUE)
    c.text(500, 345, "discarded", 13, RED, 700, "middle")
    c.arrow([(830, 370), (506, 370)], "SYN again, one second later", colour=BLUE)
    c.text(500, 395, "discarded", 13, RED, 700, "middle")
    c.node(700, 410, 260, 56, "Timeout after 2 seconds", colour=RED)
    c.save("syn-flood")


def hybrid_encryption() -> None:
    c = Canvas(1060, 400, "Hybrid encryption between Operations and Finance")
    c.zone(30, 30, 420, 340, "Operations", BLUE)
    c.zone(610, 30, 420, 340, "Finance", GREEN)
    c.node(55, 75, 160, 62, "suppliers.csv", "Bank details")
    c.node(265, 75, 160, 62, "AES-256", "With PBKDF2", icon="openssl")
    c.node(55, 185, 160, 62, "Session key", "256 random bits")
    c.node(265, 185, 160, 62, "RSA-OAEP", "3072 bits", icon="openssl")
    c.node(265, 290, 160, 56, "Public key", "of Finance", colour=GREEN)
    c.node(635, 75, 160, 62, "AES-256", "Decrypts", colour=GREEN, icon="openssl")
    c.node(850, 75, 155, 62, "suppliers.csv", "Identical", colour=GREEN)
    c.node(635, 185, 160, 62, "RSA-OAEP", "Decrypts", colour=GREEN, icon="openssl")
    c.node(635, 290, 160, 56, "Private key", "Never leaves", colour=GREEN)
    c.arrow([(215, 106), (265, 106)])
    c.arrow([(215, 216), (265, 216)])
    c.arrow([(135, 185), (135, 160), (345, 160), (345, 137)])
    c.arrow([(345, 290), (345, 247)], colour=GREEN)
    c.arrow([(425, 106), (635, 106)], "suppliers.enc")
    c.arrow([(425, 216), (635, 216)], "session.key.enc")
    c.arrow([(715, 185), (715, 137)], "session key", (725, 166), GREEN, anchor="start")
    c.arrow([(715, 290), (715, 247)], colour=GREEN)
    c.arrow([(795, 106), (850, 106)], colour=GREEN)
    c.text(530, 310, "Untrusted", 13, RED, 700, "middle")
    c.text(530, 328, "channel", 13, RED, 700, "middle")
    c.save("hybrid-encryption")


def order_threat_model() -> None:
    c = Canvas(1060, 330, "Data flow of the order page")
    c.node(40, 110, 190, 76, "Customer", "Browser with session", colour=LINE)
    c.node(330, 110, 170, 76, "Web server", "TLS, logs", icon="nginx")
    c.node(560, 110, 190, 76, "Shop application", "Checks the session")
    c.node(850, 110, 170, 76, "Database", "Orders", colour=GREEN, icon="mariadb")
    c.arrow([(230, 135), (330, 135)], "/orders/43000", (281, 122))
    c.arrow([(330, 165), (230, 165)], "order", (281, 182))
    c.arrow([(500, 148), (560, 148)])
    c.arrow([(750, 135), (850, 135)], "query", (800, 122))
    c.arrow([(850, 165), (750, 165)], "rows", (800, 182))
    for x, name in ((262, "Boundary 1: Internet"), (782, "Boundary 2: data")):
        c.items.append(f'<path d="M{x} 60V104M{x} 196V226" stroke="{RED}" stroke-width="2" stroke-dasharray="6 5"/>')
        c.text(x, 48, name, 13, RED, 700, "middle")
    c.node(510, 235, 290, 64, "Missing check", "Is this order from this customer?", colour=RED)
    c.arrow([(655, 235), (655, 186)], colour=RED)
    c.save("order-threat-model")


def attack_tree() -> None:
    c = Canvas(1040, 400, "Attack tree for reading the orders of other customers")
    c.node(350, 30, 340, 62, "Read the orders of other customers", "Objective of the attacker", colour=RED)
    c.node(40, 160, 270, 76, "Change the order number", "Needs one normal account")
    c.node(385, 160, 270, 76, "Use another person's session", "Needs to deceive a customer")
    c.node(730, 160, 270, 76, "Query the database", "Needs an error in the application")
    c.node(40, 300, 270, 70, "No ownership check", "Confirmed, difficulty: very low", colour=RED)
    c.node(385, 300, 270, 70, "Look-alike site", "Seen in 7.3, difficulty: medium", colour=AMBER)
    c.node(730, 300, 270, 70, "Excessive privileges", "Corrected in 4.7, difficulty: high", colour=GREEN)
    c.arrow([(175, 160), (175, 125), (450, 125), (450, 92)])
    c.arrow([(520, 160), (520, 92)])
    c.arrow([(865, 160), (865, 125), (590, 125), (590, 92)])
    for x, colour in ((175, RED), (520, AMBER), (865, GREEN)):
        c.arrow([(x, 300), (x, 236)], colour=colour)
    c.save("attack-tree")


def detection_pipeline() -> None:
    c = Canvas(1060, 300, "From the capture to the alert")
    c.node(30, 100, 180, 76, "Capture", "Five .pcap files", icon="wireshark")
    c.node(280, 100, 180, 76, "Decoder", "IP, TCP, DNS, HTTP")
    c.node(530, 100, 190, 76, "Rule engine", "Compares each message")
    c.node(530, 30, 190, 46, "lab.rules, six rules", colour=AMBER)
    c.node(800, 40, 230, 66, "fast.log", "One line per alert", colour=GREEN)
    c.node(800, 125, 230, 66, "eve.json", "Alerts and activity", colour=GREEN)
    c.node(800, 215, 230, 60, "SIEM", "Sections 7.2 and 7.3", colour=LINE, dashed=True)
    c.node(280, 215, 440, 60, "Automatic check", "The alerts must match expected.txt on each change", colour=LINE)
    c.arrow([(210, 138), (280, 138)])
    c.arrow([(460, 138), (530, 138)])
    c.arrow([(625, 76), (625, 100)], colour=AMBER)
    c.arrow([(720, 125), (760, 125), (760, 73), (800, 73)], colour=GREEN)
    c.arrow([(720, 155), (800, 155)], colour=GREEN)
    c.arrow([(915, 191), (915, 215)], dashed=True)
    c.arrow([(800, 175), (745, 175), (745, 245), (720, 245)])
    c.save("detection-pipeline")


def phishing_investigation() -> None:
    c = Canvas(1080, 330, "Path of the phishing campaign and its evidence")
    steps = [("9 received it", "Message at 09:12", RED), ("5 opened the page", "From 09:16 to 09:44", RED),
             ("2 sent the password", "lbello and nduarte", RED), ("Second domain", "1 visit, one day later", AMBER)]
    sources = [("Mail", "Sender and subject"), ("DNS and proxy", "Name, address, GET"),
               ("Proxy", "Method POST"), ("DNS and proxy", "Same address")]
    for n, ((title, note, colour), (source, detail)) in enumerate(zip(steps, sources)):
        x = 30 + 265 * n
        c.node(x, 40, 220, 76, title, note, colour=colour)
        c.node(x, 170, 220, 66, source, detail, icon="elasticsearch", colour=BLUE)
        c.arrow([(x + 110, 170), (x + 110, 116)])
        if n < 3:
            c.arrow([(x + 220, 78), (x + 265, 78)], colour=RED if n < 2 else AMBER)
        c.arrow([(x + 110, 236), (x + 110, 268)], colour=GREEN)
    c.node(30, 268, 1015, 46, "One search in Kibana over the three sources, sorted by time", colour=GREEN, icon="kibana")
    c.save("phishing-investigation")


def allow_list() -> None:
    c = Canvas(1060, 300, "Flow of the allow list update")
    c.node(30, 40, 180, 60, "allow_list.txt", "8 entries")
    c.node(30, 140, 180, 60, "revoked.txt", "5 entries", colour=RED)
    c.node(290, 90, 200, 70, "Validate", "Module ipaddress", icon="python")
    c.node(570, 90, 200, 70, "Compare networks", "New list", icon="python")
    c.node(850, 30, 180, 60, "Replace the file", "In one operation", colour=GREEN)
    c.node(850, 125, 180, 60, "Report", "Exit code 0 or 1", colour=GREEN)
    c.node(290, 215, 200, 56, "Error, exit code 2", "Nothing changes", colour=RED)
    c.arrow([(210, 70), (250, 70), (250, 115), (290, 115)])
    c.arrow([(210, 170), (250, 170), (250, 137), (290, 137)])
    c.arrow([(490, 125), (570, 125)])
    c.arrow([(770, 115), (810, 115), (810, 60), (850, 60)], colour=GREEN)
    c.arrow([(770, 137), (810, 137), (810, 155), (850, 155)], colour=GREEN)
    c.arrow([(390, 160), (390, 215)], "invalid line", (400, 193), RED, anchor="start")
    c.save("allow-list")


def risk_matrix() -> None:
    c = Canvas(1000, 520, "Risk matrix today and with the proposed measures")
    shade = {"Low": "#dcefe3", "Medium": "#fcf0cc", "High": "#f9d9c0", "Critical": "#f2b9b5"}
    for offset, title, index in ((90, "Today", 5), (570, "With the proposed measures", 7)):
        c.text(offset + 190, 40, title, 16, INK, 700, "middle")
        cells: dict[tuple[int, int], list[str]] = {}
        for risk in RISKS:
            cells.setdefault(risk[index], []).append(risk[0])
        for p in range(1, 6):
            for i in range(1, 6):
                x, y = offset + (i - 1) * 76, 60 + (5 - p) * 76
                c.items.append(f'<rect x="{x}" y="{y}" width="72" height="72" rx="6" fill="{shade[level(p * i)]}"/>')
                names = cells.get((p, i), [])
                for n, name in enumerate(names):
                    top = y + 41 + (n - (len(names) - 1) / 2) * 22
                    c.text(x + 36, top, name, 17, INK, 700, "middle")
            c.text(offset - 14, 60 + (5 - p) * 76 + 41, str(p), 13, MUTED, 600, "middle")
            c.text(offset + (p - 1) * 76 + 36, 458, str(p), 13, MUTED, 600, "middle")
        c.text(offset + 190, 480, "Impact", 13, MUTED, 600, "middle")
        c.items.append(f'<text transform="translate({offset - 38} 250) rotate(-90)" font-family="Helvetica, Arial, sans-serif" '
                       f'font-size="13" font-weight="600" fill="{MUTED}" text-anchor="middle">Probability</text>')
    for n, name in enumerate(shade):
        c.items.append(f'<rect x="{330 + n * 95}" y="494" width="14" height="14" rx="3" fill="{shade[name]}"/>')
        c.text(350 + n * 95, 506, name, 13, MUTED)
    c.save("risk-matrix")


if __name__ == "__main__":
    for draw in (laboratory, segmentation, syn_flood, hybrid_encryption, order_threat_model, attack_tree,
                 detection_pipeline, phishing_investigation, allow_list, risk_matrix):
        draw()
