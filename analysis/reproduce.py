"""Regenerate every number, table and figure reported in the manuscript from repro/data/.

Usage:  python reproduce.py [--out OUTDIR]
Inputs: ../data/*.csv, ../data/*.json (anonymized, report IDs C001..C150)
Outputs (default ../outputs/): numbers.json, tables/*.csv, latex/*.tex, figures/*.pdf

Only the Python standard library is needed for the numbers and tables; matplotlib is needed
for the figures. All randomness (bootstrap) uses a fixed seed.
"""
import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
SEED = 20261128
BOOT = 2000


# ----------------------------------------------------------------------------- helpers
def rows(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, data, fields=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = fields or (list(data[0].keys()) if data else [])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(data)


def kappa_binary(pairs):
    """Cohen's kappa for a list of (a, b) booleans. Returns None when undefined."""
    n = len(pairs)
    if n == 0:
        return None
    po = sum(a == b for a, b in pairs) / n
    pa = sum(a for a, _ in pairs) / n
    pb = sum(b for _, b in pairs) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe >= 1 else (po - pe) / (1 - pe)


def kappa_nominal(pairs):
    n = len(pairs)
    if n == 0:
        return None
    cats = sorted({x for p in pairs for x in p})
    po = sum(a == b for a, b in pairs) / n
    ca = Counter(a for a, _ in pairs)
    cb = Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in cats) / n / n
    return None if pe >= 1 else (po - pe) / (1 - pe)


def boot_ci(pairs, fn, seed=SEED, reps=BOOT):
    rng = random.Random(seed)
    vals = []
    for _ in range(reps):
        sample = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        v = fn(sample)
        if v is not None:
            vals.append(v)
    if len(vals) < reps * 0.9:
        return None, None
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def agreement(pairs, label, nominal=False):
    """Agreement summary for paired codes (booleans unless nominal=True)."""
    n = len(pairs)
    rec = {"item": label, "n": n}
    if nominal:
        k = kappa_nominal(pairs)
        lo, hi = boot_ci(pairs, kappa_nominal)
        rec.update({"agree": sum(a == b for a, b in pairs), "raw_agreement": round(sum(a == b for a, b in pairs) / n, 3)})
    else:
        a = sum(1 for x, y in pairs if x and y)
        b = sum(1 for x, y in pairs if x and not y)
        c = sum(1 for x, y in pairs if y and not x)
        d = n - a - b - c
        k = kappa_binary(pairs)
        lo, hi = boot_ci(pairs, kappa_binary)
        rec.update({"both": a, "first_only": b, "second_only": c, "neither": d,
                    "first_pos": a + b, "second_pos": a + c,
                    "raw_agreement": round((a + d) / n, 3),
                    "positive_agreement": round(2 * a / (2 * a + b + c), 3) if (2 * a + b + c) else None,
                    "negative_agreement": round(2 * d / (2 * d + b + c), 3) if (2 * d + b + c) else None})
    rec.update({"kappa": None if k is None else round(k, 3),
                "kappa_ci_low": None if lo is None else round(lo, 3),
                "kappa_ci_high": None if hi is None else round(hi, 3)})
    return rec


def split(v):
    return {x for x in (v or "").split("|") if x}


# ----------------------------------------------------------------------------- analyses
def original_map(included):
    codes = defaultdict(lambda: defaultdict(dict))
    for r in rows("original_codes.csv"):
        codes[r["public_id"]][r["field"]][r["code"]] = (int(r["documented_design"]), int(r["evaluated_behavior"]))
    cohort = {r["public_id"]: r for r in rows("cohort.csv")}
    appraisal = defaultdict(dict)
    for r in rows("original_appraisal.csv"):
        appraisal[r["public_id"]][r["criterion"]] = r["rating"]

    def has(pid, field, code):
        return code in codes[pid][field] if code != "*" else bool(codes[pid][field])

    selected = [
        ("RQ1", "Admission or writing", "operations", "add"),
        ("RQ1", "Update or supersession", "operations", "update_supersede"),
        ("RQ1", "Deletion or forgetting", "operations", "delete_forget"),
        ("RQ1", "Rollback", "operations", "rollback"),
        ("RQ1", "Graph representation", "representations", "graph"),
        ("RQ1", "Vector index", "representations", "vector_index"),
        ("RQ2", "Downstream question answering", "evaluation_modes", "downstream_qa"),
        ("RQ2", "Memory-state inspection", "evaluation_modes", "memory_state_inspection"),
        ("RQ2", "Future or latent probes", "evaluation_modes", "future_latent_probes"),
        ("RQ3", "User scope", "scope", "user"),
        ("RQ3", "Role scope", "scope", "role"),
        ("RQ4", "Validity intervals", "temporal", "validity_intervals"),
        ("RQ4", "Versioning", "temporal", "versioning"),
        ("RQ5", "Clarification before writing", "clarification", "before_write_clarification"),
        ("RQ5", "Abstention on conflicting writes", "clarification", "conflicting_write_abstention"),
        ("RQ6", "Admission policy", "governance", "admission_policy"),
        ("RQ6", "Access control", "governance", "access_control"),
        ("RQ6", "Provenance", "governance", "provenance"),
        ("RQ7", "Random seeds documented", "random_seeds", "*"),
        ("RQ7", "Statistical tests documented", "statistical_tests", "*"),
    ]
    scope_subset = [p for p in included if cohort[p]["scope_boundary_flag"] != "1"]
    method_subset = [p for p in included if appraisal[p].get("reproducible_method") in {"Yes", "Partial"}]
    table = []
    for rq, label, field, code in selected:
        evaluated = [p for p in included if any(st[1] for c, st in codes[p][field].items() if code in ("*", c))]
        table.append({"rq": rq, "code": label, "field": field, "value": code,
                      "all": sum(has(p, field, code) for p in included),
                      "scope_subset": sum(has(p, field, code) for p in scope_subset),
                      "method_subset": sum(has(p, field, code) for p in method_subset),
                      "evaluated_label": len(evaluated),
                      "field_uncoded": sum(not codes[p][field] for p in included)})
    inter = [p for p in included if has(p, "operations", "update_supersede")
             and has(p, "evaluation_modes", "memory_state_inspection")]
    return codes, table, inter, len(scope_subset), len(method_subset)


