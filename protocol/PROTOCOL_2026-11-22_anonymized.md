<!-- Anonymized copy for double-blind review. Substitutions: names of the authors' own tools replaced by bracketed descriptions; no other edits. Original SHA-256: 1d93c51185c793909df7f1dba066168ba6cea4e76a9fa4530c0f1736e13b3bb6 -->
# Revision, Updating, and Governance of Persistent Memory in LLM Agents
## Systematic Mapping Study with Qualitative Synthesis

**Protocol ID:** AGENT-MEM-SMS-2026-01  
**Version:** 1.0 (amended prospective freeze)  
**Frozen:** 2026-11-22T06:39:23Z  
**Eligibility window:** 2023-01-01 through 2026-11-21, inclusive  
**Registration:** Not externally registered  
**Status:** Frozen for prospective searches, screening, extraction, and synthesis after this date. Earlier work remains subject to the provenance and limitations recorded below.

---

## 0. Protocol status and provenance

This protocol consolidates the project brief dated 2026-11-02, the preliminary mapping paper and presentation, the Elicit evidence dossier released 2026-11-13, and the owner's explicit decision on 2026-11-22 to use 2026-11-21 as the inclusive eligibility cutoff.

The preliminary paper states that a local protocol had been frozen but was not externally registered. The standalone original `protocol/PROTOCOL.md`, its exact freeze timestamp, and its hash were not present in the supplied files or in the Elicit v1.0 package inspected for this amendment. The 100-record human calibration workbook records the earlier operational window as 2023-01-01 through 2026-11-02; the Elicit dossier uses 2026-11-12. Accordingly:

1. This v1.0 is the first complete protocol file available in the current project handoff and is a **prospective amended freeze** for work remaining after 2026-11-22.
2. It does not prove that the original protocol was frozen before the earlier screening began, and it does not retroactively make earlier screening or extraction decisions protocol-compliant.
3. Historical outputs must retain their actual source dates, model routes, prompts, and decision states where those can be recovered. Missing metadata remains `Not recovered`; it must not be reconstructed from assumptions.
4. The amendment history is in `AMENDMENTS.md`; operational choices are in `DECISIONS.md`.

The project may be called an SLR informally, but the methodological design frozen here is a **systematic mapping study with qualitative synthesis**. The distinction is retained in the title, methods, and reporting. It is not a completed review until the search, selection, verification, and synthesis gates are met.

## 1. Rationale, objective, and review question

Persistent memory in LLM-based agents can become outdated, conflicting, invalid for a new context, unauthorized for a particular audience, or unsafe to reuse. A system may answer correctly while retaining an incorrect memory state; conversely, a correct stored state may be retrieved or interpreted incorrectly. The review therefore maps both memory-change mechanisms and the evidence used to evaluate them.

**Objective:** To map primary research on memory revision, updating, deletion, scope, time, governance, and evaluation in LLM-based agents, and to synthesize the documented mechanisms, evaluation practices, limitations, and combinations of capabilities.

**Main question:** What methods and empirical evidence exist for revising, evaluating, and governing persistent memory in LLM-based agents across interactions, and what limitations remain concerning correctness, context, time, security, and reproducibility?

## 2. Research questions

