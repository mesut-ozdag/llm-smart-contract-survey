"""Collect the results in one Excel file, the supplementary file of the article."""
import re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from common import DATA, RESULTS, read_csv

C = DATA / "coding"
systems = {r["key"]: r for r in read_csv(C / "systems.csv")}
YES = {"0": "no", "1": "yes"}
CONT = {"0": "0 none found", "1": "1 partial", "2": "2 controlled"}


def codes(path):
    rows = []
    for r in read_csv(path):
        s = systems[r["key"]]
        rows.append([r["key"], s["system"], s["stage"], " ".join(r["roles"]), " ".join(r["adaptation"]),
                     "E" + r["evidence"], YES[r["incidents"]], CONT[r["contamination"]], YES[r["cost"]],
                     r.get("note", "")])
    return rows


wb = Workbook()
wb.calculation.calcMode = "autoNoTable"
wb.calculation.iterate = True
readme = wb.active
readme.title = "README"
for text in ['Large Language Models for Smart Contract Security and Analytics • Survey data', 'STUDY SELECTION', 'Included     448 studies across seven stages. S01–S12 are the citation additions.', 'Screening log     2,245 database records plus three earlier studies (H1–H3).', 'Citation review     48 records assessed after filtering. The author confirmed 12 inclusions and 36 exclusions.', 'Citation seeds     OpenAlex matches for both iterations, including unresolved studies.', 'Citation log     7,090 distinct records. The archive also contains 18,415 links in edges.csv.', 'INDEPENDENT CODING', 'Coder 1 and Coder 2 independently coded all 81 systems using the same codebook.', 'Codes final     Resolved codes. Resolutions lists the 84 field-level disagreements.', 'Agreement     Cohen’s kappa before reconciliation. Ordered fields also have weighted kappa.', 'Codebook     Definitions and values. Cited basis records the source used for each citation.', 'SEARCH DATES AND SCOPE', '22 December 2026     OpenAlex and arXiv. 23 December 2026     Scopus, Web of Science Core Collection and Crossref.', '23 December 2026     Two iterations of backward and forward citation tracking via OpenAlex.', 'The author manually verified all 48 eligibility decisions and the stage assignments of the 12 included studies.', 'first_year records the earliest year in the map. year is the bibliographic year of the selected record.']:
    readme.append([text])
readme.column_dimensions["A"].width = 112
readme.sheet_view.showGridLines = False
for cell in readme["A"]:
    h = cell.row in (1,2,8,13)
    cell.font = Font(name="Calibri", size=14 if cell.row==1 else 11, bold=h, color="FFFFFF" if h else "173451")
    cell.fill = PatternFill("solid", fgColor="153453" if cell.row==1 else "176969" if h else "EFF5F8" if cell.row%2==0 else "F9FBFC")
    cell.alignment = Alignment(wrap_text=True, vertical="center", indent=1)
    readme.row_dimensions[cell.row].height = 38 if cell.row==1 else 24 if h else 31


def sheet(name, head, rows, widths):
    ws = wb.create_sheet(name)
    ws.append(head)
    for r in rows:
        ws.append([int(c) if re.fullmatch(r"\d{1,5}", str(c)) else re.sub(r"[\x00-\x08\x0b-\x1f]", "", str(c)) for c in r])
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="153453")
    for i, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.row_dimensions[1].height = 24
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions


table = lambda path: (lambda r: (list(r[0]), [list(x.values()) for x in r]))(read_csv(path))
sheet("Included", *table(RESULTS / "included_studies.csv"), [11, 90, 15, 10, 45, 37, 17, 41, 28])
sheet("Screening log", *table(RESULTS / "screening_log.csv"), [11, 90, 15, 10, 45, 37, 17, 41, 44, 28])
head = ["key", "system", "stage", "roles", "adaptation", "evidence", "incidents", "contamination", "cost", "note"]
widths = [22, 28, 34, 15, 17, 14, 14, 22, 11, 120]
sheet("Codes final", head[:-1], [r[:-1] for r in codes(RESULTS / "final_codes.csv")], widths)
sheet("Coder 1", head[:-1], [r[:-1] for r in codes(C / "pass1.csv")], widths)
sheet("Coder 2", head, codes(C / "pass2.csv"), widths)
sheet("Codebook", *table(C / "codebook.csv"), [16, 10, 110])
sheet("Cited basis", *table(DATA / "cited_basis.csv"), [22, 100, 10, 38, 42, 20])
sheet("Agreement", *table(RESULTS / "agreement.csv"), [31,14,15,14,23])
sheet("Resolutions", ["key","field","coder_1","coder_2","final"], table(C / "resolutions.csv")[1], [22,24,17,17,17])
B = DATA / "snowball"
sheet("Citation review", *table(B / "reviews.csv"), [14,19,16,85,39,28,95,36,28])
sheet("Citation seeds", *table(B / "seeds.csv"), [13,14,18,83,83,40,20,23,23])
sheet("Citation log", *table(B / "candidates.csv"), [13,19,15,85,40,23,22,15,23,18,16,16,19,28,13])
wb.save(RESULTS / "coding_and_screening.xlsx")
print("written results/coding_and_screening.xlsx")
