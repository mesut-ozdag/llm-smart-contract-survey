"""Resolve the coding and compute the counts reported in the evidence synthesis."""
from collections import Counter
from common import DATA, RESULTS, STAGES, read_csv, write_csv

C = DATA / "coding"
FIELDS = ["roles", "adaptation", "evidence", "incidents", "contamination", "cost"]


def final_codes():
    """Coder 1 assessments, with every resolved disagreement applied."""
    systems = read_csv(C / "systems.csv")
    codes = {r["key"]: r for r in read_csv(C / "pass1.csv")}
    for r in read_csv(C / "resolutions.csv"):
        assert codes[r["key"]][r["field"]] == r["pass1"]
        codes[r["key"]][r["field"]] = r["final"]
    return [{**s, **codes[s["key"]]} for s in systems]


if __name__ == "__main__":
    rows = final_codes()
    write_csv(RESULTS / "final_codes.csv", ["key", "system", "stage"] + FIELDS,
              [[r[f] for f in ["key", "system", "stage"] + FIELDS] for r in rows])
    count = lambda sel, f: dict(sorted(Counter(r[f] for r in sel).items()))
    print("systems:", len(rows))
    print(f"{'stage':32s}{'n':>3s}  evidence | contamination | cost | incidents")
    for s in STAGES + ["All"]:
        sel = [r for r in rows if s in (r["stage"], "All")]
        print(f"{s:32s}{len(sel):3d}  {count(sel, 'evidence')} | {count(sel, 'contamination')} | "
              f"{sum(r['cost'] == '1' for r in sel)} | {sum(r['incidents'] == '1' for r in sel)}")
    for field, letters in (("roles", "GTCSEU"), ("adaptation", "PRFA")):
        for c in letters:
            sel = [r for r in rows if c in r[field]]
            print(f"{field} {c}: {len(sel)} systems, evidence {count(sel, 'evidence')}")
    print("incident-based systems, contamination:", count([r for r in rows if r["incidents"] == "1"], "contamination"))
    print("E3 or E4, contamination controlled, cost reported:",
          [r["system"] for r in rows if r["evidence"] >= "3" and r["contamination"] == "2" and r["cost"] == "1"])
    print("explainers with an external check:",
          [r["system"] for r in rows if "E" in r["roles"] and r["evidence"] != "0"])