- **RQ1. Memory operations and representations.** Which memory-change operations are modelled, implemented, or evaluated (add, update or supersede, delete or forget, scoped exception, temporary validity or expiry, merge, rollback or repair), and how is memory represented (text facts, key-value entries, graphs, typed rules, documents, versioned stores, interaction logs, vector indexes, or other substrates)?
- **RQ2. Evaluation and ground truth.** How is memory revision evaluated? Distinguish downstream question answering, retrieval, direct memory-state inspection, future or latent probes, later agent actions, and human evaluation. What reference or ground truth determines correctness?
- **RQ3. Context and scope.** How do studies represent user, role, task, situation, ownership, conditional preferences, defaults, and exceptions? Distinguish relevance or retrieval scoping from authorization and consent enforcement.
- **RQ4. Time and validity.** How do studies handle event order, timestamps, recency, validity intervals, expiry, supersession, versioning, and restoration?
- **RQ5. Admission and clarification.** Do agents ask for clarification, defer, quarantine, or abstain before committing an uncertain or conflicting memory write? Distinguish these from read-time abstention and ordinary dialogue questions.
- **RQ6. Governance and threats.** Which admission or write policies, provenance mechanisms, audit logs, authorization controls, and privacy/security defenses are described, implemented, or evaluated, and against which threat models?
- **RQ7. Reproducibility and experimental validity.** Are source versions, code, data, model configurations, baselines, random seeds, repeated runs, uncertainty, statistical tests, and evaluation protocols reported and independently auditable?
- **RQ8. Documented intersections and evidence gaps.** Which combinations of operations, scope, time, evaluation, and governance have positive source-verifiable evidence in the included study set? Which combinations remain sparse or unreported in that set?

RQ8 is a bounded evidence map. A zero count, missing report, unavailable full text, or purposive sample must never be interpreted as proof that a capability is absent from the wider field.

## 3. Review design and reporting standards

The review is a systematic mapping study with qualitative synthesis. The primary synthesis is descriptive and thematic, not an effect-size synthesis. No meta-analysis is pre-specified because studies differ in task, memory horizon, substrate, backbone, intervention, comparator, outcome, unit of analysis, and reporting protocol. Results will not be pooled merely because papers use similar metric names.

Reporting will use:

- **SEGRESS** as the principal software-engineering secondary-study reporting framework, including its mapping-study and qualitative-review adaptations.
- **PRISMA-S** for transparent and reproducible reporting of literature searches.
- **PRISMA 2020** for applicable systematic-review reporting items and the record-flow diagram, with mapping-specific adaptations stated explicitly.
- **PRISMA-ScR** as a supplementary mapping/scoping completeness crosswalk where relevant; it does not replace SEGRESS or turn this study into a scoping review.

These are reporting guidelines, not certifications that the review or included primary studies are valid. Every checklist item will be marked with the manuscript section/page or an explicit reason for omission.

## 4. Eligibility criteria

### 4.1 Population

Include LLM-based agents or assistants whose memory is reused by the system across at least two interactions, turns, or task steps. Record the persistence horizon separately:

- `within_turn`;
- `within_task_or_episode`;
- `within_session`;
- `cross_session`;
- `unclear`.

Cross-session persistence is the primary target. A task- or episode-scoped store may be retained as a boundary case when the paper directly studies a relevant memory-change, governance, or evaluation operation, but it must not be cited as evidence of durable cross-session memory. Pure transient prompt context with no retained/reused memory object is not eligible for the primary synthesis.

### 4.2 Focus

The primary study must directly describe, implement, govern, or evaluate at least one of the following for reusable agent memory:

- writing/admission, update, revision, supersession, merge, correction, deletion, forgetting, rollback, repair, or expiry;
- contextual scope, ownership, permissions, provenance, auditability, privacy, or security of memory;
- evaluation of memory-change correctness or its downstream consequences.

A benchmark is eligible when its tasks or measures directly test one or more of these properties, even if it does not implement a memory store itself. Code each paper's contribution and the object actually evaluated.

### 4.3 Study types and language

Include English-language primary methods, systems, benchmarks, formal operational models with a concrete method, and empirical evaluations. Substantive preprints are eligible. Peer-review status is recorded as an evidence characteristic and is not itself an eligibility criterion.

### 4.4 Exclusions and separate records

Exclude from the primary-study synthesis:

- hardware, biological, or low-level computational memory unrelated to an agent memory store;
- parametric model/weight editing without persistent agent memory;
- static-document retrieval/RAG without agent-memory writing, change, governance, or evaluation;
- no eligible LLM-based agent or assistant;
- no reusable memory across interactions/steps and no directly relevant boundary contribution;
- no substantive memory-change, governance, or evaluation focus;
- opinion or position pieces without an identifiable primary method, system, benchmark, or evaluation;
- non-English full texts;
- reports whose earliest verifiable public release is outside the eligibility window.

