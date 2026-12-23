"""Query OpenAlex and arXiv and save the raw answers.

The files in data/raw are the snapshot of 22 December 2026 used in the article.
A new run returns different records, so it writes to data/raw/new and leaves
the snapshot untouched. No API key is needed.
"""
import gzip, json, re, time
import urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from common import DATA

CONTRACT = ["smart contract", "smart contracts", "solidity", "DeFi", "decentralized finance"]
MODEL = ["large language model", "large language models", "language model", "language models",
         "LLM", "LLMs", "GPT", "ChatGPT", "generative AI"]
FROM = "2022-11-01"


def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "survey-search/1.0"})
            return urllib.request.urlopen(req, timeout=30).read()
        except Exception as err:
            last = err
            time.sleep(4 + 4 * i)
    raise RuntimeError(f"request failed: {url[:90]} ({last})")


def quoted(terms):
    return "(" + " OR ".join(f'"{t}"' if " " in t else t for t in terms) + ")"


def openalex():
    fields = ("id,doi,title,publication_year,publication_date,type,primary_location,locations,"
              "cited_by_count,abstract_inverted_index,authorships,language,is_retracted")
    query = f"title_and_abstract.search:{quoted(CONTRACT)} AND {quoted(MODEL)},from_publication_date:{FROM}"
    out, page = [], 1
    while True:
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
            {"filter": query, "per-page": 200, "page": page, "select": fields})
        results = json.loads(get(url))["results"]
        out += results
        if len(results) < 200:
            return out
        page += 1


def arxiv():
    def group(terms):
        return "(" + " OR ".join(f'abs:"{t}"' if " " in t else f"abs:{t}" for t in terms) + ")"
    query = (f"{group(CONTRACT)} AND {group(MODEL)} AND "
             f"submittedDate:[{FROM.replace('-', '')}0000 TO {date.today():%Y%m%d}2359]")
    ns = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
    clean = lambda s: re.sub(r"\s+", " ", (s or "").strip())
    out, start = [], 0
    while True:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": query, "start": start, "max_results": 200})
        entries = ET.fromstring(get(url)).findall("a:entry", ns)
        for e in entries:
            text = lambda tag: clean(e.findtext(tag, "", ns))
            out.append({"id": re.sub(r"v\d+$", "", text("a:id").split("/abs/")[-1]),
                        "title": text("a:title"), "abs": text("a:summary"),
                        "date": text("a:published")[:10], "doi": text("x:doi"),
                        "jr": text("x:journal_ref"), "comment": text("x:comment"),
                        "authors": [a.findtext("a:name", "", ns) for a in e.findall("a:author", ns)]})
        if len(entries) < 200:
            return out
        start += 200
        time.sleep(3)


if __name__ == "__main__":
    folder = DATA / "raw" / "new"
    folder.mkdir(parents=True, exist_ok=True)
    for name, run in (("openalex", openalex), ("arxiv", arxiv)):
        records = run()
        path = folder / f"{name}_{date.today()}.json.gz"
        with gzip.open(path, "wt", encoding="utf-8") as f:
            json.dump(records, f)
        print(f"{name}: {len(records)} records -> {path}")