def repeat_extraction():
    comp = rows("repeat_extraction_field_comparison.csv")
    overall = Counter(r["comparison"] for r in comp)
    free_text = {"ground_truth", "code", "data", "model_versions", "prompts", "dependencies", "random_seeds",
                 "runs", "variance", "statistical_tests", "reproduction_instructions", "datasets_benchmarks",
                 "metrics", "baselines", "sample_sizes", "hardware", "budget"}
    by_kind = Counter(("free_text" if r["field"] in free_text else "categorical", r["comparison"]) for r in comp)
    per_field = defaultdict(Counter)
    for r in comp:
        per_field[r["field"]][r["comparison"]] += 1
    rep = rows("repeat_extraction_codes.csv")
    stats = []
    for field, code in [("operations", "add"), ("operations", "update_supersede"), ("operations", "delete_forget"),
                        ("operations", "merge"), ("evaluation_modes", "downstream_qa"),
                        ("evaluation_modes", "memory_state_inspection"), ("evaluation_modes", "future_latent_probes"),
                        ("governance", "provenance"), ("governance", "admission_policy"),
                        ("governance", "access_control"), ("scope", "user"), ("temporal", "versioning")]:
        pairs = [(r["primary_counted"] == "1", r["check_counted"] == "1") for r in rep
                 if r["field"] == field and r["code"] == code]
        stats.append(agreement(pairs, f"{field}.{code}"))
    return overall, by_kind, per_field, stats


def load_v1(name):
    path = DATA / name
    if not path.exists():
        return {}
    return {r["public_id"]: r for r in rows(name)}


def apply_adjudication(v1):
    final = {pid: dict(r) for pid, r in v1.items()}
    path = DATA / "adjudication.csv"
    changes = []
    if path.exists():
        for r in rows("adjudication.csv"):
            pid, item, value = r["public_id"], r["item"], r["final_value"].strip().lower()
            if pid in final and final[pid].get(item, "") != value:
                changes.append({"public_id": pid, "item": item, "from": final[pid].get(item, ""), "to": value})
                final[pid][item] = value
    return final, changes


REV_PRESENT = {"described", "implemented", "benchmark_target"}
WRITE_PRESENT = {"described", "implemented", "evaluated_isolated"}


def ladder_level(r):
    levels = split(r.get("revision_eval_levels"))
    status = r.get("revision_status", "absent")
    if "state" in levels:
        return "L5_state"
    if "retrieval" in levels:
        return "L4_retrieval"
    if "behavior" in levels:
        return "L3_behavior"
    if status in {"implemented", "benchmark_target"}:
        return "L2_not_evaluated"
    if status == "described":
        return "L1_described_only"
    return "L0_absent"


LADDER_LABELS = {
    "L0_absent": "No revision, no change cases",
    "L1_described_only": "Revision described, not run",
    "L2_not_evaluated": "Revision run, no change cases",
    "L3_behavior": "Change cases: behavior only",
    "L4_retrieval": "Change cases: retrieval",
    "L5_state": "Change cases: stored state",
}


def mapped_original(codes, pid):
    f = codes[pid]
    return {
        "write": "add" in f["operations"],
        "revision_update": "update_supersede" in f["operations"],
        "revision_delete": "delete_forget" in f["operations"],
        "downstream_qa": "downstream_qa" in f["evaluation_modes"],
        "state_inspection": "memory_state_inspection" in f["evaluation_modes"],
        "update_and_state": "update_supersede" in f["operations"] and "memory_state_inspection" in f["evaluation_modes"],
    }