Secondary surveys/reviews are retained in a separate related-review register for background and citation discovery, not counted as primary studies. Parametric-editing-only work may be retained in a small, clearly labelled anchor register outside all primary-study counts.

A duplicate or companion version is not a scientific exclusion: link it to the canonical report/study family. An inaccessible report is `not retrieved`, not an eligibility exclusion. Do not infer exclusion from missing metadata or missing extraction cells.

### 4.5 Date window and date rule

The inclusive window is **2023-01-01 to 2026-11-21**. Eligibility is based on the earliest verifiable public release of the primary report/version, not its index year or the date of a later conference publication. For an arXiv paper, use the first public arXiv submission date where it is the earliest report; for a publisher or proceedings paper, use its earliest public release date. Record later versions and venue publication dates separately.

If only a year or month is available and it cannot resolve eligibility against the boundary, mark the date `unclear` and send it to owner adjudication. Do not silently substitute the index year. The lower bound of 2023-01-01 is inherited from the original project scope; the rationale for that lower bound was not recoverable in the supplied formal materials and will not be embellished with an unsupported historical claim.

**Search execution date and eligibility cutoff are different fields.** Updated searches may be run on or after 2026-11-22, but only reports first publicly available on or before 2026-11-21 are eligible in this release. Record the actual search date for every source.

### 4.6 Access and publication status

Open access is not an eligibility criterion. Record each report's retrieval state as `retrieved`, `not retrieved`, `awaiting`, or `partial`. Record peer-review/publication status as `peer_review_verified`, `preprint_only_verified`, or `unknown`. An arXiv-hosted copy does not by itself prove that no peer-reviewed version exists. An inaccessible report is not automatically excluded.

## 5. Information sources and search strategy

### 5.1 Sources

Core sources to search or re-search:

1. OpenAlex;
2. Semantic Scholar;
3. arXiv, including relevant categories `cs.CL`, `cs.AI`, `cs.LG`, `cs.IR`, and `cs.SE`;
4. ACL Anthology;
5. DBLP, if a usable metadata search can be executed and exported.

ACM Digital Library and IEEE Xplore will be attempted only where usable searches are available without paid access or credentials. If a source cannot be searched, record it as `not searched` with the actual reason; do not count a failed access probe as a completed search. The preliminary paper reports usable searches in OpenAlex, Semantic Scholar, arXiv, and ACL Anthology, and unsuccessful usable-search probes for DBLP, ACM Digital Library, and IEEE Xplore. This historical statement must be verified against the missing source-specific search log before final publication.

Google Scholar may be used only as a supplementary recall check, never as a primary source whose results are silently mixed into database counts.

### 5.2 Search concepts

Translate the following conceptual blocks into each platform's syntax. Preserve the exact executed query, not just this conceptual form.

**A. LLM agent/assistant**

`("large language model" OR LLM OR "language model" OR agent* OR assistant* OR agentic)`

**B. Memory**

`(memory OR "long-term memory" OR "persistent memory" OR "agent memory" OR "memory management" OR "user profile" OR "episodic memory" OR "semantic memory")`

**C. Change and governance**

`(update* OR revis* OR conflict* OR forget* OR delet* OR supersed* OR merge OR govern* OR scope* OR expir* OR temporal OR version* OR provenance OR admission OR "write policy" OR "access control" OR poison*)`

**D. Evaluation supplement**

`(evaluat* OR benchmark* OR assess* OR correctness OR "ground truth" OR "memory state" OR audit*)`

Run the core search `A AND B AND C` and the supplementary evaluation search `A AND B AND D`. Run a focused governance/security supplement where the platform's query syntax or indexing makes it necessary. The supplementary search is retained as a distinct query family until deduplication; it is not an independent population.

