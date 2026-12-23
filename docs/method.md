# Method notes

## Merging

OpenAlex and arXiv were searched first (round 1). Scopus, Web of Science, and Crossref were added one day later (round 2). Two records are the same work if they share a normalized title, an arXiv identifier, or a DOI. Published versions with another title are linked in `data/screening/versions.csv`. Bibliographic data come from Scopus, then Web of Science, then Crossref, then OpenAlex and arXiv. Scopus entries for whole proceedings volumes (type "Conference review") are dropped. The position of a record in the merged list is its id in all later files.

## Term filter

A record passes if title or abstract contains a contract term, a model term, and a task term. The patterns are in `scripts/common.py`. For Crossref records the filter is wider: a blockchain term can replace the contract term, and "multi-agent" can replace the model term.

## Screening

Records that pass the filter get a score between 2 and 13 that counts contract and model terms in title and abstract. It only orders the reading.

1. Records that match the earlier corpus of 117 papers are included. Three of the 114 matches were removed later, as secondary studies.
2. Deposits, theses, and data sets are excluded by record type and venue name.
3. Titles are read. Records with a score of 10 or more are included unless the title speaks against it. Records below 10 are excluded unless the title is relevant.
4. Abstracts are consulted where the title does not decide.
5. A second look at the titles excluded as off topic recovered 14 studies.

6. Records that passed the filter for the first time in round 2 were all decided by hand, from the abstract where one was available. The abstracts of Scopus and Web of Science were also used to recheck exclusions of round 1, which recovered nine studies and exposed one duplicate.

Steps 1 to 5 concern round 1. Every manual decision, with its step, is in `data/screening/manual_decisions.csv`.

| Decision | Meaning |
|---|---|
| `include` | Primary study |
| `off_topic` | LLM and contract are unrelated, or not a security or engineering task |
| `encoder_only` | Only a BERT-type encoder used for features, or no LLM |
| `secondary` | Survey or review |
| `duplicate` | Other version of an included study |
| `deposit` | Thesis, data deposit, or unreviewed deposit outside arXiv |
| `check_abstract` | Undecided after the title, settled in step 2 |

## Citation tracking on 23 December 2026

Backward snowballing followed each matched work's OpenAlex `referenced_works`. Forward snowballing retrieved works with the `cites` filter. Records were matched by OpenAlex ID, DOI, arXiv identifier or normalized title with version links retained. Linked versions can supply distinct citation edges for one study. The map counts the study once. The first iteration included 421 linked studies with 428 work identifiers. Fifteen initial studies could not be linked. Of the 421 linked studies, 406 had non-empty reference lists.

| Iteration | Matched studies | Backward IDs | Backward metadata | Forward records | Overlap | Distinct | New to tracking | Reviewed | Included |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 421 | 5,274 | 5,151 | 2,164 | 340 | 6,975 | 6,975 | 48 | 12 |
| 2 | 12 | 314 | 306 | 34 | 3 | 337 | 115 | 0 | 0 |

Iteration 2 began with S01 through S12. Of the 337 distinct records, 222 had been retrieved in iteration 1. Both directions were searched. No further record reached substantive screening. Incompleteness of the graph, missing abstracts, the date boundary and the term filter all limit coverage.

| Sequential filter | Iteration 1 | Iteration 2 |
|---|---:|---:|
| Prior search or known seed | 614 | 1 |
| Missing date or outside 1 November 2022 to 23 December 2026 inclusive | 2,224 | 41 |
| Type or retraction | 93 | 4 |
| Standard contract, model and task filter failed | 3,996 | 69 |
| Assessed by title and available abstract | 48 | 0 |

Types considered were article, conference paper, book chapter, preprint and review. Secondary studies were excluded at review. The regular expressions in common.py were applied to the title and available abstract. Of 4,113 records reaching the term filter, 498 had no abstract. The author manually verified the 48 eligibility decisions against the original criteria, confirming 12 inclusions and 36 exclusions. The author also verified the 12 stage assignments. This was a single-author verification step. The two independent coders assessed the 81 systems separately. Section 3 of the article describes the tools and their roles. The inclusion criterion allows evaluations of an LLM baseline. S03 compares against GPTScan. S09 spans three tasks and is assigned once to auditing. The new studies comprise five development, four auditing, two exploit synthesis and one incident analytics study. One was found only backward, eight only forward and three in both directions.

### Reading the archived files

- `seeds.csv` lists each linkage and retains unlinked studies with empty identifiers. Follow an identifier W... at https://openalex.org/W... .
- `edges.csv` stores one row per seed and linked work per direction. For backward rows the seed cites the related work. For forward rows the related work cites the seed. Missing backward metadata are flagged and excluded from record counts.
- `candidates.csv` records each work at first retrieval. An occurrence in both directions is counted once. Title, date, DOI, type and abstract availability accompany the three term flags. The original abstracts are not redistributed here.
- `reviews.csv` records the rationale and author verification status for each of the 48 decisions. `additions.csv` supplies the 12 rows appended to the initial map. S01–S12 correspond to BibTeX keys trace01–trace12.
- `screening_log.csv` preserves the 2,245 database decisions plus H1–H3. The file `included_studies.csv` combines this initial selection with the 12 additions.
- `03b_snowball.py` validates counts and replays the archived decisions offline. It does not rerun the live API search, infer prior version matches, recreate missing abstracts or automate expert validation.

## Years

`first_year` is the year of the earliest record found and is used in Figure 3. `year` belongs to the record used for citation. Volumes dated 2027 that were online at the search date count as 2026 in `first_year`.

## Stages

Title patterns assign each included study to one of seven stages. Without a match in the title, the most frequent pattern in the abstract decides. Corrections made by hand are in `data/screening/stage_corrections.csv`.

## Coding

The 81 systems are a purposive selection of papers that introduce a system and have an open full text. The fields are defined in `data/coding/codebook.csv`.

| Column | Values |
|---|---|
| `roles` | G generator, T translator, C classifier, S synthesizer, E explainer, U tool user |
| `adaptation` | P prompting only, R retrieval, F fine-tuning, A agentic |
| `evidence` | 0 to 4, for the classes E0 to E4 |
| `incidents` | 1 if evaluated on real attacks, CVEs, or audit findings |
| `contamination` | 0 none found, 1 partial, 2 controlled |
| `cost` | 1 if money or tokens are reported |

Two human coders independently assessed all 81 systems using the same codebook. Neither saw the other's decisions before coding was complete. File names and fields labelled `pass1` and `pass2` denote Coder 1 and Coder 2. They preserve the original data structure. Cohen's kappa uses the two pre-reconciliation code sets. Evidence and contamination also have quadratically weighted kappa. Each role and adaptation category is treated as binary.

The 84 disagreements across six fields are recorded in `resolutions.csv`. Resolution used the source passages for evidence, incidents, contamination and cost, and the system descriptions for roles and adaptation. Four of eight evidence disagreements retained Coder 1's assessment and four retained Coder 2's. The independent coding procedure applies to the original 81 systems only. The 12 studies found by citation tracking did not receive system-level codes.

`tools/make_coding_forms.py` writes blank forms for human coders.
