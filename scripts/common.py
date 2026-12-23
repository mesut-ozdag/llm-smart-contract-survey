"""Paths and small helpers shared by all scripts."""
import csv, gzip, json, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, RESULTS = ROOT / "data", ROOT / "results"
MERGED = RESULTS / "merged_records.json"

STAGES = ["Development", "Auditing", "Verification", "Repair", "Dynamic analysis",
          "Exploit synthesis", "Attack and incident analytics"]


def norm(title):
    """Title key: no markup, no accents, only lower-case letters and digits."""
    text = unicodedata.normalize("NFKD", re.sub(r"<[^>]+>", "", title or "")).lower()
    return re.sub(r"[^a-z0-9]", "", text)


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        out = csv.writer(f)
        out.writerow(header)
        out.writerows(rows)


def read_gz(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


# Term filter: contract term AND model term AND task term in title or abstract.
CONTRACT = re.compile(r"smart[- ]contracts?|solidity|\bdefi\b|decentrali[sz]ed finance|\bevm\b|chaincode", re.I)
BLOCKCHAIN = re.compile(r"smart[- ]contracts?|solidity|\bdefi\b|decentrali[sz]ed finance|\bevm\b|on-chain|blockchain|ethereum", re.I)
MODEL = re.compile(r"language models?|\bLLMs?\b|\bGPT|chatgpt|generative ai|LLM-|code ?llama|\bcodex\b|llama|agentic|AI agents?|BERT", re.I)
TASK = re.compile(r"secur|vulnerab|attack|exploit|audit|fuzz|bug|verif|repair|patch|decompil|generat|invariant|fraud|scam|phish|malicious|manipulat|forensic|translat|compil|bytecode|anomal|detect|gas|test", re.I)


def passes_filter(text):
    return bool(CONTRACT.search(text) and MODEL.search(text) and TASK.search(text))
