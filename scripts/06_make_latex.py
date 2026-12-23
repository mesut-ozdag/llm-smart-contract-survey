r"""Write the coding table and the two data figures of the article as LaTeX (TikZ).

The files use macros defined in the preamble of the article (\rG, \ev, \full, ...).
"""
import importlib
from collections import Counter
from common import RESULTS, STAGES, read_csv

final_codes = importlib.import_module("05_summarize").final_codes
OUT = RESULTS / "latex"
OUT.mkdir(parents=True, exist_ok=True)
rows = final_codes()

# Table: coding of all systems
MARK = {"2": r"\full", "1": r"\half", "0": r"\none"}
YES = {"1": r"\yes", "0": r"\no"}
CAPTION = (r"""\caption{Coding of the 81 systems, ordered by stage and evidence class. \textbf{Roles}: \rG~generator, \rT~translator, \rC~classifier, \rS~synthesizer, \rE~explainer, \rU~tool user. \textbf{Adapt.}: P~prompting, R~retrieval, F~fine-tuning or other training, A~agentic. \textbf{Evid.}: strongest check that can reject the reported output (Table~\ref{tab:evidence}). \textbf{Incid.}: evaluated on real incidents, CVEs, or professional audit findings. \textbf{Contam.}: \full~controlled in the experiment, \half~discussed or partly handled, \none~no treatment found. \textbf{Cost}: monetary or token cost of LLM use reported. $^\dagger$Compiler and security checks act as training rewards only}""")


def line(r):
    name = r"\citet{%s}" % r["key"] if r["system"].endswith("et al.") else r"%s \citep{%s}" % (r["system"], r["key"])
    dagger = r"$^\dagger$" if r["key"] == "smartcoder" else ""
    return " & ".join([name, "".join(r"\r" + c for c in r["roles"]), r["adaptation"],
                       r"\ev{%s}" % r["evidence"] + dagger, YES[r["incidents"]],
                       MARK[r["contamination"]], YES[r["cost"]]]) + r"\\"


body = []
for s in STAGES:
    sel = sorted((r for r in rows if r["stage"] == s), key=lambda r: (r["evidence"], r["system"].lower()))
    body.append(r"\multicolumn{7}{l}{\emph{%s (%d)}}\\*[1pt]" % (s, len(sel)))
    body += [line(r) for r in sel] + [r"\addlinespace[2pt]"]
head = r"System & Roles & Adapt. & Evid. & Incid. & Contam. & Cost\\"
table = [r"\begin{longtable}{@{}L{57mm}lccccc@{}}", CAPTION + r"\label{tab:coding}\\",
         r"\toprule", head, r"\midrule", r"\endfirsthead",
         r"\multicolumn{7}{@{}l}{\small Table~\ref{tab:coding} (continued)}\\",
         r"\toprule", head, r"\midrule", r"\endhead", r"\midrule", r"\endfoot",
         r"\bottomrule", r"\endlastfoot", *body[:-1], r"\end{longtable}"]
(OUT / "coding_table.tex").write_text("\n".join(table) + "\n", encoding="utf-8")

# Figure: stage by evidence matrix
t = [r"\begin{tikzpicture}[x=13mm,y=6.2mm,every node/.style={font=\small}]"]
for i, n in enumerate(["model", "static", "formal", "execution", "economic"]):
    t.append(r"\node[align=center,font=\footnotesize] at (%d,1.05) {E%d\\%s};" % (i, i, n))
t.append(r"\node[font=\footnotesize] at (5.05,1.05) {Total};")
for i, s in enumerate(STAGES):
    n = Counter(r["evidence"] for r in rows if r["stage"] == s)
    total = sum(n.values())
    t.append(r"\node[anchor=east] at (-.6,%d) {%s};" % (-i, s))
    for e in range(5):
        v = n[str(e)]
        shade = min(100, 8 + round(100 * v / total)) if v else 0
        color = ",text=white" if shade > 60 else "" if v else ",text=black!35"
        t.append(r"\node[minimum width=12.4mm,minimum height=5.6mm,inner sep=0pt,fill=heat!%d%s] at (%d,%d) {%d};"
                 % (shade, color, e, -i, v))
    t.append(r"\node at (5.05,%d) {%d};" % (-i, total))
n = Counter(r["evidence"] for r in rows)
t.append(r"\draw[black!40] (-3.9,-6.5)--(5.4,-6.5);\node[anchor=east] at (-.6,-7) {All systems};")
t += [r"\node at (%d,-7) {%d};" % (e, n[str(e)]) for e in range(5)]
t += [r"\node at (5.05,-7) {%d};" % len(rows), r"\end{tikzpicture}"]
(OUT / "fig_matrix.tex").write_text("\n".join(t) + "\n", encoding="utf-8")

# Figure: primary studies by stage and year
n = Counter((r["stage"], r["first_year"]) for r in read_csv(RESULTS / "included_studies.csv"))
order = sorted(STAGES, key=lambda s: -sum(v for (a, _), v in n.items() if a == s))
tint = {"2023": "!25", "2024": "!48", "2025": "!72", "2026": ""}
t = [r"\begin{tikzpicture}[x=.345mm,y=6mm,every node/.style={font=\small}]"]
for j, s in enumerate(order):
    x = 0
    t.append(r"\node[anchor=east] at (-2,%d) {%s};" % (-j, s))
    for y, c in tint.items():
        v = n[(s, y)]
        if not v:
            continue
        t.append(r"\fill[heat%s] (%g,%g) rectangle (%g,%g);" % (c, x + .3, -j - .33, x + v - .3 if v > 1 else x + v, -j + .33))
        if v >= 8:
            t.append(r"\node[font=\scriptsize,text=%s] at (%g,%d) {%d};" % ("white" if y >= "2025" else "black", x + v / 2, -j, v))
        x += v
    t.append(r"\node[anchor=west] at (%g,%d) {%d};" % (x + 1, -j, x))
for q, (y, c) in enumerate(tint.items()):
    t.append(r"\fill[heat%s] (%d,.75) rectangle +(6,.4);\node[anchor=west,font=\footnotesize] at (%d,.95) {%s};" % (c, q * 32, q * 32 + 7, y))
t.append(r"\end{tikzpicture}")
(OUT / "fig_years.tex").write_text("\n".join(t) + "\n", encoding="utf-8")
print("written to", OUT.relative_to(RESULTS.parent))
