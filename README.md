# Reproduction package: bounded evidence map of memory-revision evaluation in LLM agents

Anonymized for double-blind review. This package regenerates every number, table and figure in the
paper from the data files below. It contains no source PDFs and no full text; evidence quotations are
at most 25 words and are given with physical page numbers of the coded version (see `data/cohort.csv`
for each report's source URL and PDF SHA-256).

## Quick start

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r analysis/requirements.txt
python analysis/reproduce.py          # numbers, tables -> outputs/
python analysis/make_tables.py        # LaTeX tables and appendix -> outputs/latex/
python analysis/check_outputs.py      # compares outputs/ with expected_outputs/
```

`reproduce.py` and `check_outputs.py` need only the Python standard library; matplotlib is used for the figure.

## Contents

| Path | What it is |
|---|---|
| `protocol/` | Frozen protocol (22 Nov 2026, anonymized copy), extraction form, selection rule, schema, and the two extraction prompts (verbatim; SHA-256 values are listed in `data/repeat_extraction_meta.json`) |
| `codebook/CODEBOOK_V1.md` | Verification codebook used for all reported findings (post-hoc amendment, 28 Nov 2026) |
| `data/cohort.csv` | All 150 assessed reports: public ID, title, source URL, release year, selection stratum, decision, exclusion code, PDF SHA-256 |
| `data/flow.json` | Screening and selection counts, title/abstract decision origins, strata, archival states of unassessed advances |
| `data/original_codes.csv`, `data/original_anchors.csv`, `data/original_appraisal.csv` | Original single-pass extraction codes (frozen map) with page anchors; quotations kept for the headline codes only |
| `data/repeat_extraction_codes.csv`, `data/repeat_extraction_field_comparison.csv` | Original vs. repeat extraction (29 reports): per-code presence and the 812 field-level comparisons |
| `data/verification_v1.csv`, `data/verification_v1_evidence.csv` | Blinded verification coding of all 142 included reports and its quotation evidence |
| `data/verification_v1_replicate.csv` (+ `_evidence`) | Second AI coder (different model, same family) on 30 randomly sampled reports |
| `data/state_check_types.csv`, `data/change_eval_sources.csv` | Post-hoc descriptive classifications (one AI pass) used in the results text |
| `data/adjudication.csv` | Adjudicated disagreements and headline confirmations, with rationale and evidence |
| `data/state_examples.csv` | Reports that inspect the stored state after an information change (Table 3 of the paper) |
| `data/known_item_check.csv` | Ledger and cohort status of 17 closely related works |
| `analysis/` | `reproduce.py`, `make_tables.py`, `check_outputs.py`, `requirements.txt` |
| `expected_outputs/` | Outputs produced by the authors' run, for comparison |

## How the data were produced (summary)

1. Title/abstract screening of 30,307 ledger records by an LLM (`gpt-6.1-terra`) or a deterministic missing-abstract rule.
2. Bounded full-text cohort of 150 reports in three strata (historical inclusions, ranker-prioritized inclusions,
   seeded sample of unclear records); eligibility adjudicated by one human reviewer with AI assistance.
3. Original extraction of 142 included reports by `gpt-6.1-terra` (prompt `extract-primary-v3`); repeat extraction
   of 29 reports by `gpt-6-luna` (prompt `extract-check-v3`).
4. Verification: all 142 reports re-coded from full text by a blinded AI coder (Claude Opus 5.5) under
   `codebook/CODEBOOK_V1.md`; 30 reports re-coded by a second AI coder (Claude Sonnet 5.5); every quotation checked
   by script against the PDF text; disagreements with the original extraction adjudicated against the source.

No step is independent human validation. A blinded human review packet exists but had not been completed at
submission time (see the paper's limitations).

## Identifiers

Public IDs `C001`–`C150` replace internal identifiers. Report titles and source URLs identify the public papers.

## License

Code and annotations are released for review purposes; a license will be specified by the authors after review.