def mapped_v1(r):
    types = split(r.get("revision_types"))
    present = r.get("revision_status") in REV_PRESENT
    levels = split(r.get("revision_eval_levels"))
    return {
        "write": r.get("write_status") in WRITE_PRESENT,
        "revision_any": present,
        "revision_update": present and bool(types & {"update_overwrite", "supersede_invalidate"}),
        "revision_delete": present and bool(types & {"delete_correction", "evict_prune_decay"}),
        "downstream_qa": r.get("ep_downstream_qa") == "yes",
        "task_outcome": r.get("ep_task_outcome") == "yes",
        "retrieval": r.get("ep_retrieval") == "yes",
        "state_systematic": r.get("ep_state") == "systematic_content",
        "state_any_observation": r.get("ep_state") in {"systematic_content", "case_study_only"},
        "revision_eval_any": bool(levels),
        "revision_eval_state": "state" in levels,
        "update_and_state": present and bool(types & {"update_overwrite", "supersede_invalidate"})
                            and r.get("ep_state") == "systematic_content",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / "outputs"))
    args = ap.parse_args()
    out = Path(args.out)
    (out / "tables").mkdir(parents=True, exist_ok=True)
    (out / "latex").mkdir(parents=True, exist_ok=True)
    numbers = {}

    cohort = rows("cohort.csv")
    flow = json.loads((DATA / "flow.json").read_text())
    included = sorted(r["public_id"] for r in cohort if r["decision"] == "include")
    stratum = {r["public_id"]: r["selection_stratum"] for r in cohort}
    numbers.update({
        "records_screened": flow["records_screened"], "records_excluded_ta": flow["records_excluded_at_title_abstract"],
        "records_advanced": flow["records_advanced"], "advances_outside_cohort": flow["advances_outside_cohort"],
        "ta_include": flow["title_abstract_decisions"]["include"], "ta_uncertain": flow["title_abstract_decisions"]["uncertain"],
        "ta_by_model": flow["title_abstract_decision_origin"].get("gpt-6.1-terra", 0),
        "ta_by_rule": flow["title_abstract_decision_origin"].get("deterministic_abstract_rule", 0),
        "assessed": len(cohort), "included": len(included),
        "excluded": sum(r["decision"] == "exclude" for r in cohort),
        "unresolved": sum(r["decision"] == "uncertain" for r in cohort),
        "historical": flow["historical_reused"], "refreshed": flow["advances_selected_new"],
        "overlap": flow["advances_in_historical_arm"],
        "year_2026": sum(r["release_year"] == "2026" for r in cohort if r["decision"] == "include"),
        "year_2025": sum(r["release_year"] == "2025" for r in cohort if r["decision"] == "include"),
        "year_2023_2024": sum(r["release_year"] in {"2023", "2024"} for r in cohort if r["decision"] == "include"),
        "year_unknown": sum(r["release_year"] == "" for r in cohort if r["decision"] == "include"),
        "host_arxiv": sum(r["source_host"] == "arxiv" for r in cohort if r["decision"] == "include"),
    })
    known = rows("known_item_check.csv")
    numbers["known_total"] = len(known)
    numbers["known_in_ledger"] = sum(r["in_screening_ledger"] == "yes" for r in known)
    numbers["known_ta_include"] = sum(r["title_abstract_decision"] == "include" for r in known)
    numbers["known_in_cohort"] = sum(r["in_bounded_cohort"] == "yes" for r in known)
    strata_groups = {"owner_reuse": "historical", "ta_priority": "prioritized"}
    group = {p: strata_groups.get(stratum[p], "unclear_sample") for p in included}
    numbers["n_historical_incl"] = sum(g == "historical" for g in group.values())
    numbers["n_prioritized_incl"] = sum(g == "prioritized" for g in group.values())
    numbers["n_unclear_incl"] = sum(g == "unclear_sample" for g in group.values())

    # --- original frozen map
    codes, orig_table, inter, n_scope, n_method = original_map(included)
    write_csv(out / "tables" / "original_map_codes.csv", orig_table)
    get = {(r["field"], r["value"]): r for r in orig_table}
    numbers["orig_anchors"] = len(rows("original_anchors.csv"))
    numbers.update({
        "orig_admission": get[("operations", "add")]["all"], "orig_update": get[("operations", "update_supersede")]["all"],
        "orig_delete": get[("operations", "delete_forget")]["all"], "orig_rollback": get[("operations", "rollback")]["all"],
        "orig_qa": get[("evaluation_modes", "downstream_qa")]["all"],
        "orig_qa_eval": get[("evaluation_modes", "downstream_qa")]["evaluated_label"],
        "orig_state": get[("evaluation_modes", "memory_state_inspection")]["all"],
        "orig_state_eval": get[("evaluation_modes", "memory_state_inspection")]["evaluated_label"],
        "orig_update_and_state": len(inter), "scope_subset": n_scope, "method_subset": n_method,
        "orig_clarification_uncoded": get[("clarification", "before_write_clarification")]["field_uncoded"],
    })

    # --- repeat extraction
    overall, by_kind, per_field, rep_stats = repeat_extraction()
    total = sum(overall.values())
    numbers.update({
        "rep_comparisons": total, "rep_different": overall["different"], "rep_exact": overall["exact"],
        "rep_both_uncoded": overall["both_uncoded"],
        "rep_different_pct": round(100 * overall["different"] / total, 1),
        "rep_freetext_comparisons": sum(v for (k, _), v in by_kind.items() if k == "free_text"),
        "rep_freetext_different": by_kind[("free_text", "different")],
        "rep_categorical_comparisons": sum(v for (k, _), v in by_kind.items() if k == "categorical"),
        "rep_categorical_different": by_kind[("categorical", "different")],
    })
    write_csv(out / "tables" / "repeat_extraction_per_field.csv",
              [{"field": f, **{k: c.get(k, 0) for k in ("exact", "different", "both_uncoded")}} for f, c in per_field.items()])
    write_csv(out / "tables" / "repeat_extraction_per_code.csv", rep_stats)
    for s in rep_stats:
        key = s["item"].replace(".", "_")
        numbers[f"rep_kappa_{key}"] = s["kappa"]

    # --- verification (V1), replicate and adjudication
    v1 = load_v1("verification_v1.csv")
    numbers["v1_coded"] = len(v1)
    if len(v1) == len(included):
        final, changes = apply_adjudication(v1)
        numbers["adjudication_changes"] = len(changes)
        write_csv(out / "tables" / "adjudication_changes.csv", changes, ["public_id", "item", "from", "to"])
        if (DATA / "adjudication.csv").exists():
            adj = rows("adjudication.csv")
            numbers["adjudication_cases"] = len(adj)
            summary = defaultdict(lambda: {"cases": 0, "upheld": 0, "changed": 0})
            for r in adj:
                s = summary[r["case_type"]]
                s["cases"] += 1
                same = r["final_value"].strip().lower() == r["v1_value"].strip().lower()
                s["upheld" if same else "changed"] += 1
            write_csv(out / "tables" / "adjudication_summary.csv",
                      [{"item": k, **v} for k, v in sorted(summary.items())], ["item", "cases", "upheld", "changed"])
        analyze_final(final, v1, codes, included, group, numbers, out)
        if (DATA / "human_review.csv").exists():
            analyze_human(numbers, out)
        rep2 = load_v1("verification_v1_replicate.csv")
        if rep2:
            analyze_replicate(v1, rep2, numbers, out)
    (out / "numbers.json").write_text(json.dumps(numbers, indent=1, sort_keys=True))
    write_latex(numbers, orig_table, rep_stats, out)
    print(json.dumps({k: numbers[k] for k in sorted(numbers) if not k.startswith("rep_kappa")}, indent=0)[:4000])


