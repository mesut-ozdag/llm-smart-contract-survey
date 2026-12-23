"""Agreement between two independent human coders, before resolution (Table 3)."""
from common import DATA, RESULTS, read_csv, write_csv

C = DATA / "coding"
p1 = {r["key"]: r for r in read_csv(C / "pass1.csv")}
p2 = {r["key"]: r for r in read_csv(C / "pass2.csv")}
assert p1.keys() == p2.keys()
KEYS = list(p1)
assert len(KEYS) == 81
fields = ['roles','adaptation','evidence','incidents','contamination','cost']
expected_changes = {(k, f) for k in KEYS for f in fields if p1[k][f]!=p2[k][f]}
resolutions = read_csv(C / 'resolutions.csv')
assert len(resolutions)==len(expected_changes)
for row in resolutions:
    k, f = row['key'], row['field']
    assert row['pass1']==p1[k][f] and row['pass2']==p2[k][f]
    expected_changes.remove((k,f))
assert not expected_changes


def kappa(x, y, weighted=False):
    """Cohen's kappa; weighted=True uses quadratic weights."""
    cats, n = sorted(set(x) | set(y)), len(x)
    w = (lambda a, b: (int(a) - int(b)) ** 2) if weighted else (lambda a, b: a != b)
    observed = sum(w(a, b) for a, b in zip(x, y)) / n
    expected = sum(w(a, b) * x.count(a) * y.count(b) for a in cats for b in cats) / n ** 2
    return 1 - observed / expected


rows = []


def report(name, x, y, ordered=False):
    same = sum(a == b for a, b in zip(x, y))
    row = [name, f"{same}/{len(x)}", f"{100 * same / len(x):.0f}%", f"{kappa(x, y):.2f}",
           f"{kappa(x, y, True):.2f}" if ordered else ""]
    rows.append(row)
    print("{:24s}{:>8s}{:>6s}{:>7s}{:>7s}".format(*row))


column = lambda p, f: [p[k][f] for k in KEYS]
report("evidence", column(p1, "evidence"), column(p2, "evidence"), True)
report("evidence: E0 or any", *[[str(int(v != "0")) for v in column(p, "evidence")] for p in (p1, p2)])
report("incidents", column(p1, "incidents"), column(p2, "incidents"))
report("contamination", column(p1, "contamination"), column(p2, "contamination"), True)
report("cost", column(p1, "cost"), column(p2, "cost"))
for field, codes in (("roles", "GTCSEU"), ("adaptation", "PRFA")):
    for c in codes:
        report(f"{field}: {c}", *[[str(int(c in v)) for v in column(p, field)] for p in (p1, p2)])
write_csv(RESULTS / "agreement.csv", ["field", "agree", "percent", "kappa", "weighted_kappa"], rows)
