"""Write the LaTeX tables and appendix used by the manuscript from reproduce.py outputs.

Usage: python make_tables.py [--outputs ../outputs] [--latex-out ../outputs/latex]
Run after reproduce.py. Writes tables.tex (main-text tables) and appendix.tex.
"""
import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"


def rows(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tex(s):
    s = str(s)
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"),
                 ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\^{}")):
        s = s.replace(a, b)
    return s


def short(title, n=58):
    title = re.sub(r"\s+", " ", title).strip()
    return title if len(title) <= n else title[: n - 1].rstrip() + "…"


def ident(url):
    m = re.search(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", url)
    if m:
        return "arXiv " + m.group(1)
    m = re.search(r"aclanthology\.org/([\w.\-]+?)(?:\.pdf|/|$)", url)
    if m:
        return "ACL " + m.group(1)
    m = re.search(r"doi\.org/(10\.[^\s?#]+)", url)
    if m:
        return "doi " + m.group(1)
    host = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
    return host


def fmt_k(rec):
    if not rec:
        return "--"
    pos = f"{rec['first_pos']}/{rec['second_pos']}" if rec.get("first_pos") not in (None, "") else ""
    if rec.get("kappa") in (None, "", "None"):
        return f"n/a ({pos})" if pos else "--"
    k = float(rec["kappa"])
    return f"{k:.2f} ({pos})" if pos else f"{k:.2f}"


def reliability_table(out):
    rep = {r["item"]: r for r in rows(out / "tables" / "repeat_extraction_per_code.csv")}
    ov_path = out / "tables" / "original_vs_v1_agreement.csv"
    ov = {r["item"]: r for r in rows(ov_path)} if ov_path.exists() else {}
    r2_path = out / "tables" / "replicate_agreement.csv"
    r2 = {r["item"]: r for r in rows(r2_path)} if r2_path.exists() else {}
    n_r2 = next(iter(r2.values()))["n"] if r2 else "--"
    hp = out / "tables" / "human_agreement.csv"
    hu = {r["item"]: r for r in rows(hp)} if hp.exists() else {}
    hmap = {"Writing present": None, "Update/supersession present": "Revision present", "Downstream QA used": "Downstream QA used",
            "State inspection$^{a}$": "Systematic state inspection", "Change-case evaluation": "Change-case evaluation",
            "Stored-state change eval.$^{b}$": "Stored-state change eval.", "Ladder level (6 classes)": "Ladder level (6 categories)"}
    spec = [
        ("Writing present", "operations.add", "Writing present", "Writing present"),
        ("Update/supersession present", "operations.update_supersede", "Update/supersession present",
         "Update/supersession present"),
        ("Downstream QA used", "evaluation_modes.downstream_qa", "Downstream QA used", "Downstream QA used"),
        ("State inspection$^{a}$", "evaluation_modes.memory_state_inspection",
         "State inspection (orig) vs systematic state (V1)", "Systematic state inspection"),
        ("Change-case evaluation", None, None, "Revision-specific evaluation"),
        ("Stored-state change eval.$^{b}$", None,
         "Update and state co-coded (orig) vs state-level revision evaluation (V1)", "State-level revision evaluation"),
        ("Ladder level (6 classes)", None, None, "Ladder level (6 categories)"),
    ]
    lines = [r"\newcommand{\TabReliability}{%", r"\begin{table}[t]", r"\centering\footnotesize\setlength{\tabcolsep}{1.8pt}",
             r"\caption{Agreement between codings: Cohen's $\kappa$ (positives coded by the first/second coding). Raw agreement and bootstrap intervals: Table~\ref{tab:agree_full}. (1) Original extraction vs.\ repeat "
             r"extraction, original codebook, $n=29$. (2) Original extraction vs.\ blinded verification before "
             r"adjudication, $n=142$. (3) Verification coder vs.\ independent second coder, verification codebook, "
             rf"$n={n_r2}$; both are AI coders of one model family. (4) Verification codes (before reconciliation) vs.\ an independent human reviewer blind to all codes, $n=30$ (10 headline and 20 random reports); in (4) the update row compares revision presence of any type. $^{{a}}$Original code vs.\ systematic inspection. $^{{b}}$In (2): original co-occurrence of "
             r"update and state codes vs.\ stored-state change-case evaluation; n/a: no positive in the sample.}",
             r"\label{tab:reliability}", r"\begin{tabular}{@{}lcccc@{}}", r"\toprule",
             r"Item & (1) & (2) & (3) & (4) \\", r"\midrule"]
    for label, k1, k2, k3 in spec:
        hk = hmap.get(label)
        lines.append(f"{label} & {fmt_k(rep.get(k1)) if k1 else '--'} & {fmt_k(ov.get(k2)) if k2 else '--'} & "
                     f"{fmt_k(r2.get(k3)) if k3 else '--'} & {fmt_k(hu.get(hk)) if hk else '--'} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", "}"]
    return "\n".join(lines)


def lifecycle_table(out):
    path = out / "tables" / "lifecycle_maturity.csv"
    if not path.exists():
        return r"\newcommand{\TabLifecycle}{}"
    lines = [r"\newcommand{\TabLifecycle}{%", r"\begin{table}[t]", r"\centering\footnotesize",
             r"\caption{Evidence maturity by memory operation ($n=142$; verified codes after adjudication). "
             r"A report can document several operations. Run: implemented in a running system or required by a "
             r"benchmark. Change-case and state count only reports that run the operation: evaluated on cases with an information change, and the stored record inspected after the change. For writing, the last column counts evaluations that isolate writing.}",
             r"\label{tab:lifecycle}", r"\begin{tabular}{@{}lrrrrr@{}}", r"\toprule",
             r"Operation & Reports & Described & Run & Change-case & State \\", r"\midrule"]
    for r in rows(path):
        last = r["isolated_eval"] if r["operation"].startswith("Writing") else r["state_level"]
        cc = r["change_case_eval"]
        if r["operation"] == "Any revision":
            lines.append(r"\midrule")
        lines.append(f"{r['operation']} & {r['reports']} & {r['described_only']} & {r['run']} & {cc} & {last} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", "}"]
    return "\n".join(lines)


def state_examples_table():
    path = DATA / "state_examples.csv"
    if not path.exists():
        return r"\newcommand{\TabStateExamples}{}"
    ex = rows(path)
    lines = [r"\newcommand{\TabStateExamples}{%", r"\begin{table}[t]", r"\centering\footnotesize",
             r"\caption{Reports that inspect the stored state after an information change (level L5). "
             r"Pages are physical PDF pages of the coded version.}", r"\label{tab:state}",
             r"\begin{tabularx}{\columnwidth}{@{}l>{\raggedright\arraybackslash}X r@{}}", r"\toprule",
             r"Report & Change and state check & p. \\", r"\midrule"]
    for r in ex:
        lines.append(f"{r['citation']} & {tex(r['what'])} & {tex(r['pages'])} \\\\")
    lines += [r"\bottomrule", r"\end{tabularx}", r"\end{table}", "}"]
    return "\n".join(lines)


LADDER_SHORT = {"L0_absent": "L0", "L1_described_only": "L1", "L2_not_evaluated": "L2",
                "L3_behavior": "L3", "L4_retrieval": "L4", "L5_state": "L5"}
STRATUM = {"historical": "H", "prioritized": "P", "unclear_sample": "U"}
REVS = {"absent": "--", "described": "D", "implemented": "I", "benchmark_target": "B"}


def appendix(out, numbers):
    cohort = {r["public_id"]: r for r in rows(DATA / "cohort.csv")}
    parts = []
    # A. flow and strata
    flow = json.loads((DATA / "flow.json").read_text())
    sd = flow["strata_by_decision"]

    def sdc(stratum, dec):
        return sd.get(f"{stratum}|{dec}", 0)
    strata = [("Historical author inclusions", ["owner_reuse"]), ("Ranked title/abstract inclusions", ["ta_priority"]),
              ("Unclear, sampled (with abstract)", ["unclear_rank_band_1", "unclear_rank_band_2", "unclear_rank_band_3"]),
              ("Unclear, sampled (no abstract)", ["unclear_no_abstract"])]
    parts.append(r"\section{Selection flow and strata}\label{app:flow}")
    parts.append(
        f"The refreshed ledger held {flow['records_screened']:,} title-and-abstract records: "
        f"{flow['records_excluded_at_title_abstract']:,} were excluded and {flow['records_advanced']:,} advanced "
        f"({flow['title_abstract_decisions']['include']:,} include, {flow['title_abstract_decisions']['uncertain']:,} unclear). "
        f"Of the advanced records, {flow['advances_selected_new']} entered the cohort through the refreshed strata, "
        f"{flow['advances_in_historical_arm']} was already in the historical stratum, and "
        f"{flow['advances_outside_cohort']:,} were not assessed. Their archival states were: "
        + "; ".join(f"{tex(k.replace('_', ' ').lower())} {v:,}" for k, v in
                    sorted(flow["outside_cohort_archival_states"].items(), key=lambda kv: -kv[1]))
        + ". Full-text exclusions: two without an eligible LLM agent or assistant, one hardware/KV-cache memory, "
          "one without a primary contribution, one without a memory-change, governance or evaluation focus. "
          "Three reports stayed unresolved and contribute no codes: a speech-interaction framework that keeps "
          "history (memory-object boundary), a multi-pass note-taking method (retained-object boundary) and a "
          "dialogue information-gain metric (agent boundary).")
    parts.append(r"\begin{table}[h]\centering\footnotesize\caption{Dispositions by selection stratum.}\label{tab:strata_disp}"
                 r"\begin{tabular}{@{}lrrrr@{}}\toprule Stratum & $n$ & Incl. & Excl. & Unres. \\\midrule")
    for label, keys in strata:
        inc = sum(sdc(k, "include") for k in keys)
        exc = sum(sdc(k, "exclude") for k in keys)
        unr = sum(sdc(k, "uncertain") for k in keys)
        parts.append(f"{label} & {inc + exc + unr} & {inc} & {exc} & {unr} \\\\")
    parts.append(r"\bottomrule\end{tabular}\end{table}")

    # strata ladder table
    lpath = out / "tables" / "ladder_by_stratum.csv"
    if lpath.exists():
        parts.append(r"\section{Results by stratum}\label{app:strata}")
        parts.append(r"\begin{table}[h]\centering\footnotesize\caption{Ladder level, downstream QA and systematic "
                     r"state inspection by selection stratum (included reports).}\label{tab:strata}"
                     r"\begin{tabular}{@{}lrrrrrrrrr@{}}\toprule Stratum & $n$ & L0 & L1 & L2 & L3 & L4 & L5 & QA & State \\\midrule")
        for r in rows(lpath):
            parts.append(f"{tex(r['stratum'].replace('_', ' '))} & {r['n']} & {r['L0_absent']} & {r['L1_described_only']} & "
                         f"{r['L2_not_evaluated']} & {r['L3_behavior']} & {r['L4_retrieval']} & {r['L5_state']} & "
                         f"{r['downstream_qa']} & {r['state_systematic']} \\\\")
        parts.append(r"\bottomrule\end{tabular}\end{table}")

    # known items
    parts.append(r"\section{Known-item check}\label{app:known}")
    parts.append("We compared the ledger and the cohort with closely related works identified independently "
                 "during the literature check. This checks search sensitivity and shows which prominent works the "
                 "bounded selection left out; it is not a recall estimate.")
    parts.append(r"\begin{table}[h]\centering\scriptsize\caption{Known-item check.}\label{tab:known}"
                 r"\begin{tabularx}{\columnwidth}{@{}>{\raggedright\arraybackslash}Xccc@{}}\toprule "
                 r"Work & Ledger & Title/abstract & Cohort \\\midrule")
    for r in rows(DATA / "known_item_check.csv"):
        parts.append(f"{tex(r['work'])} & {r['in_screening_ledger']} & {r['title_abstract_decision'] or '--'} & "
                     f"{r['in_bounded_cohort']} \\\\")
    parts.append(r"\bottomrule\end{tabularx}\end{table}")

    # codebook summary
    cb = HERE.parent / "codebook" / "CODEBOOK_V1_APPENDIX.tex"
    parts.append(r"\section{Verification codebook (summary)}\label{app:codebook}")
    if cb.exists():
        parts.append(cb.read_text())

    # adjudication summary
    parts.append(r"\section{Adjudication}\label{app:adjudication}")
    adj = out / "tables" / "adjudication_summary.csv"
    if adj.exists():
        parts.append(r"\begin{table}[h]\centering\footnotesize\caption{Adjudicated disagreements between the "
                     r"original extraction and the verification pass, by item.}\label{tab:adj}"
                     r"\begin{tabular}{@{}p{4.2cm}rrr@{}}\toprule Item & Cases & Upheld & Changed \\\midrule")
        for r in rows(adj):
            parts.append(f"{tex(r['item'])} & {r['cases']} & {r['upheld']} & {r['changed']} \\\\")
        parts.append(r"\bottomrule\end{tabular}\end{table}")
    note = HERE.parent / "codebook" / "ADJUDICATION_APPENDIX.tex"
    if note.exists():
        parts.append(note.read_text())

    # full agreement statistics
    parts.append(r"\section{Agreement statistics}\label{app:agree}")
    parts.append(r"\begin{table}[h]\centering\scriptsize\setlength{\tabcolsep}{2.5pt}\caption{Agreement statistics with "
                 r"positives per coding (first/second), raw agreement and Cohen's $\kappa$ with percentile bootstrap 95\% "
                 r"intervals (2,000 resamples, seed 20261128).}\label{tab:agree_full}"
                 r"\begin{tabular}{@{}llrrrl@{}}\toprule Comparison & Item & $n$ & Pos. & Agree & $\kappa$ [95\% CI] \\\midrule")
    for tag, fname in (("(1)", "repeat_extraction_per_code.csv"), ("(2)", "original_vs_v1_agreement.csv"),
                       ("(3)", "replicate_agreement.csv"), ("(4)", "human_agreement.csv")):
        fp = out / "tables" / fname
        if not fp.exists():
            continue
        for r in rows(fp):
            k = r.get("kappa")
            ks = "n/a" if k in (None, "", "None") else f"{float(k):.2f} [{float(r['kappa_ci_low']):.2f}, {float(r['kappa_ci_high']):.2f}]" \
                if r.get("kappa_ci_low") not in (None, "", "None") else f"{float(k):.2f}"
            pos = f"{r['first_pos']}/{r['second_pos']}" if r.get("first_pos") not in (None, "") else "--"
            parts.append(f"{tag} & {tex(short(r['item'], 30))} & {r['n']} & {pos} & {float(r['raw_agreement']):.2f} & {ks} \\\\")
    parts.append(r"\bottomrule\end{tabular}\end{table}")

    # original frozen map (for comparison only)
    om = rows(out / "tables" / "original_map_codes.csv")
    rep = {r["item"]: r for r in rows(out / "tables" / "repeat_extraction_per_code.csv")}
    parts.append(r"\section{Original single-pass map (for comparison)}\label{app:original}")
    parts.append("Counts from the original extraction under the frozen schema, before verification. Only the "
                 "writing, update, downstream-QA and state-inspection codes were re-verified; the others are "
                 "single-pass AI codes and are not used for any claim. $\\kappa$: repeat-extraction agreement "
                 "($n=29$) where estimable.")
    parts.append(r"\begin{table}[h]\centering\scriptsize\caption{Original map codes ($n=142$).}\label{tab:orig}"
                 r"\begin{tabular}{@{}lrrrr@{}}\toprule Code & All & Eval.\ label & Field uncoded & $\kappa$ \\\midrule")
    for r in om:
        k = rep.get(f"{r['field']}.{r['value']}")
        kk = f"{float(k['kappa']):.2f}" if k and k["kappa"] not in ("", "None") else "--"
        parts.append(f"{tex(r['code'])} & {r['all']} & {r['evaluated_label']} & {r['field_uncoded']} & {kk} \\\\")
    parts.append(r"\bottomrule\end{tabular}\end{table}")

    # per-report table
    fm_path = out / "tables" / "final_matrix.csv"
    if fm_path.exists():
        ev = defaultdict(lambda: defaultdict(set))
        for r in rows(DATA / "verification_v1_evidence.csv"):
            ev[r["public_id"]][r["item"]].add(r["page"])
        adj_ev_path = DATA / "adjudication_evidence.csv"
        if adj_ev_path.exists():
            for r in rows(adj_ev_path):
                ev[r["public_id"]][r["item"]].add(r["page"])
        parts.append(r"\onecolumn")
        parts.append(r"\section{Included reports}\label{app:reports}")
        parts.append("Group: H historical, P ranked, U unclear sample. Rev.: D described only, I implemented, "
                     "B benchmark target. Endpoints: Q answers, T task outcome, R retrieval, S systematic state "
                     "inspection (c case study only, z size/cost only). Level: highest ladder level "
                     "(L0 none, L1 described, L2 run but not evaluated, L3 behavior, L4 retrieval, L5 stored state). "
                     "Pages: physical pages of the verification anchors for revision evaluation (or state inspection).")
        parts.append(r"{\scriptsize\begin{longtable}{@{}lp{8.2cm}lccccl@{}}\toprule ID & Report & Identifier & Grp & Rev. & Endp. & Lvl & Pages \\\midrule\endhead")
        for r in rows(fm_path):
            pid = r["public_id"]
            c = cohort[pid]
            endp = "".join(x for x, cond in (("Q", r["ep_downstream_qa"] == "yes"), ("T", r["ep_task_outcome"] == "yes"),
                                             ("R", r["ep_retrieval"] == "yes")) if cond)
            endp += {"systematic_content": "S", "case_study_only": "c", "size_or_cost_only": "z"}.get(r["ep_state"], "")
            pages = sorted(ev[pid].get("revision_eval") or ev[pid].get("ep_state") or set(), key=lambda p: int(p) if str(p).isdigit() else 0)
            parts.append(f"{pid} & {tex(short(c['title'], 75))} & {tex(ident(c['source_url']))} & {STRATUM[r['selection_group']]} & "
                         f"{REVS.get(r['revision_status'], '?')} & {endp or '--'} & {LADDER_SHORT[r['ladder']]} & "
                         f"{','.join(map(str, pages[:3])) or '--'} \\\\")
        parts.append(r"\bottomrule\end{longtable}}")
    return "\n\n".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outputs", default=str(HERE.parent / "outputs"))
    ap.add_argument("--latex-out", default=None)
    args = ap.parse_args()
    out = Path(args.outputs)
    lat = Path(args.latex_out) if args.latex_out else out / "latex"
    lat.mkdir(parents=True, exist_ok=True)
    numbers = json.loads((out / "numbers.json").read_text())
    (lat / "tables.tex").write_text(reliability_table(out) + "\n\n" + state_examples_table() + "\n\n" + lifecycle_table(out) + "\n")
    (lat / "appendix.tex").write_text(appendix(out, numbers) + "\n")
    print("wrote", lat / "tables.tex", lat / "appendix.tex")


if __name__ == "__main__":
    main()