def analyze_final(final, v1, codes, included, group, numbers, out):
    F = {p: mapped_v1(final[p]) for p in included}
    ladder = {p: ladder_level(final[p]) for p in included}
    lc = Counter(ladder.values())
    numbers["fin_orig_inter_state"] = sum(1 for p in included if mapped_original(codes, p)["update_and_state"]
                                          and ladder[p] == "L5_state")
    numbers["fin_orig_inter_change_eval"] = sum(1 for p in included if mapped_original(codes, p)["update_and_state"]
                                                and ladder[p] in {"L3_behavior", "L4_retrieval", "L5_state"})
    numbers["fin_state_outside_orig_inter"] = sum(1 for p in included if not mapped_original(codes, p)["update_and_state"]
                                                  and ladder[p] == "L5_state")
    numbers["fin_change_eval_run"] = sum(1 for p in included if ladder[p] in {"L3_behavior", "L4_retrieval", "L5_state"}
                                         and final[p]["revision_status"] in {"implemented", "benchmark_target"})
    numbers["fin_state_eval_run"] = sum(1 for p in included if ladder[p] == "L5_state"
                                        and final[p]["revision_status"] in {"implemented", "benchmark_target"})
    numbers["fin_change_eval_pct_of_run"] = round(100 * sum(1 for p in included if ladder[p] in
                                                  {"L3_behavior", "L4_retrieval", "L5_state"}
                                                  and final[p]["revision_status"] in {"implemented", "benchmark_target"})
                                                  / max(1, sum(final[p]["revision_status"] in {"implemented", "benchmark_target"}
                                                               for p in included)))
    for k in LADDER_LABELS:
        numbers[f"ladder_{k}"] = lc.get(k, 0)
    numbers["fin_empirical"] = sum(final[p]["empirical_evaluation"] == "yes" for p in included)
    numbers["fin_write"] = sum(F[p]["write"] for p in included)
    numbers["fin_write_implemented"] = sum(final[p]["write_status"] in {"implemented", "evaluated_isolated"} for p in included)
    numbers["fin_write_isolated"] = sum(final[p]["write_status"] == "evaluated_isolated" for p in included)
    numbers["fin_revision_any"] = sum(F[p]["revision_any"] for p in included)
    numbers["fin_revision_described"] = sum(final[p]["revision_status"] == "described" for p in included)
    numbers["fin_revision_implemented"] = sum(final[p]["revision_status"] == "implemented" for p in included)
    numbers["fin_revision_benchmark"] = sum(final[p]["revision_status"] == "benchmark_target" for p in included)
    numbers["fin_revision_run"] = numbers["fin_revision_implemented"] + numbers["fin_revision_benchmark"]
    tcount = Counter(t for p in included if F[p]["revision_any"] for t in split(final[p]["revision_types"]))
    for t in ("update_overwrite", "supersede_invalidate", "delete_correction", "evict_prune_decay",
              "merge_consolidate", "rollback_restore", "other"):
        numbers[f"fin_type_{t}"] = tcount.get(t, 0)
    trig = Counter(t for p in included if F[p]["revision_any"] for t in split(final[p]["revision_trigger"]))
    for t in ("new_or_conflicting_information", "user_or_policy_request", "maintenance", "unclear"):
        numbers[f"fin_trigger_{t}"] = trig.get(t, 0)
    numbers["fin_trigger_info_change_run"] = sum(
        1 for p in included if final[p]["revision_status"] in {"implemented", "benchmark_target"}
        and "new_or_conflicting_information" in split(final[p]["revision_trigger"]))
    for key in ("downstream_qa", "task_outcome", "retrieval", "state_systematic", "state_any_observation",
                "revision_eval_any", "revision_eval_state", "update_and_state", "revision_update", "revision_delete"):
        numbers[f"fin_{key}"] = sum(F[p][key] for p in included)
    sc = Counter(final[p]["ep_state"] for p in included)
    for k in ("none", "size_or_cost_only", "case_study_only", "systematic_content"):
        numbers[f"fin_state_{k}"] = sc.get(k, 0)
    numbers["fin_outcome_any"] = sum(F[p]["downstream_qa"] or F[p]["task_outcome"] for p in included)
    numbers["fin_outcome_only"] = sum((F[p]["downstream_qa"] or F[p]["task_outcome"]) and not F[p]["retrieval"]
                                      and final[p]["ep_state"] != "systematic_content" for p in included)
    numbers["fin_aggregated_only"] = sum(final[p]["revision_eval_aggregated_only"] == "yes"
                                         and ladder[p] in {"L2_not_evaluated"} for p in included)
    run = [p for p in included if final[p]["revision_status"] in {"implemented", "benchmark_target"}]
    numbers["fin_run_with_state_systematic"] = sum(final[p]["ep_state"] == "systematic_content" for p in run)
    combos = Counter("+".join(sorted(split(final[p]["revision_eval_levels"]))) for p in included
                     if split(final[p]["revision_eval_levels"]))
    for k, v in combos.items():
        numbers["combo_" + k.replace("+", "_")] = v
    numbers["fin_state_with_behavior"] = sum({"state", "behavior"} <= split(final[p]["revision_eval_levels"]) for p in included)
    numbers["fin_state_without_behavior"] = numbers["fin_level_state"] if False else sum(
        "state" in split(final[p]["revision_eval_levels"]) and "behavior" not in split(final[p]["revision_eval_levels"])
        for p in included)
    levels = Counter(l for p in included for l in split(final[p]["revision_eval_levels"]))
    for l in ("behavior", "retrieval", "state"):
        numbers[f"fin_level_{l}"] = levels.get(l, 0)
    numbers["fin_state_and_behavior"] = sum({"state", "behavior"} <= split(final[p]["revision_eval_levels"]) for p in included)
    # change-case evaluation in reports whose own system does not revise stored items (e.g. append-only designs)
    numbers["fin_change_eval_without_revision"] = sum(
        1 for p in included if split(final[p]["revision_eval_levels"]) and final[p]["revision_status"] not in REV_PRESENT)
    numbers["fin_change_eval_with_revision"] = numbers["fin_revision_eval_any"] - numbers["fin_change_eval_without_revision"]
    numbers["fin_state_eval_with_revision"] = sum(
        1 for p in included if "state" in split(final[p]["revision_eval_levels"]) and final[p]["revision_status"] in REV_PRESENT)

    # ladder by stratum
    strata_rows = []
    for g in ("historical", "prioritized", "unclear_sample"):
        ps = [p for p in included if group[p] == g]
        row = {"stratum": g, "n": len(ps)}
        for k in LADDER_LABELS:
            row[k] = sum(ladder[p] == k for p in ps)
        row["state_systematic"] = sum(F[p]["state_systematic"] for p in ps)
        row["downstream_qa"] = sum(F[p]["downstream_qa"] for p in ps)
        strata_rows.append(row)
    write_csv(out / "tables" / "ladder_by_stratum.csv", strata_rows)
    for r in strata_rows:
        for k in ("n", "L5_state", "L3_behavior", "L4_retrieval", "L2_not_evaluated", "state_systematic", "downstream_qa"):
            numbers[f"stratum_{r['stratum']}_{k}"] = r[k]

    # per-report final matrix
    matrix = []
    for p in included:
        matrix.append({"public_id": p, "selection_group": group[p], "ladder": ladder[p],
                       **{k: final[p].get(k, "") for k in ("contribution_role", "write_status", "revision_status",
                                                           "revision_types", "revision_trigger", "empirical_evaluation",
                                                           "ep_downstream_qa", "ep_task_outcome", "ep_retrieval",
                                                           "ep_state", "revision_eval_levels",
                                                           "revision_eval_aggregated_only")}})
    write_csv(out / "tables" / "final_matrix.csv", matrix)

    # original vs V1 (pre-adjudication) agreement, n = 142
    agree_rows = []
    for item, label in (("write", "Writing present"), ("revision_update", "Update/supersession present"),
                        ("revision_delete", "Deletion/forgetting present"), ("downstream_qa", "Downstream QA used"),
                        ("state_inspection", "State inspection (orig) vs systematic state (V1)"),
                        ("update_and_state", "Update and state inspection co-coded")):
        v1key = "state_systematic" if item == "state_inspection" else item
        pairs = [(mapped_original(codes, p)[item], mapped_v1(v1[p])[v1key]) for p in included]
        agree_rows.append(agreement(pairs, label))
    pairs = [(mapped_original(codes, p)["state_inspection"], mapped_v1(v1[p])["state_any_observation"]) for p in included]
    agree_rows.append(agreement(pairs, "State inspection (orig) vs any stored-content observation (V1)"))
    pairs = [(mapped_original(codes, p)["update_and_state"], mapped_v1(v1[p])["revision_eval_state"]) for p in included]
    agree_rows.append(agreement(pairs, "Update and state co-coded (orig) vs state-level revision evaluation (V1)"))
    write_csv(out / "tables" / "original_vs_v1_agreement.csv", agree_rows)
    for r in agree_rows:
        pass
    numbers["ov_write_kappa"] = agree_rows[0]["kappa"]
    numbers["ov_update_kappa"] = agree_rows[1]["kappa"]
    numbers["ov_qa_kappa"] = agree_rows[3]["kappa"]
    numbers["ov_state_kappa"] = agree_rows[4]["kappa"]
    numbers["ov_state_both"] = agree_rows[4]["both"]
    numbers["ov_state_orig_only"] = agree_rows[4]["first_only"]
    numbers["ov_state_v1_only"] = agree_rows[4]["second_only"]
    numbers["ov_inter_both"] = agree_rows[-1]["both"]
    numbers["ov_inter_orig_only"] = agree_rows[-1]["first_only"]
    numbers["ov_inter_v1_only"] = agree_rows[-1]["second_only"]
    numbers["v1_pre_revision_eval_state"] = sum(mapped_v1(v1[p])["revision_eval_state"] for p in included)
    numbers["v1_pre_state_systematic"] = sum(mapped_v1(v1[p])["state_systematic"] for p in included)
    numbers["v1_pre_qa"] = sum(mapped_v1(v1[p])["downstream_qa"] for p in included)
    numbers["v1_low_confidence"] = sum(v1[p].get("confidence") == "low" for p in included)
    numbers["v1_medium_confidence"] = sum(v1[p].get("confidence") == "medium" for p in included)

    sct = {r["public_id"]: r["check_type"] for r in rows("state_check_types.csv")} if (DATA / "state_check_types.csv").exists() else {}
    sys_ids = {p for p in included if final[p]["ep_state"] == "systematic_content"}
    assert not sct or set(sct) == sys_ids, ("state check types must cover exactly the systematic set", set(sct) ^ sys_ids)
    for k, v in Counter(sct.values()).items():
        numbers[f"statecheck_{k}"] = v
    if (DATA / "change_eval_sources.csv").exists():
        ces = {r["public_id"]: r["change_case_source"] for r in rows("change_eval_sources.csv")}
        lower = {p for p in included if ladder[p] in {"L3_behavior", "L4_retrieval"}}
        assert set(ces) == lower, ("change-case sources must cover exactly L3/L4", set(ces) ^ lower)
        for k, v in Counter(ces.values()).items():
            numbers[f"ccsource_{k}"] = v
    # evidence maturity by lifecycle operation (verified codes only)
    life = []
    ops = [("Writing / admission", None), ("Update or overwrite", "update_overwrite"),
           ("Supersede / invalidate", "supersede_invalidate"), ("Delete for correction", "delete_correction"),
           ("Evict / prune / decay", "evict_prune_decay"), ("Merge / consolidate", "merge_consolidate"),
           ("Rollback / restore", "rollback_restore"), ("Any revision", "*")]
    for label, t in ops:
        if t is None:
            ps = [p for p in included if final[p]["write_status"] in WRITE_PRESENT]
            desc = sum(final[p]["write_status"] == "described" for p in ps)
            iso = sum(final[p]["write_status"] == "evaluated_isolated" for p in ps)
            life.append({"operation": label, "reports": len(ps), "described_only": desc, "run": len(ps) - desc,
                         "change_case_eval": "--", "state_level": "--", "isolated_eval": iso})
            continue
        ps = [p for p in included if final[p]["revision_status"] in REV_PRESENT
              and (t == "*" or t in split(final[p]["revision_types"]))]
        desc = sum(final[p]["revision_status"] == "described" for p in ps)
        run = [p for p in ps if final[p]["revision_status"] != "described"]
        life.append({"operation": label, "reports": len(ps), "described_only": desc, "run": len(run),
                     "change_case_eval": sum(ladder[p] in {"L3_behavior", "L4_retrieval", "L5_state"} for p in run),
                     "state_level": sum(ladder[p] == "L5_state" for p in run), "isolated_eval": "--"})
    write_csv(out / "tables" / "lifecycle_maturity.csv", life)
    keys = {"Supersede / invalidate": "supersede", "Delete for correction": "delete",
            "Update or overwrite": "update", "Merge / consolidate": "merge"}
    for r in life:
        if r["operation"] in keys:
            k = keys[r["operation"]]
            numbers[f"life_{k}_run"] = r["run"]
            numbers[f"life_{k}_change"] = r["change_case_eval"]
            numbers[f"life_{k}_state"] = r["state_level"]
    figure_ladder(lc, numbers, out)


