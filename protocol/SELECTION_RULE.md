# Bounded full-text selection authorized on 27 November 2026

The review owner set a maximum of 200 reports in the full-text phase for this delivery. The operational cohort is fixed at 150 reports. This creates a bounded, access-conditioned evidence map derived from the larger systematic search. The archived 22 November protocol, eligibility criteria, original search and decision records remain available. Previous full-text work outside the cohort is historical processing. Out-of-cohort records retain their original decisions and workflow states. The cap is a workflow decision and provides no recall estimate.

| Stratum | Reports | Selection |
|---|---:|---|
| Reuse prior owner inclusion | 60 | A returned or attested owner inclusion, preferred report where specified, an exact local PDF hash, and an existing page-grounded extraction bound to that hash. Select owner-priority reports first, then use a stable hash order. |
| Title and abstract advance | 60 | Model TA include, abstract present, verified local PDF, and top positions in the existing ASReview TF-IDF/logistic-regression rank trained on the separate owner-reviewed TA20. Break ties by report ID. A rank is a scheduling score. |
| Unclear-case check | 30 | Verified local PDF. Draw eight from each of three equal rank bands among unclear records with abstracts, and six from unclear records without abstracts. Use stable SHA-256 order seeded by 20261127. This is coverage of selected uncertainty strata, not an estimate of recall. |

Exclude repeat canonical identifiers, normalized titles, PDF hashes, and confirmed study family identifiers across strata. Keep the DOI/arXiv version identity evidence. The 60 reused owner decisions retain their original eligibility provenance. For the remaining 90 reports, reuse existing full-text results only when bound to the same PDF and still mark AI results as proposals. Record local model/protocol/evidence checks under the same full-text procedure. Ambiguous decisions and tentative included study families still require human confirmation. Declare access and prioritization bias in downstream analysis. A sensitivity analysis across strata may compare what they contribute within this cohort.

The deadline and report limit govern selection for this delivery. They do not establish a statistical stopping threshold for the larger review. Preserve ties and disagreements in the parallel audit track. Freeze the roster with hashes before sending further full-text requests.
