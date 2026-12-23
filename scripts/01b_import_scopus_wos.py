"""Reduce the Scopus and Web of Science exports to the fields that may be shared.

The exports themselves contain abstracts and are licensed, so they are not in
this repository. Put your own exports in data/raw/licensed/ to repeat this step:
  scopus_2026-12-23.csv  (Scopus, CSV, with abstracts)
  wos_2026-12-23.xls     (Web of Science Core Collection, Excel, full record)
The output keeps bibliographic fields and whether the record passes the term filter.
Needs the package xlrd.
"""
import csv, re
import xlrd
from common import DATA, passes_filter, write_csv

L = DATA / "raw" / "licensed"
clean = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", str(s))).strip()
HEAD = ["source_id", "title", "year", "venue", "doi", "type", "passes_filter"]

with open(L / "scopus_2026-12-23.csv", encoding="utf-8-sig", newline="") as f:
    rows = [[r["EID"], clean(r["Title"]), r["Year"], clean(r["Source title"]), r["DOI"].strip(),
             r["Document Type"], int(passes_filter(clean(r["Title"]) + " " + clean(r["Abstract"])))]
            for r in csv.DictReader(f)]
write_csv(DATA / "raw" / "scopus_2026-12-23_fields.csv", HEAD, rows)
print("Scopus:", len(rows))

sheet = xlrd.open_workbook(L / "wos_2026-12-23.xls").sheet_by_index(0)
names = sheet.row_values(0)
rows = []
for i in range(1, sheet.nrows):
    r = dict(zip(names, sheet.row_values(i)))
    title = clean(r["Article Title"])
    rows.append([r["UT (Unique WOS ID)"], title, int(r["Publication Year"]), clean(r["Source Title"]),
                 r["DOI"].strip(), r["Document Type"], int(passes_filter(title + " " + clean(r["Abstract"])))])
write_csv(DATA / "raw" / "wos_2026-12-23_fields.csv", HEAD, rows)
print("Web of Science:", len(rows))