The search blocks preserve the original 2026-11-02 concept strategy and extend it with agentic/assistant and memory-management synonyms, merge/provenance/admission/access-control/poisoning terms, and an explicit evaluation query. This refinement is documented as an amendment, not represented as the exact historical query used in earlier runs.

### 5.3 Search log and raw records

For every executed query and source, preserve:

- source/platform and exact URL or endpoint;
- full query string exactly as executed;
- fields searched, filters, date/language/category limits;
- actual search date and time zone;
- returned record count;
- pagination, export caps, rate limits, and failed requests;
- raw response/export filename and SHA-256;
- query family (core, evaluation supplement, governance supplement);
- software/tool and version used where known.

Cache raw results. Create `search/SEARCH-LOG.md`, `search/search-requests.csv`, raw exports, and a machine-readable `counts.json`. Do not write a PRISMA number unless it can be recomputed from the record ledger.

### 5.4 Search strategy quality check

Conduct a PRESS-style self-review before executing the updated searches. Record checks for concept coverage, synonyms, Boolean logic, truncation, phrase searching, field selection, spelling, date/language filters, source-specific syntax, and known-item retrieval. This is a self-review, not an independent librarian review.

Use the frozen [LLM-assisted literature index maintained by an author] seed records from groups A-C published within the date window as a supplementary known-item recall check, if the seed list is available. Target at least 90% retrieval of the eligible seed set; report the numerator, denominator, missed seeds, and query revisions. The [index] is LLM-assisted and not human-validated, so this is a search-sensitivity diagnostic, not a gold-standard recall estimate or proof of search completeness. [index] membership/tags must never determine eligibility or extraction codes. If the private [index] MCP or seed list is unavailable, record the check as not performed.

### 5.5 Citation searching

Perform one documented round of backward and forward citation searching for every included study family. Record the seed study, direction, source, date, candidate report, and screening decision. Citation relationships must be verified as citations; semantic similarity or graph proximity is not a citation. Citation-discovered reports enter the same eligibility process and PRISMA flow under `other methods`.

## 6. Record management, deduplication, and study units

Maintain three linked levels:

1. **Record:** one item returned by a search or discovered by another method.
2. **Report/version:** a specific public document or version of a study.
3. **Study family:** the underlying primary contribution/system/evaluation to be counted once in study-level mapping unless there is evidence of materially independent study populations or experiments.

Use stable IDs for records, reports, and study families. Deduplicate in this order: DOI; arXiv identifier; normalized title; then author/year and manual inspection. Title similarity alone is not sufficient to merge records. Preserve all source IDs and a merge log. Link preprints, proceedings versions, journal versions, corrections, and companion papers. If one report contains multiple experiments, retain experiment-level data but do not inflate the study-family count.

Do not add counts from the broad mapping pipeline, the Elicit pipeline, and the presentation subset until record-level links and overlap have been verified. Report record/report counts separately from unique study-family counts.

## 7. Study selection

### 7.1 Title and abstract screening

Use a frozen, version-controlled prompt and a three-way classification:

- `Include`: clear candidate for full-text assessment;
- `Exclude`: explicit exclusion criterion supported by title/abstract;
- `Unclear`: insufficient or ambiguous information; advance to full text.

Do not exclude because an abstract is missing, the publication venue is unknown, or the model expresses uncertainty. At title/abstract stage, conflicts and ambiguous cases resolve toward `Unclear`/full-text assessment. Store the decision, reason, supporting text, model route, served model string, prompt hash, and run identifier.

### 7.2 Human verification

The owner is the single human reviewer. No second independent human reviewer is assigned. Never describe LLM output as a second human reviewer, and do not report human inter-rater reliability when there is only one human reviewer.

