"""Generate risk-assessment.xlsx. Requires openpyxl."""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from risks import RISKS

HEADERS = ["ID", "Scenario", "Consequence", "P", "I", "Risk", "Level", "Existing measure", "P", "I", "Risk", "Level",
           "Proposed measure", "P", "I", "Risk", "Level", "Responsible", "Term"]
GROUPS = [(1, 3, "Risk"), (4, 7, "Without measures"), (8, 12, "Today"), (13, 17, "With the proposed measure"), (18, 19, "Plan")]
WIDTHS = [6, 38, 28, 5, 5, 7, 10, 24, 5, 5, 7, 10, 38, 5, 5, 7, 10, 18, 11]
COLOURS = {"Low": "CFE8D5", "Medium": "FCE9B4", "High": "F8CBA6", "Critical": "EFA3A0"}
LEVEL = '=IF({0}<=4,"Low",IF({0}<=9,"Medium",IF({0}<=16,"High","Critical")))'
THIN = Side(style="thin", color="D0D7DE")


def main() -> None:
    book = Workbook()
    sheet = book.active
    sheet.title = "Risk register"
    sheet["A1"] = "Brisa Outdoor: risk assessment"
    sheet["A1"].font = Font(bold=True, size=14)
    for first, last, title in GROUPS:
        sheet.merge_cells(start_row=3, start_column=first, end_row=3, end_column=last)
        sheet.cell(3, first, title)
    for column, (title, width) in enumerate(zip(HEADERS, WIDTHS), 1):
        sheet.cell(4, column, title)
        sheet.column_dimensions[get_column_letter(column)].width = width
        for row in (3, 4):
            cell = sheet.cell(row, column)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="24415F")
            cell.alignment = Alignment(horizontal="center", vertical="center")
    for row, risk in enumerate(RISKS, 5):
        code, scenario, effect, before, existing, today, proposal, after, owner, term = risk
        sheet.row_dimensions[row].height = 48
        values = [code, scenario, effect, *before, f"=D{row}*E{row}", LEVEL.format(f"F{row}"),
                  existing, *today, f"=I{row}*J{row}", LEVEL.format(f"K{row}"),
                  proposal, *after, f"=N{row}*O{row}", LEVEL.format(f"P{row}"), owner, term]
        for column, value in enumerate(values, 1):
            cell = sheet.cell(row, column, value)
            cell.border = Border(bottom=THIN)
            text = column in (2, 3, 8, 13, 18)
            cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal=None if text else "center")
    last = 4 + len(RISKS)
    for letter in "GLQ":
        for name, colour in COLOURS.items():
            rule = CellIsRule(operator="equal", formula=[f'"{name}"'], fill=PatternFill("solid", bgColor=colour))
            sheet.conditional_formatting.add(f"{letter}5:{letter}{last}", rule)
    scale = DataValidation(type="whole", operator="between", formula1="1", formula2="5", showErrorMessage=True,
                           error="Probability and impact go from 1 to 5.")
    sheet.add_data_validation(scale)
    for letters in ("D5:E", "I5:J", "N5:O"):
        scale.add(f"{letters}{last}")
    sheet.freeze_panes = "C5"

    guide = book.create_sheet("Scales")
    rows = [("Value", "Probability", "Impact"), (1, "Less than once in five years", "No effect on customers"),
            (2, "Once in two to five years", "Less than one hour without service"),
            (3, "Once a year", "One day without service or loss of internal data"),
            (4, "Several times a year", "Personal data of some customers exposed"),
            (5, "Already happening", "Personal data of all customers, or several days without service"),
            (), ("Risk", "Level", "Treatment"), ("1 to 4", "Low", "Accept and review once a year"),
            ("5 to 9", "Medium", "Measure planned within six months"),
            ("10 to 16", "High", "Measure started within one month"), ("17 to 25", "Critical", "Measure started the same day")]
    for row in rows:
        guide.append(row)
    for row in (1, 8):
        for cell in guide[row]:
            cell.font = Font(bold=True)
    for letter, width in zip("ABC", (12, 32, 60)):
        guide.column_dimensions[letter].width = width
    book.properties.creator = book.properties.lastModifiedBy = "Alan Salazar"
    book.properties.title = "Risk assessment"
    book.save(Path(__file__).with_name("risk-assessment.xlsx"))


if __name__ == "__main__":
    main()
