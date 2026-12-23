"""Check the coverage of IEEE and ACM publications with Crossref.

IEEE Xplore and the ACM Digital Library have no open search interface, but both
publishers deposit their metadata in Crossref. The script takes the 100 most
relevant records of each query and keeps those with a contract term in the title.
Missing abstracts are looked up in OpenAlex by DOI. Needs network access.
"""
import gzip, html, json, re, time, urllib.parse, urllib.request
from datetime import date
from common import BLOCKCHAIN, CONTRACT, DATA

QUERIES = ["smart contract large language model", "smart contract LLM vulnerability detection",
           "solidity code generation language model", "smart contract GPT ChatGPT",
           "DeFi LLM attack detection", "smart contract fuzzing LLM", "smart contract repair LLM agent",
           "blockchain large language model security", "ethereum bytecode language model",
           "smart contract auditing agents"]
MEMBERS = {"263": "IEEE", "320": "ACM"}


def get(url):
    for wait in [6] * 15 + [0]:
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "survey-search/1.0"})
            return json.loads(urllib.request.urlopen(request, timeout=40).read())
        except Exception as err:
            last = err
            time.sleep(wait)
    raise last


found = {}
for member, publisher in MEMBERS.items():
    for q in QUERIES:
        url = "https://api.crossref.org/works?" + urllib.parse.urlencode({
            "query.bibliographic": q, "filter": f"member:{member},from-pub-date:2022-11-01", "rows": 100,
            "select": "DOI,title,type,abstract,published,container-title"})
        for r in get(url)["message"]["items"]:
            title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape((r.get("title") or [""])[0]))).strip()
            if CONTRACT.search(title) or BLOCKCHAIN.search(title):
                found[r["DOI"].lower()] = {
                    "doi": r["DOI"].lower(), "title": title, "publisher": publisher, "type": r["type"],
                    "year": str(r["published"]["date-parts"][0][0]), "venue": html.unescape((r.get("container-title") or [""])[0]),
                    "abs": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.get("abstract", ""))).strip()}
        print(publisher, q, len(found), flush=True)
        time.sleep(2)

need = [d for d, r in found.items() if not r["abs"]]
for i in range(0, len(need), 50):
    url = ("https://api.openalex.org/works?per-page=50&select=doi,abstract_inverted_index&filter=doi:"
           + urllib.parse.quote("|".join(need[i:i + 50]), safe="|/"))
    for w in get(url)["results"]:
        words = {p: t for t, places in (w["abstract_inverted_index"] or {}).items() for p in places}
        key = w["doi"].replace("https://doi.org/", "").lower()
        if key in found:
            found[key]["abs"] = " ".join(words[p] for p in sorted(words))

out = DATA / "raw" / "new" / f"crossref_{date.today()}.json.gz"
out.parent.mkdir(parents=True, exist_ok=True)
with gzip.open(out, "wt", encoding="utf-8") as f:
    json.dump(sorted(found.values(), key=lambda r: r["doi"]), f)
print("crossref:", len(found), "records ->", out)