The supplied `Human_Title_Abstract_Screening_100_v0_7.xlsx` is a blinded 100-record historical calibration packet. Its human decision, exclusion-code, rationale, reviewer, and timestamp fields were blank at inspection. Its instructions use the earlier 2026-11-02 cutoff. Preserve that original file unchanged. It may be completed as a historical calibration exercise, but it cannot alone validate the newly added 2026-11-03 to 2026-11-21 interval. Create a supplemental blinded sample from newly retrieved records in that interval; target 20 records or all records if fewer are available. Sampling must be reproducible and its strata reported.

After the owner completes a blinded sample, compare human decisions with the locked AI decisions using a confusion matrix, per-class agreement, overall agreement, and Cohen's kappa where the class distribution permits. These are descriptive human-LLM agreement statistics for the sampled records, not independent-human inter-rater reliability and not a population accuracy estimate. If the historical sample's claimed strata cannot be verified from the original screening ledger, do not assert the intended 40/40/20 allocation.

### 7.3 Full-text screening

Retrieve full texts for all title/abstract `Include` and `Unclear` records. Use lawful open-access copies and permitted full-text retrieval tools. Keep unretrieved reports in a separate state. The owner confirms every final included study family and adjudicates all ambiguous full-text cases. In addition, prepare a 20-report stratified full-text audit packet for owner review of automated exclusion decisions; expand the audit if material errors are found.

Use one primary full-text exclusion reason per report, with secondary tags if needed:

- `FT01_OUTSIDE_WINDOW`;
- `FT02_NON_ENGLISH`;
- `FT03_NO_ELIGIBLE_LLM_AGENT`;
- `FT04_NO_REUSABLE_AGENT_MEMORY`;
- `FT05_NO_MEMORY_CHANGE_GOVERNANCE_OR_EVALUATION_FOCUS`;
- `FT06_NO_PRIMARY_METHOD_SYSTEM_BENCHMARK_OR_EVALUATION`;
- `FT07_PARAMETRIC_EDITING_ONLY`;
- `FT08_STATIC_DOCUMENT_RAG_ONLY`;
- `FT09_HARDWARE_BIOLOGICAL_OR_COMPUTATIONAL_MEMORY`;
- `FT10_SECONDARY_STUDY` (move to related-review register);
- `FT11_DUPLICATE_OR_COMPANION_REPORT` (link to canonical report/study family; not a scientific exclusion);
- `FT12_OTHER` (mandatory explanation).

`NOT_RETRIEVED`, `AWAITING`, and `UNCLEAR` are workflow states, not exclusion reasons. Where a report has multiple possible exclusion reasons, record the primary reason and preserve the additional evidence.

### 7.4 PRISMA flow

Build the flow from the canonical record ledger. Report records identified from each source, duplicates removed, records screened, records excluded at title/abstract, reports sought, reports not retrieved, reports assessed, full-text exclusions by reason, reports included, unique study families included, and records identified by other methods. Do not use slide counts or narrative totals as substitutes for the ledger.

## 8. Data extraction

Use one canonical extraction record per study family, linked to all reports and versions. Preserve report-specific information where versions differ. The extraction form must include:

### 8.1 Bibliographic identity and provenance

- record ID, report ID, canonical study-family ID, title, authors, DOI/arXiv ID, URL;
- earliest public date, later publication date, index year, venue;
- peer-review status (`verified`, `preprint_only_verified`, `unknown`);
- report/version relationship and primary PDF SHA-256;
- source of each metadata field and verification status.

### 8.2 System and contribution

- contribution type: method, system, benchmark/dataset, empirical evaluation, formal model, or other;
- agent/assistant context and task;
- memory substrate and representation;
- persistence horizon and whether memory is reused across sessions;
- whether the paper proposes, describes, implements, evaluates, or directly inspects the mechanism.

### 8.3 RQ1-RQ6 fields

