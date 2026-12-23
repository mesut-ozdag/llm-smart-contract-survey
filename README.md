# LLMs for Smart Contract Security and Analytics: A Survey

Online Resource 1 for *Large Language Models for Smart Contract Security and Analytics: A Survey*.

Mesut Ozdag, Karabuk University, Türkiye. Correspondence: mesut.ozdag@karabuk.edu.tr. Target journal: Automated Software Engineering.

The repository contains the search results, every screening decision, independent assessments by two human coders for 81 systems, and the scripts that turn them into the numbers, tables, and data figures of the article.

## Quick start

Python 3.9 or later is needed.

```bash
pip install -r requirements.txt
./run_all.sh
```

This runs offline in a few seconds, from the stored search snapshot, and rewrites the files in `results/`.

## Contents

| Path | Content |
|---|---|
| `docs/search_queries.md` | Queries used for all sources |
| `docs/method.md` | Screening rules, codebook, and how the coding was done |
| `data/raw/` | Search results: OpenAlex (1,373 records) and arXiv (665) of 22 December 2026; Scopus (690), Web of Science (341), and Crossref (548) of 23 December 2026 |
| `data/screening/` | Manual decisions, stage corrections, earlier corpus, studies added by hand |
| `data/snowball/` | Seed matches, directed links, citation records, decisions and additions |
| `data/coding/` | The 81 systems, codebook, independent assessments by two human coders, resolved disagreements |
| `data/cited_basis.csv` | Whether each cited work was read in full text or used from its abstract |
| `data/references.bib` | Bibliography of the article |
| `scripts/` | Pipeline, in the order specified by run_all.sh |
| `tools/` | Optional helpers: full-text download, passage search, blank forms for coders |
| `results/` | Output of the pipeline |

## Which script produces what

| Script | Output | In the article |
|---|---|---|
| `01_search.py` | New search of OpenAlex and arXiv in `data/raw/new/` (needs network) | Section 3.1 |
| `01b_import_scopus_wos.py` | Bibliographic fields of the Scopus and Web of Science exports (needs your own exports and `xlrd`) | Section 3.1 |
| `01c_search_crossref.py` | New check of IEEE and ACM records in Crossref (needs network) | Section 3.1 |
| `02_merge.py` | Merged records, term filter, screening score | Section 3.2, Figure 1 |
| `03_screen.py` | `screening_log.csv`, `included_studies.csv` | Section 3.2 and Figure 1 |
| `03b_snowball.py` | Verify tracking files and expand the map from 436 to 448 | Citation tracking and Figure 3 |
| `04_agreement.py` | `agreement.csv` | Table 3 |
| `05_summarize.py` | `final_codes.csv` and all counts | Evidence synthesis |
| `06_make_latex.py` | `latex/coding_table.tex`, `fig_matrix.tex`, `fig_years.tex` | Table 6, Figures 4 and 3 |
| `07_make_workbook.py` | `coding_and_screening.xlsx` | Supplementary file |

The three `01` scripts are not part of `run_all.sh`. The databases change every day, so a new search gives other records, and the record ids used in `data/screening/` refer to the stored snapshot only.

## Main numbers

3,617 records from five sources, 2,245 unique works, 1,038 screened, 433 included from the databases and 3 added by hand: 436 initial studies. Scopus or Web of Science returned 296 of these. Two iterations of citation tracking added 12 studies, bringing the map to 448. Of the 81 coded systems, 40 have no check outside a model (E0).

The scripts are tidied versions of those used for the article and give the same results.

## Limits

- IEEE Xplore and the ACM Digital Library were not searched through their own interfaces. Crossref was used to check the coverage of both publishers.
- The Scopus and Web of Science exports are licensed and contain abstracts, so they are not included. The files `data/raw/*_fields.csv` hold title, year, venue, DOI, and type, and whether the record passes the term filter.
- Screening was a single pass with a partial second look.
- Two human coders independently assessed all 81 systems using the same codebook. The agreement statistics use their original decisions. The file names pass1.csv and pass2.csv designate Coder 1 and Coder 2, respectively.
- The author manually verified all 48 citation decisions and the stage assignments of the 12 included studies. The additions contribute only to the map. The 81-system coding sample is unchanged. The review procedure is documented in Section 3 of the article and in docs/method.md.
- Full texts are not included for copyright reasons. `tools/fetch_fulltext.py` downloads the open arXiv versions.

## Data sources

Metadata come from [OpenAlex](https://openalex.org), [arXiv](https://arxiv.org), and [Crossref](https://www.crossref.org), which are open, and from Scopus (Elsevier) and Web of Science (Clarivate), whose terms of use apply to their records.