def analyze_replicate(v1, rep2, numbers, out):
    ids = sorted(set(v1) & set(rep2))
    numbers["r2_n"] = len(ids)
    res = []
    for key, label in (("write", "Writing present"), ("revision_any", "Revision present"),
                       ("revision_update", "Update/supersession present"), ("downstream_qa", "Downstream QA used"),
                       ("task_outcome", "Task outcome used"), ("retrieval", "Retrieval scored"),
                       ("state_systematic", "Systematic state inspection"),
                       ("revision_eval_any", "Revision-specific evaluation"),
                       ("revision_eval_state", "State-level revision evaluation")):
        pairs = [(mapped_v1(v1[p])[key], mapped_v1(rep2[p])[key]) for p in ids]
        res.append(agreement(pairs, label))
    pairs = [(ladder_level(v1[p]), ladder_level(rep2[p])) for p in ids]
    res.append(agreement(pairs, "Ladder level (6 categories)", nominal=True))
    pairs = [(v1[p]["ep_state"], rep2[p]["ep_state"]) for p in ids]
    res.append(agreement(pairs, "State observation (4 categories)", nominal=True))
    write_csv(out / "tables" / "replicate_agreement.csv", res,
              ["item", "n", "both", "first_only", "second_only", "neither", "first_pos", "second_pos", "agree",
               "raw_agreement", "positive_agreement", "negative_agreement", "kappa", "kappa_ci_low", "kappa_ci_high"])
    for r in res:
        key = r["item"].split(" (")[0].lower().replace(" ", "_").replace("/", "_").replace("-", "_")
        numbers[f"r2_{key}_kappa"] = r["kappa"]
        numbers[f"r2_{key}_agree"] = r["raw_agreement"]