- operations: add, update, supersede, merge, delete/forget, scoped exception, validity/expiry, rollback/repair, other;
- representations: text facts, key-value, graph, typed rules, documents, versioned store, interaction log, vector index, other;
- evaluation target, ground truth, evaluator type, baseline/comparator, dataset/benchmark, metric, sample unit, denominator, and uncertainty;
- scope dimensions: user, role, task, situation, ownership, audience, default/exception, consent, permission;
- temporal dimensions: event order, timestamp, recency, validity interval, expiry, version, supersession, restoration;
- admission/clarification: pre-write question, defer, quarantine, write abstention, read-time abstention, ordinary dialogue question;
- governance/security: admission/write policy, provenance, audit, authorization/access control, privacy, poisoning, threat model, attacker capability, tested outcome.

### 8.4 RQ7 reproducibility fields

Record code, data, model/version, prompt/configuration, random seed, number and type of runs, variance/uncertainty, statistical tests, compute/cost reporting, and whether artifacts were merely reported or independently accessed/executed.

### 8.5 Evidence requirements and missingness

Every positive mechanism or result code must link to a primary-source page and a supporting quotation of no more than 25 words. Use physical PDF page numbers. For abstract-only support, mark `from abstract`; do not invent a page locator. Automated quotations and page labels require human verification before being described as verified.

Use these evidence/missingness labels distinctly:

- `PROPOSED`: suggested but not shown as implemented;
- `DESCRIBED`: mechanism explained, implementation not established;
- `IMPLEMENTED`: mechanism present in the system;
- `EVALUATED`: behavior tested against a stated task or comparator;
- `DIRECTLY_INSPECTED`: relevant stored state or transition directly checked;
- `NR` / `NOT_REPORTED`: source does not report the item in the inspected material;
- `UNCLEAR`: available evidence does not resolve the code;
- `NA`: item does not apply;
- `NO`: affirmative source evidence supports a negative finding.

Do not infer `NO` from an empty cell, a missing passage, or the absence of a feature in an abstract. Separate described, implemented, evaluated, and directly inspected evidence; one does not imply the next.

### 8.6 Second-pass and owner extraction checks

The primary extraction route is `cc/claude-sonnet-5-5`. A second model route `cx/gpt-6-luna` re-extracts a reproducible random 20% of included study families using a different frozen prompt. Use random seed `20261121`; record the sampled IDs, actual served model string, prompt hash, and field-level disagreements. Model-to-model agreement is not human verification.

The owner receives a 10-study extraction packet with all coded fields, supporting quotations, and page numbers. The owner checks the evidence and corrections; the packet is not represented as a second independent reviewer. If either model route is unavailable, do not silently substitute another route; log a deviation and seek owner approval before changing it.

## 9. Evidence appraisal

Appraise every included study using seven software-engineering-appropriate criteria:

1. clarity of aim/problem;
2. reproducibility and transparency of method;
3. appropriateness and description of baselines/comparators;
4. ground-truth/reference quality and description;
5. code/data/resource availability and inspectability;
6. discussion of limitations/threats to validity;
7. uncertainty, repeated runs, unit of analysis, and statistical treatment.

For each criterion use `Yes`, `Partial`, `No`, `Not reported`, `Not applicable`, or `Unclear`, with a short source-grounded explanation. `No` requires evidence that the criterion is absent or not met; `Not reported` means the inspected source does not report it. Do not infer quality from venue, title, or citation count.

Appraisal describes the evidence base and supports sensitivity analysis. It does not automatically exclude a study. Do not collapse the criteria into a single total score or use a threshold to create new eligibility exclusions. Report the profile by criterion and compare key qualitative findings across stronger/weaker reporting strata where the data permit.

## 10. Synthesis plan

### 10.1 Descriptive mapping

Produce counts and cross-tabulations for RQ1-RQ7. The primary denominator is unique study families; report-level counts are supplementary and must be labelled. Codes are multi-label where appropriate, so category counts may overlap and may exceed the number of studies. Include missing/unknown states in the denominator and display them explicitly.

Use evidence matrices, cross-tabulations, bubble charts, heatmaps, and a bounded RQ8 gap map. Every plotted number must be generated from the final frozen study-level ledger. Show peer-review status, full-text verification status, persistence horizon, and evidence maturity alongside relevant results.

