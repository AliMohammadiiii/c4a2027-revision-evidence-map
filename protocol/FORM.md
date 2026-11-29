# Extraction form and codebook

One JSON record represents one linked study. CSV uses one row per study and JSON-encoded lists for multivalued fields. Evidence is stored separately as a long table keyed by study, field and value. All fields require a source record. Full-text fields require a physical page. Bibliographic metadata may instead name the primary metadata field. Empty strings and an empty list do not mean demonstrated absence.

## Evidence object

Each coded value has `source_id`, `report_id`, `locator_type`, `page`, `quote`, `note` and `evidence_status`. `locator_type` is `pdf_page`, `from abstract` or `primary_metadata`. Quotes contain at most 25 whitespace-separated words. Exact matching applies Unicode NFKC normalization, removes soft-hyphen characters and collapses whitespace to both quote and source. It does not paraphrase, remove ordinary hyphens or change numbers. Source sentences remain intact in the private cache. `evidence_status` distinguishes documented design, evaluated behavior, reported limitation, explicit absence and unknown. Unknown codes have a reason and no invented quotation. Store source version and file hash in the source registry.

## Bibliographic and study fields

Study ID, report IDs, title, authors, earliest public date, earliest-public year, venue year, venue, DOI, arXiv ID, publication status, contribution type, source IDs, version preference, version conflicts and owner-authorship flag. Publication status is peer_reviewed, preprint, mixed_linked_reports or unknown. Contribution type is method, system, benchmark or empirical_evaluation, with one primary type and optional secondary types.

## RQ1

`operations` may contain add, update_supersede, delete_forget, scoped_exception, temporary_validity_expiry, merge, rollback or other. Retrieval alone is not an update. Forgetting via retrieval decay differs from deletion of stored data and is explained in the note. A user ID alone does not establish a scoped exception. `representations` may contain text_facts, key_value, graph, typed_rules, versioned_store, interaction_log, vector_index or other. Multiple representations may coexist.

## RQ2

`evaluation_modes` may contain downstream_qa, memory_state_inspection, future_latent_probes, human_evaluation or other. A state diagram in the method is not empirical state inspection. Future probes must assess delayed or continued behavior after a memory change. `ground_truth` records origin, construction, validation, human role and evaluation use. `memory_state_inspected` is yes, no_explicit or unknown. Record datasets, benchmarks, metrics, baselines, sample sizes, runs, reported numerical results and any uncertainty with their exact locators. A reported benchmark score alone does not establish memory-state correctness.

## RQ3

`scope` may contain user, role, situation, ownership, defaults_with_exceptions, other or unknown. Specify whether scope constrains storage, retrieval, interpretation or writes. Context-length handling alone does not qualify. Record scope interactions and whether a default and exception can coexist.

## RQ4

`temporal` may contain timestamps, validity_intervals, expiry, versioning, temporal_order, other or unknown. Distinguish recording a timestamp from enforcing validity. Record trigger, restoration or reversion behavior and the evaluation.

## RQ5

`clarification` may contain before_write_clarification, conflicting_write_abstention, read_time_abstention, generic_dialogue_questioning, other or unknown. Record ambiguity trigger, conflict trigger, decision policy, budget, ground truth and evaluation. Only the first two support a positive write-ambiguity finding. Generic hallucination avoidance or answer refusal cannot silently substitute for write abstention.

`conflict_evaluation` separately records ambiguous_write_decision, conflicting_write_decision, downstream_conflict_qa, memory_state_after_conflict, future_latent_conflict, human_conflict_assessment, explicit_no_conflict_evaluation, other or unknown. A conflict threat label alone cannot establish a conflict evaluation. Each evaluation code requires direct evidence of the assessed task or outcome. This field supports the pre-specified clarification-by-conflict-evaluation map.

## RQ6

`governance` may contain admission_policy, write_policy, provenance, audit_log, access_control, consent, correction_process, deletion_policy, other or unknown. `threats` may contain poisoning, privacy, unauthorized_access, cross_user_leakage, stale_memory, conflicting_memory, other or unknown. Link each mechanism to its stated or evaluated threat. Security framing alone does not demonstrate protection.

## RQ7

Record code URL and checked access status, data URL and access status, license if explicitly available, model identifiers and versions, prompts, dependencies, random seeds, number of runs, variance/intervals, statistical tests and methods, hardware and budget where reported, and reproduction instructions. Distinguish an asserted release from a checked accessible artifact. Unknown remains unknown.

## Qualitative statements

For each design rationale and limitation, store a short quote, page, statement type, author/participant origin, deductive RQ code, provisional inductive code and any counterexample. Distinguish the primary authors' claim from review interpretation. Numerical results require sufficient context to preserve dataset, comparator, metric, scale, denominator and qualifier.