def analyze_human(numbers, out):
    """Independent human second reviewer vs the AI-adjudicated codes as they stood when the packet was made."""
    hr = rows("human_review.csv")

    def norm(v):
        v = (v or "").strip().lower().replace(";", "|").replace(",", "|").replace(" ", "")
        return "|".join(sorted(x for x in v.split("|") if x and x != "none"))

    def rec(r, who):
        return {"revision_status": r[f"{who}_revision_status"].strip().lower(),
                "ep_downstream_qa": r[f"{who}_ep_downstream_qa"].strip().lower(),
                "ep_retrieval": r[f"{who}_ep_retrieval"].strip().lower(),
                "ep_state": r[f"{who}_ep_state"].strip().lower(),
                "revision_eval_levels": norm(r[f"{who}_revision_eval_levels"])}
    H = [rec(r, "h") for r in hr]
    A = [rec(r, "ai") for r in hr]
    tiers = [r["tier"] for r in hr]
    items = [
        ("Revision present", lambda x: x["revision_status"] in REV_PRESENT, False),
        ("Revision status (4 classes)", lambda x: x["revision_status"], True),
        ("Downstream QA used", lambda x: x["ep_downstream_qa"] == "yes", False),
        ("Retrieval scored", lambda x: x["ep_retrieval"] == "yes", False),
        ("Systematic state inspection", lambda x: x["ep_state"] == "systematic_content", False),
        ("State observation (4 classes)", lambda x: x["ep_state"], True),
        ("Change-case evaluation", lambda x: bool(split(x["revision_eval_levels"])), False),
        ("Stored-state change eval.", lambda x: "state" in split(x["revision_eval_levels"]), False),
        ("Change-case levels (exact set)", lambda x: x["revision_eval_levels"] or "none", True),
        ("Ladder level (6 categories)", ladder_level, True),
    ]
    res = []
    for label, f, nominal in items:
        pairs = [(f(a), f(h)) for a, h in zip(A, H)]
        r = agreement(pairs, label, nominal=nominal)
        res.append(r)
        key = label.split(" (")[0].lower().replace(" ", "_").replace(".", "").replace("-", "_")
        numbers[f"hr_{key}_kappa"] = r["kappa"]
        numbers[f"hr_{key}_agree"] = r["raw_agreement"]
    write_csv(out / "tables" / "human_agreement.csv", res,
              ["item", "n", "both", "first_only", "second_only", "neither", "first_pos", "second_pos", "agree",
               "raw_agreement", "positive_agreement", "negative_agreement", "kappa", "kappa_ci_low", "kappa_ci_high"])
    ks = [r["kappa"] for r in res if r["kappa"] is not None]
    numbers["hr_kappa_min"] = min(ks)
    numbers["hr_kappa_max"] = max(ks)
    adj = rows("adjudication.csv") if (DATA / "adjudication.csv").exists() else []
    hr_adj = [r for r in adj if r["case_type"] == "disagreement with independent human reviewer"]
    numbers["hr_adopted"] = sum(r["final_value"].strip().lower() != r["v1_value"].strip().lower() for r in hr_adj)
    numbers["hr_kept"] = len(hr_adj) - numbers["hr_adopted"]
    numbers["hr_n"] = len(hr)
    numbers["hr_tier1_n"] = sum(t == "1-headline" for t in tiers)
    numbers["hr_ai_state_positive"] = sum("state" in split(a["revision_eval_levels"]) for a in A)
    numbers["hr_state_confirmed"] = sum("state" in split(a["revision_eval_levels"]) and "state" in split(h["revision_eval_levels"])
                                        for a, h in zip(A, H))
    numbers["hr_disagreement_rows"] = sum(any(a[k] != h[k] for k in a) for a, h in zip(A, H))
    numbers["hr_disagreement_cells"] = sum(a[k] != h[k] for a, h in zip(A, H) for k in a)