### 10.2 Qualitative synthesis

Synthesize design rationales, operational distinctions, evaluation choices, failure modes, and author-reported limitations. Maintain an audit table linking each theme to its code, supporting study families, report/page, and quotation. Separate source findings from review-team interpretation.

### 10.3 Evidence strength and sensitivity

For each central finding, report the number of supporting study families, number with verified peer-reviewed versions, number with verified full text, evidence maturity, and appraisal profile. Abstract-only records may be used for explicitly labelled context, but cannot establish implementation details or quantitative effects. Run sensitivity checks excluding abstract-only and/or weakly reported evidence where feasible; report how the interpretation changes.

### 10.4 Related reviews and [index] comparison

Compare the review with the related reviews identified in the preliminary paper (Du et al., 2025; Zhang et al., 2024; Hu et al., 2025; Huang et al., 2026; Lin et al., 2026), verifying their metadata and scope before publication. They are secondary sources and are not counted among primary studies.

Compare the final SLR codes with [LLM-assisted literature index maintained by an author] facets only for overlapping study families and only as a secondary analysis of the [index]. Report per-facet agreement and disagreements. This is not validation of the SLR and does not make [index] tags primary evidence.

### 10.5 No meta-analysis

No pooled effect estimate or cross-system leaderboard will be produced. Report individual results with their metric, comparator, denominator, model/configuration, and uncertainty. If a narrowly comparable subset is later identified, any pooled analysis requires a protocol amendment before it is conducted.

## 11. Automation, reviewer roles, and reproducibility

The owner is the only human reviewer. LLMs are automation tools for triage and extraction, not independent human reviewers. For every AI-assisted batch record:

- task and role of the model;
- route and actual served model string;
- model/provider version where available;
- prompt version and SHA-256;
- input record IDs and output artifact hash;
- execution date, concurrency, failures/retries, and any manual intervention;
- comparison with the owner's blinded sample where available.

The original project brief specified `cc/claude-sonnet-5-5` for bulk screening/extraction and `cx/gpt-6-luna` for a second-pass 20% extraction check. The preliminary paper also describes an automation history involving an initial Claude route and a later Codex route, and its TeX source reports a current primary profile of `cx/gpt-6.1-terra`. These historical descriptions are not a verified record-to-model map. The Elicit v1.0 package does not provide sufficient per-run route/prompt metadata to attribute every screening or extraction cell. Do not retroactively assign the prospective routes to historical outputs. For new work after this freeze, use the routes specified in Section 8.6 unless a documented amendment is approved.

The original project instruction set a maximum concurrency of four, required backoff on rate limits, and prohibited silent route switching. Retain those controls. Never put API keys, credentials, private server addresses, or other secrets in the review package.

## 12. Competing interests and data management

The owner is developing [related benchmark developed by an author], a benchmark in the same research area, and created the [LLM-assisted literature index maintained by an author]. Declare both interests in the manuscript. Do not cite unfinished [related benchmark developed by an author] results as evidence. Describe the [index] only as a secondary discovery/recall aid under the restrictions in this protocol.

Preserve original input files unchanged. Store hashes for source PDFs and all raw exports. Do not redistribute copyrighted PDFs or reproduce long source passages. Supporting quotations are limited to 25 words per source. Every derived table and figure must be generated from the frozen extraction ledger and script outputs.

## 13. Historical snapshots and interpretation boundaries

The following figures are historical snapshots from different pipelines. They must not be added together or presented as one PRISMA flow without record-level linkage:

