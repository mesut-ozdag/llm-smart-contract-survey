"""Apply the screening decisions and assign each included study to a stage.

Order of the rules for a record:
 1. matches the earlier corpus                      -> included
 2. fails the term filter of 02_merge.py            -> excluded
 3. manual decision "duplicate"                     -> excluded
 4. record type or venue marks a deposit or thesis  -> excluded
 5. manual decision from the reading of titles
 6. no manual decision: included if score >= 10, otherwise off topic
Later manual steps (abstracts, corrections, second look) override rules 1 to 6.
All manual decisions are listed in data/screening/manual_decisions.csv.
"""
import json, re
from collections import Counter
from common import DATA, MERGED, RESULTS, STAGES, norm, read_csv, write_csv

S = DATA / "screening"
records = json.loads(MERGED.read_text(encoding="utf-8"))
corpus = read_csv(S / "earlier_corpus.csv")
corpus_ids, corpus_titles = {c["arxiv"] for c in corpus}, {norm(c["title"]) for c in corpus}

titles, later, stage_fixed = {}, {}, {}
for d in read_csv(S / "manual_decisions.csv"):
    i = int(d["id"])
    if d["step"].startswith("1"):
        titles.setdefault(i, d["decision"])
    else:
        later[i] = d["decision"]
    if d["stage"]:
        stage_fixed[i] = d["stage"]
stage_fixed.update({int(d["id"]): d["stage"] for d in read_csv(S / "stage_corrections.csv")})

DEPOSIT_TYPE = {"dataset", "software", "dissertation", "book", "paratext",
                "supplementary-materials", "peer-review", "report", "other"}
DEPOSIT_VENUE = re.compile(
    r"zenodo|figshare|ssrn|dataport|code ocean|sciencedb|research square|techrxiv|preprints\.org|DR-NTU"
    r"|reposi|institution|research repository|vtechworks|cinca|osf|engineering archive|uwspace"
    r"|university of|université|ulisboa|icpsr|academic society", re.I)


def decide(i, r):
    if i in later:
        return later[i]
    if norm(r["title"]) in corpus_titles or r["ax"] in corpus_ids:
        return "include"
    if not r["ok"]:
        return "terms"
    manual = titles.get(i)
    if manual == "duplicate":
        return manual
    if r["type"] in DEPOSIT_TYPE or (DEPOSIT_VENUE.search(r["venue"] or "") and not r["ax"]):
        return "deposit"
    if manual:
        return manual
    if r["round"] == 2:
        raise SystemExit(f"record {i} came in round 2 and needs a manual decision: {r['title']}")
    return "include" if r["score"] >= 10 else "off_topic"


# First pattern that matches the title decides; otherwise the most frequent one in the abstract.
PATTERNS = [
    ("Attack and incident analytics", r"ponzi|phish|scam|rug.?pull|honeypot|fraud|launder|forensic|post-?incident|transaction (intent|explan|fault|semantic)|root cause analysis of|anomal|malicious|attack trace|postmortem|incident|price manipulation|money"),
    ("Exploit synthesis", r"exploit|proof-of-concept|\bpoc\b|attack synth|attack path|EVMbench"),
    ("Repair", r"repair|patch|fix(ing|er)?\b|remediat|mitigat"),
    ("Dynamic analysis", r"fuzz|test (gen|case|ampl|scen)|unit test|mutation test|mutant|differential test|testing"),
    ("Verification", r"formal|specification|invariant|propert(y|ies)|theorem|symbolic|prover|verif(y|ication) (of|with)"),
    ("Development", r"generat(ion|ing|e)\b.{0,40}(contract|code|solidity)|contract.{0,30}generation|code gen|translat|decompil|migrat|gas|comment|summar|development|completion|upgrad|copilot|convert|synthesis|clone|optimi[sz]"),
    ("Auditing", r"vulnerab|audit|detect|defect|bug|flaw|smell|secur|misuse|inconsisten|violation"),
]


