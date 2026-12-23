# Search queries

Survey: Large Language Models for Smart Contract Security and Analytics

## Status

| Source | Date | Records |
|---|---|---|
| OpenAlex | 22 December 2026 | 1,373 |
| arXiv | 22 December 2026 | 665 |
| Scopus | 23 December 2026 | 690 (query S1) |
| Web of Science Core Collection | 23 December 2026 | 341 (query W1) |
| Crossref, records of IEEE and ACM | 23 December 2026 | 548 |

IEEE Xplore and the ACM Digital Library were not searched through their own interfaces.

## Queries that were run

### OpenAlex (Works API)

Filter:

```
title_and_abstract.search:("smart contract" OR "smart contracts" OR solidity OR DeFi OR "decentralized finance") AND ("large language model" OR "large language models" OR "language model" OR "language models" OR LLM OR LLMs OR GPT OR ChatGPT OR "generative AI"),from_publication_date:2022-11-01
```

### arXiv (export API, abstract field)

```
(abs:"smart contract" OR abs:"smart contracts" OR abs:solidity OR abs:DeFi OR abs:"decentralized finance") AND (abs:"language model" OR abs:"language models" OR abs:LLM OR abs:LLMs OR abs:GPT OR abs:ChatGPT OR abs:"generative AI") AND submittedDate:[202211010000 TO 202612312359]
```

### Scopus (S1, Advanced document search)

```
TITLE-ABS("smart contract" OR "smart contracts" OR solidity OR defi OR "decentralized finance") AND TITLE-ABS("large language model" OR "large language models" OR "language model" OR "language models" OR llm OR llms OR gpt OR chatgpt OR "generative AI") AND PUBYEAR > 2021 AND PUBYEAR < 2028
```

Export: select all, Export, CSV, with Citation information, Abstract and keywords, and DOI ticked.

### Web of Science Core Collection (W1, Advanced Search)

```
(TI=("smart contract" OR "smart contracts" OR solidity OR defi OR "decentralized finance") OR AB=("smart contract" OR "smart contracts" OR solidity OR defi OR "decentralized finance")) AND (TI=("large language model" OR "large language models" OR "language model" OR "language models" OR llm OR llms OR gpt OR chatgpt OR "generative AI") OR AB=("large language model" OR "large language models" OR "language model" OR "language models" OR llm OR llms OR gpt OR chatgpt OR "generative AI")) AND PY=(2022-2027)
```

Export: Export, Excel or Tab delimited file, Record content "Full Record". The limit is 1,000 records per file.

### Crossref (IEEE and ACM)

For each publisher (member 263 for IEEE, 320 for ACM), the 100 most relevant records from November 2022 on were taken for each of ten queries. Records whose title has no contract or blockchain term were dropped. Missing abstracts were looked up in OpenAlex by DOI. The queries are listed in `scripts/01c_search_crossref.py`:

- smart contract large language model
- smart contract LLM vulnerability detection
- solidity code generation language model
- smart contract GPT ChatGPT
- DeFi LLM attack detection
- smart contract fuzzing LLM
- smart contract repair LLM agent
- blockchain large language model security
- ethereum bytecode language model
- smart contract auditing agents

## Notes

Index terms and year limits of Scopus and Web of Science differ from OpenAlex and arXiv. Years up to 2027 are included, because some 2027 issues are already indexed.

## Citation search (23 December 2026)

For each linked study, retrieve OpenAlex work identifiers using title, DOI or arXiv links. For linked versions keep distinct work IDs. Query the OpenAlex works endpoint (https://api.openalex.org/works) using the following filters in batches, retrieving all available pages of citing works.

- Seed references and backward metadata: `filter=ids.openalex:W1|W2|...`. Read `referenced_works` for each seed and resolve the resulting IDs by the same filter.
- Forward citations: `filter=cites:W1|W2|...`. Use the citing record's `referenced_works` to identify the seed or seeds it cites.
- Deduplicate by work ID across directions and iterations. Compare against the initial records, apply date, type and term filters, inspect the survivors, and repeat using the additions. W1 and W2 are placeholders for work IDs from seeds.csv.
- Iteration 1 used 428 OpenAlex work identifiers for 421 studies. Iteration 2 used the 12 additions. The author confirmed all 48 decisions and the 12 stage assignments. The map contains 448 studies. See the method notes and data/snowball for the archived decisions.
