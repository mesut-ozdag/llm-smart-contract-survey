"""Create two blank forms for human coders. They do not contain any existing code."""
import sys
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from common import DATA, RESULTS, read_csv

HEAD = ["no", "key", "system", "title", "link", "roles (e.g. G C)", "adaptation (P or R F A)",
        "evidence", "incidents", "contamination", "cost", "note / page"]
LISTS = {"H": "E0,E1,E2,E3,E4", "I": "yes,no", "J": "0,1,2", "K": "yes,no"}
RULES = ["Coder name:", "Date finished:", "",
         "Read the full text of each paper and fill columns F to K using the Codebook sheet.",
         "Assign the six codes yourself using the full text and codebook.",
         "Do not discuss codes with the other coder and do not look at existing codes before both sheets are complete.",
         "Several roles may be given, separated by spaces. P is used alone; R, F and A may be combined.",
         "If a case is unclear, choose the best code and explain it in the note column with a page number."]
systems = sorted(read_csv(DATA / "coding" / "systems.csv"), key=lambda r: r["system"].lower())
folder = RESULTS / "coding_forms"
folder.mkdir(parents=True, exist_ok=True)
for who in "AB":
    wb = Workbook()
    ws = wb.active
    ws.title = "Coding"
    ws.append(HEAD)
    for i, s in enumerate(systems, 1):
        ws.append([i, s["key"], s["system"], s["title"], s["link"]])
    for col, values in LISTS.items():
        rule = DataValidation(type="list", formula1=f'"{values}"', allow_blank=True)
        ws.add_data_validation(rule)
        rule.add(f"{col}2:{col}{len(systems) + 1}")
    for col, width in zip("ABCDEFGHIJKL", (5, 16, 22, 70, 40, 16, 18, 10, 10, 14, 8, 50)):
        ws.column_dimensions[col].width = width
    for c in ws[1]:
        c.font, c.fill = Font(bold=True), PatternFill("solid", fgColor="D9E6F2")
        c.alignment = Alignment(wrap_text=True)
    ws.freeze_panes = "D2"
    book = wb.create_sheet("Codebook")
    book.append(["field", "code", "definition"])
    for r in read_csv(DATA / "coding" / "codebook.csv"):
        book.append(list(r.values()))
    book.column_dimensions["C"].width = 110
    info = wb.create_sheet("Instructions")
    for r in RULES:
        info.append([r])
    info.column_dimensions["A"].width = 110
    wb.save(folder / f"coding_form_coder_{who}.xlsx")
print("written results/coding_forms")
