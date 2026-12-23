"""Merge the result sets, apply the term filter, and score each record.

Records are the same work if they share a normalized title, an arXiv identifier,
or a DOI. The position of a record in the output is its id in all later files.
"""
import json, re
from collections import Counter
from common import (BLOCKCHAIN, CONTRACT, DATA, MERGED, MODEL, TASK, norm, passes_filter,
                    read_csv, read_gz)

records, index = [], {}


def abstract(inverted):
    if not inverted:
        return ""
    words = {i: w for w, places in inverted.items() for i in places}
    return " ".join(words[i] for i in sorted(words))


def add(source, title, text, arxiv, doi, venue, year, kind):
    keys = [("title", norm(title))]
    if arxiv:
        keys.append(("arxiv", arxiv))
    if doi:
        keys.append(("doi", doi.lower()))
    hit = next((index[k] for k in keys if k in index), None)
    if hit is None:
        hit = len(records)
        records.append({"title": title, "abs": text, "ax": arxiv, "venue": venue,
                        "year": year, "first_year": year, "type": kind, "src": [], "dois": []})
    r = records[hit]
    if source not in r["src"]:
        r["src"].append(source)
    r["first_year"] = min(r["first_year"], year)
    if len(text) > len(r["abs"]):
        r["abs"] = text
    if arxiv:
        r["ax"] = arxiv
    if doi and doi not in r["dois"]:
        r["dois"].append(doi)
    if venue and "arxiv" not in venue.lower():
        r["venue"] = venue
    for k in keys:
        index[k] = hit


ax = read_gz(DATA / "raw" / "arxiv_2026-12-22.json.gz")
oa = read_gz(DATA / "raw" / "openalex_2026-12-22.json.gz")

for a in ax:
    add("arXiv", a["title"], a["abs"], a["id"], a["doi"], a["jr"], a["date"][:4], "preprint")

for o in oa:
    if not o["title"] or o.get("is_retracted"):
        continue
    doi = (o["doi"] or "").replace("https://doi.org/", "")
    m = re.search(r"arxiv\.(\d{4}\.\d{4,5})", doi)
    arxiv = m.group(1) if m else ""
    for loc in o.get("locations") or []:
        n = re.search(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", loc.get("landing_page_url") or "")
        if n:
            arxiv = arxiv or n.group(1)
    venue = ((o.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    add("OpenAlex", re.sub(r"<[^>]+>", "", o["title"]), abstract(o["abstract_inverted_index"]),
        arxiv, "" if m else doi, venue, str(o["publication_year"]), o["type"])

for r in records:
    title, text = r["title"], r["title"] + " " + r["abs"]
    # Score used to order the records for screening (maximum 13).
    r["score"] = ((3 if CONTRACT.search(title) else 1 if BLOCKCHAIN.search(title) else 0)
                  + (2 if MODEL.search(title) else 0)
                  + min(len(CONTRACT.findall(text)), 4) + min(len(MODEL.findall(text)), 4))
    r["ok"], r["round"] = passes_filter(text), 1

# Second round, one day later: Scopus, Web of Science, and the IEEE and ACM records of Crossref.
# These records either join an existing one or are added at the end, so the ids of round 1 stay the same.
extra = [("Scopus", r) for r in read_csv(DATA / "raw" / "scopus_2026-12-23_fields.csv")]
extra += [("Web of Science", r) for r in read_csv(DATA / "raw" / "wos_2026-12-23_fields.csv")]
# Crossref is used to find what the other sources missed, so its filter is wider:
# a blockchain term can replace the contract term, and "multi-agent" can replace the model term.
for r in read_gz(DATA / "raw" / "crossref_2026-12-23.json.gz"):
    text = r["title"] + " " + r["abs"]
    wide = BLOCKCHAIN.search(text) and (MODEL.search(text) or re.search(r"multi\W*agent", text, re.I)) and TASK.search(text)
    extra.append(("Crossref", {**r, "passes_filter": str(int(bool(wide)))}))
n_volumes = sum(r["type"] == "Conference review" for _, r in extra)
best, n1 = {}, len(records)
for source, r in extra:
    if r["type"] == "Conference review":   # Scopus entry for a whole proceedings volume, not a paper
        continue
    ok = r["passes_filter"] == "1"
    before = len(records)
    add(source, r["title"], "", "", r["doi"], "", r["year"], r["type"].lower())
    hit = index[("title", norm(r["title"]))]
    new = records[hit]
    if hit == before:
        new.update(score=0, ok=ok, round=2)
    elif ok and not new["ok"]:             # an abstract that was missing in round 1
        new.update(ok=True, round=2)
    # Bibliographic data: Scopus first, then Web of Science, then Crossref, then OpenAlex and arXiv.
    if hit not in best:
        best[hit] = source
        new.update(pub_title=r["title"], venue=r["venue"], year=r["year"])
        if r["doi"]:
            new["dois"] = [r["doi"]] + [d for d in new["dois"] if d.lower() != r["doi"].lower()]
        if source != "Crossref":
            new["type"] = r["type"].lower()

MERGED.parent.mkdir(exist_ok=True)
MERGED.write_text(json.dumps(records), encoding="utf-8")
total = len(ax) + len(oa) + len(extra)
count = Counter(s for s, _ in extra)
print(f"records {total} (arXiv {len(ax)}, OpenAlex {len(oa)}, Scopus {count['Scopus']}, "
      f"Web of Science {count['Web of Science']}, Crossref {count['Crossref']})")
print(f"proceedings volumes {n_volumes}, unique {len(records)}, merged {total - n_volumes - len(records)}, "
      f"pass term filter {sum(r['ok'] for r in records)}")
late = [i for i, r in enumerate(records) if r["ok"] and r["round"] == 2]
print("new in round 2:", len(records) - n1, "| pass the filter for the first time in round 2:", len(late),
      "| of these already known without abstract:", sum(i < n1 for i in late))