def stage(i, r):
    if i in stage_fixed:
        return stage_fixed[i]
    t = r["title"]
    s = next((n for n, p in PATTERNS if re.search(p, t, re.I)), None)
    if s == "Exploit synthesis" and re.search(r"detect|classif|audit", t, re.I) \
            and not re.search(r"synth|generat|agent", t, re.I):
        s = "Auditing"
    if s is None:
        n, hits = Counter({n: len(re.findall(p, r["abs"], re.I)) for n, p in PATTERNS}).most_common(1)[0]
        s = n if hits else "Auditing"
    return s


LABEL = {"include": "included", "terms": "excluded: term filter", "off_topic": "excluded: off topic",
         "deposit": "excluded: deposit, thesis, or data set", "encoder_only": "excluded: encoder only or no LLM",
         "secondary": "excluded: secondary study", "duplicate": "excluded: other version of an included study"}
decision = [decide(i, r) for i, r in enumerate(records)]

# A preprint and its published version that did not merge in step 2: the published data go to the included record.
for v in read_csv(S / "versions.csv"):
    old, new = records[int(v["same_as"])], records[int(v["id"])]
    old["src"] += [x for x in new["src"] if x not in old["src"]]
    old["first_year"] = min(old["first_year"], new["first_year"])
    if "pub_title" in old:                 # already described by Scopus or Web of Science
        old["dois"] += [d for d in new["dois"] if d not in old["dois"]]
        continue
    old["dois"] = new["dois"] + [d for d in old["dois"] if d not in new["dois"]]
    old.update(pub_title=new.get("pub_title", new["title"]), venue=new["venue"], year=new["year"])

ORDER = ["Scopus", "Web of Science", "Crossref", "OpenAlex", "arXiv"]
rows = []
for i, (r, d) in enumerate(zip(records, decision)):
    s = stage(i, r) if d == "include" else ""
    found = "; ".join(x for x in ORDER if x in r["src"])
    first = min(r["first_year"], "2026")   # volumes dated 2027 were already online at the search date
    rows.append([i, r.get("pub_title", r["title"]), first, r["year"], r["venue"] or "", "; ".join(r["dois"]),
                 r["ax"] or "", found, LABEL[d], s])
for n, h in enumerate(read_csv(S / "added_by_hand.csv"), 1):
    rows.append([f"H{n}", h["title"], h["year"], h["year"], "", "", h["arxiv"], "earlier corpus, by hand", "included", h["stage"]])
included = [r for r in rows if r[8] == "included"]

head = ["id", "title", "first_year", "year", "venue", "doi", "arxiv", "found_in", "decision", "stage"]
write_csv(RESULTS / "screening_log.csv", head, rows)
write_csv(RESULTS / "included_studies.csv", head[:8] + ["stage"], [r[:8] + r[9:] for r in included])

print("decisions:", dict(Counter(LABEL[d] for d in decision)))
print("primary studies:", len(included))
years = sorted({r[2] for r in included})
print("years:", {y: sum(r[2] == y for r in included) for y in years})
for s in STAGES:
    print(f"  {s:30s}", {y: sum(r[2] == y and r[9] == s for r in included) for y in years},
          sum(r[9] == s for r in included))
in_index = lambda r: "Scopus" in r[7] or "Web of Science" in r[7]
print("retrieved by Scopus or Web of Science:", sum(map(in_index, included)),
      "| in Scopus:", sum("Scopus" in r[7] for r in included), "| in Web of Science:", sum("Web of" in r[7] for r in included))
print("only in Scopus or Web of Science:", sum(in_index(r) and all(name not in r[7] for name in ("OpenAlex", "arXiv", "Crossref")) for r in included),
      "| only in Crossref:", sum(r[7] == "Crossref" for r in included),
      "| only in OpenAlex or arXiv:", sum(r[7] in ("OpenAlex", "arXiv", "OpenAlex; arXiv") for r in included),
      "| only in arXiv:", sum(r[7] == "arXiv" for r in included))
print("arXiv version and indexed:", sum(bool(r[6]) and in_index(r) for r in included))
for s in STAGES:
    k = [r for r in included if r[9] == s]
    print(f"  {s:30s} indexed {sum(map(in_index, k))} of {len(k)}")
