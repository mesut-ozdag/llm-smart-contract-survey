"""Print passages of a full text that match a pattern, to check a code or a number.

Usage: python tools/find_passages.py 2507.05558 "knowledge cutoff|contaminat" [max hits]
"""
import re, sys
from pathlib import Path

arxiv, pattern = sys.argv[1:3]
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 5
path = Path(__file__).resolve().parent.parent / "fulltext" / f"{arxiv}.txt"
text = path.read_text(encoding="utf-8", errors="ignore")
# Leave out the reference list.
ends = [m.start() for m in re.finditer(r"\n\s*(References|REFERENCES|Bibliography)\s*\n", text) if m.start() > .3 * len(text)]
text = re.sub(r"\s+", " ", re.sub(r"-\n", "", text[:ends[0]] if ends else text))
hits = list(re.finditer(pattern, text, re.I))
print(f"{arxiv}: {len(hits)} matches")
last, shown = -1000, 0
for m in hits:
    if m.start() - last < 350:
        continue
    last, shown = m.start(), shown + 1
    print("\n-", text[max(0, m.start() - 200):m.end() + 200])
    if shown == limit:
        break
