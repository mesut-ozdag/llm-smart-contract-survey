"""Download the arXiv PDFs of the included studies and convert them to text.

Needs the program pdftotext (Poppler). The texts are not part of this
repository, because their copyright belongs to the authors or publishers.
Usage: python tools/fetch_fulltext.py [number of papers]
"""
import subprocess, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from common import ROOT, RESULTS, read_csv

out = ROOT / "fulltext"
out.mkdir(exist_ok=True)
ids = [r["arxiv"] for r in read_csv(RESULTS / "included_studies.csv") if r["arxiv"]]
for a in ids[:int(sys.argv[1])] if len(sys.argv) > 1 else ids:
    pdf, txt = out / f"{a}.pdf", out / f"{a}.txt"
    if txt.exists():
        continue
    try:
        req = urllib.request.Request(f"https://export.arxiv.org/pdf/{a}", headers={"User-Agent": "survey-search/1.0"})
        pdf.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        subprocess.run(["pdftotext", str(pdf), str(txt)], check=True)
        print("ok", a)
    except Exception as err:
        print("failed", a, err)
    time.sleep(3)