- The teaching presentation reports 30,030 occurrences, 9,782 duplicates removed, 20,248 unique reports, 16,400 title/abstract records screened, 9,308 excluded, and 3,848 pending. It also reports 2,672 reports sought, 1,252 not retrieved, 4,420 not yet sought, 539 full texts assessed, 113 excluded, 93 uncertain, 881 pending, and 333 provisional included. The arithmetic can be reconciled at stage level, but raw records, search logs, and full screening ledgers were not included in the supplied handoff.
- The presentation/preliminary paper describes a purposive subset of 30 reports with 30 automated extractions. Owner verification remains pending, and the per-paper extraction JSON/evidence catalogue were referenced but not supplied in the handoff.
- The Elicit v1.0 dossier contains 2,589 earlier screening records (872 AI Include, 534 AI Exclude, 1,183 unavailable/Unknown) and 90 extraction rows (80 staged candidates plus ten pilot sources). It classifies 70 as full-text-reported and 20 as abstract-level evidence, without independent full-PDF verification. The 90 records are not established as 90 independent study families.
- A provisional crosswalk between the 30-report presentation inventory and the 90-record Elicit catalogue found five exact title/identifier matches. This yields 115 distinct candidate titles in those two snapshots only; it does not establish eligibility, independence, or overlap with the 20,248-report broad pipeline.
- The full-text exclusion-reason chart in the preliminary presentation sums to 111 while its flow summary reports 113 full-text exclusions. The two-record difference is unresolved and must be reconciled from the screening ledger, not guessed.

These snapshots are not final review results. The final PRISMA flow and all final study counts must be regenerated from a single canonical, linked record ledger.

## 14. Known materials gaps before the next stage

The following files are required to audit and update the broad search and screening pipeline, but were not present in the supplied handoff or the Elicit v1.0 ZIP inspected for this freeze:

- original `protocol/PROTOCOL.md`, freeze timestamp/hash, and amendment history;
- `search/SEARCH-LOG.md`, `search/search-requests.csv`, raw search responses, and deduplication/merge log;
- canonical record registry linking the 30,030-occurrence pipeline to the 20,248 unique reports;
- full title/abstract and full-text screening ledgers with record-level decisions and exclusion reasons;
- `presentation/verified-bibliography.json`, `presentation/analysis-extraction.json`, and `presentation/evidence-catalog.json`;
- primary PDFs or a lawful, resolvable archive and their SHA-256 manifest.

The Elicit v1.0 ZIP does contain the 90-row extraction data, source catalogue, report crosswalk, editorial decision log, and structural verification outputs. It does not contain the broad pipeline's source-specific search logs or the 30-study presentation extraction JSON files.

Until these materials are recovered, Stage 2 (search audit/update) is blocked. No final PRISMA denominator, search-completeness claim, or final included-study count may be reported.

## 15. Protocol amendments and deviations

All future changes to eligibility, sources, queries, screening labels, extraction fields, or synthesis must be entered in `AMENDMENTS.md` before implementation where possible. Each entry must state the date, what changed, why, whether it affects previously processed records, and how affected records will be reprocessed. If an urgent correction is made after implementation, record it immediately and identify the affected batches.

## 16. Freeze statement

This protocol v1.0 is frozen for prospective work as of **2026-11-22T06:39:23Z** with an inclusive eligibility cutoff of **2026-11-21**. The owner's explicit approval applies to the cutoff date. Other operational details are consolidated from the prior project brief and supplied materials under the owner's instruction to proceed step by step and document defaults. This freeze is not an external registration and does not retroactively validate prior screening.

---

## References for reporting standards

- Page MJ, McKenzie JE, Bossuyt PM, et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. *BMJ*. 2021;372:n71. https://doi.org/10.1136/bmj.n71
- Rethlefsen ML, Kirtley S, Waffenschmidt S, et al. PRISMA-S: an extension to the PRISMA Statement for Reporting Literature Searches in Systematic Reviews. *Systematic Reviews*. 2021;10:39. https://doi.org/10.1186/s13643-020-01542-z
- Kitchenham B, Madeyski L, Budgen D. SEGRESS: Software Engineering Guidelines for REporting Secondary Studies. *IEEE Transactions on Software Engineering*. 2023;49(3):1273-1298. https://doi.org/10.1109/TSE.2022.3174092