def figure_ladder(lc, numbers, out):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; figure skipped")
        return
    order = ["L0_absent", "L1_described_only", "L2_not_evaluated", "L3_behavior", "L4_retrieval", "L5_state"]
    labels = [LADDER_LABELS[k] for k in order]
    vals = [lc.get(k, 0) for k in order]
    colors = ["#c9c9c9", "#b3b3b3", "#8c8c8c", "#9ecae1", "#4292c6", "#08519c"]
    fig, ax = plt.subplots(figsize=(3.35, 1.85))
    y = list(range(len(order)))[::-1]
    ax.barh(y, vals, color=colors, height=0.68)
    for yi, v in zip(y, vals):
        ax.text(v + 1.2, yi, str(v), va="center", fontsize=7)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=7)
    ax.set_xlabel(f"Included reports (n = {sum(vals)})", fontsize=7)
    ax.tick_params(axis="x", labelsize=7)
    ax.set_xlim(0, max(vals) * 1.18)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout(pad=0.3)
    (out / "figures").mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "figures" / "revision_ladder.pdf")
    plt.close(fig)


def write_latex(numbers, orig_table, rep_stats, out):
    def macro(name):
        return "N" + "".join(part.capitalize() for part in name.replace("-", "_").split("_"))

    lines = []
    for k, v in sorted(numbers.items()):
        if v is None:
            v = "n/a"
        elif isinstance(v, float):
            v = f"{v:.2f}"
        elif isinstance(v, int):
            v = f"{v:,}"
        name = macro(k).replace("0", "Zero").replace("1", "One").replace("2", "Two").replace("3", "Three") \
            .replace("4", "Four").replace("5", "Five").replace("6", "Six").replace("7", "Seven") \
            .replace("8", "Eight").replace("9", "Nine")
        lines.append(f"\\newcommand{{\\{name}}}{{{v}}}")
    (out / "latex" / "numbers.tex").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
