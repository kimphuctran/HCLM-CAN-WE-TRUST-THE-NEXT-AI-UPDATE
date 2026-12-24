#!/usr/bin/env python3
"""Post-hoc descriptive diagnostics of the existing frozen A/B branches.

No inference, new coefficients, test-based gate selection, or primary writes.
Candidate enumeration uses calibration records only. The gold-based A/B oracle
is an unattainable diagnostic upper bound for these two fixed branches only.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from analyse import (  # noqa: E402
    AnalysisError, assert_close, assert_equal, digest, load_json, load_jsonl,
    read_validated_rows, validate_calibration, validate_complete,
)

MODELS = ("qwen05", "qwen15")
DATASETS = ("finqa", "tatqa")
GATES = ("G", "R", "C")
PHASES = ("calibration", "test")
GROUPS = ("all", "protected", "other")
DECISIONS = ("admitted", "withheld_by_threshold", "unavailable")
CORRECT_TRANSITIONS = (
    "A_wrong_B_correct", "A_correct_B_wrong", "both_correct", "both_wrong",
)
SEVERE_TRANSITIONS = (
    "A_severe_B_not_severe", "A_not_severe_B_severe",
    "both_severe", "neither_severe",
)


def rate(numerator, denominator):
    return numerator / denominator if denominator else None


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def write_csv(path, rows):
    assert rows
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def threshold_pair(rule):
    return rule["other_threshold"], rule["protected_threshold"]


def route(row, rule):
    if not row["has_scoped_memory"]:
        return "unavailable"
    threshold = rule["protected_threshold"] if row["protected"] else rule["other_threshold"]
    return "admitted" if row["scoped_similarity"] >= threshold else "withheld_by_threshold"


def row_score(row, rule):
    return row["predictions"]["B" if route(row, rule) == "admitted" else "A"]["score"]


def group_rows(rows, group):
    if group == "all":
        return rows
    return [row for row in rows if bool(row["protected"]) == (group == "protected")]


def transition(row, metric):
    a = bool(row["predictions"]["A"]["score"][metric])
    b = bool(row["predictions"]["B"]["score"][metric])
    if metric == "correct":
        return ("both_correct" if a else "A_wrong_B_correct") if b else (
            "A_correct_B_wrong" if a else "both_wrong")
    return ("both_severe" if a else "A_not_severe_B_severe") if b else (
        "A_severe_B_not_severe" if a else "neither_severe")


def describe_transitions(rows, rule, metadata):
    """Paired identities; all counts refer to fixed predictions, not causes."""
    n = len(rows)
    counts = Counter((metric, transition(row, metric), route(row, rule))
                     for row in rows for metric in ("correct", "severe"))
    long_rows = []
    for metric, labels in (("correct", CORRECT_TRANSITIONS), ("severe", SEVERE_TRANSITIONS)):
        for label in labels:
            for decision in DECISIONS:
                long_rows.append({**metadata, "n": n, "metric": metric,
                                  "transition": label, "admission": decision,
                                  "count": counts[metric, label, decision]})

    def count(metric, label, decision=None):
        return counts[metric, label, decision] if decision else sum(
            counts[metric, label, item] for item in DECISIONS)

    benefits = count("correct", "A_wrong_B_correct")
    harms = count("correct", "A_correct_B_wrong")
    benefit_admitted = count("correct", "A_wrong_B_correct", "admitted")
    harm_admitted = count("correct", "A_correct_B_wrong", "admitted")
    benefit_withheld = count("correct", "A_wrong_B_correct", "withheld_by_threshold")
    harm_withheld = count("correct", "A_correct_B_wrong", "withheld_by_threshold")
    a_correct = sum(bool(r["predictions"]["A"]["score"]["correct"]) for r in rows)
    b_correct = sum(bool(r["predictions"]["B"]["score"]["correct"]) for r in rows)
    selected_correct = sum(bool(row_score(r, rule)["correct"]) for r in rows)
    oracle = sum(bool(r["predictions"]["A"]["score"]["correct"])
                 or bool(r["predictions"]["B"]["score"]["correct"]) for r in rows)
    a_severe = sum(bool(r["predictions"]["A"]["score"]["severe"]) for r in rows)
    b_severe = sum(bool(r["predictions"]["B"]["score"]["severe"]) for r in rows)
    selected_severe = sum(bool(row_score(r, rule)["severe"]) for r in rows)
    severe_resolved = count("severe", "A_severe_B_not_severe", "admitted")
    severe_introduced = count("severe", "A_not_severe_B_severe", "admitted")
    decisions = Counter(route(r, rule) for r in rows)
    assert_equal(a_correct + benefit_admitted - harm_admitted, selected_correct,
                 "A-to-gate correctness identity failed")
    assert_equal(b_correct + harm_withheld - benefit_withheld, selected_correct,
                 "B-to-gate correctness identity failed")
    assert_equal(oracle - selected_correct, benefit_withheld + harm_admitted,
                 "Oracle opportunity decomposition failed")
    assert_equal(a_severe - severe_resolved + severe_introduced, selected_severe,
                 "A-to-gate severe-error identity failed")
    assert_equal(oracle, a_correct + benefits, "A/B oracle identity failed")
    assert_equal(sum(decisions.values()), n, "Admission partition failed")
    for metric in ("correct", "severe"):
        assert_equal(sum(v for (m, _, _), v in counts.items() if m == metric), n,
                     "Transition partition failed")
    # An unavailable B is the same A branch, so it cannot change either flag.
    for label in CORRECT_TRANSITIONS[:2]:
        assert_equal(count("correct", label, "unavailable"), 0,
                     "Unavailable memory changes correctness")
    for label in SEVERE_TRANSITIONS[:2]:
        assert_equal(count("severe", label, "unavailable"), 0,
                     "Unavailable memory changes severity")
    summary = {
        **metadata, "n": n, "available": n - decisions["unavailable"],
        "admitted": decisions["admitted"], "withheld_by_threshold": decisions["withheld_by_threshold"],
        "unavailable": decisions["unavailable"],
        "A_correct": a_correct, "B_correct": b_correct, "gate_correct": selected_correct,
        "A_severe": a_severe, "B_severe": b_severe, "gate_severe": selected_severe,
        "beneficial_B_total": benefits, "harmful_B_total": harms,
        "beneficial_B_admitted": benefit_admitted, "harmful_B_admitted": harm_admitted,
        "beneficial_B_withheld": benefit_withheld, "harmful_B_withheld": harm_withheld,
        "net_correct_change_vs_A": benefit_admitted - harm_admitted,
        "net_correct_change_vs_B": harm_withheld - benefit_withheld,
        "benefit_capture_fraction": rate(benefit_admitted, benefits),
        "harm_exposure_fraction": rate(harm_admitted, harms),
        "admitted_severe_resolutions": severe_resolved,
        "admitted_severe_introductions": severe_introduced,
        "net_severe_change_vs_A": severe_introduced - severe_resolved,
        "label_oracle_correct": oracle, "label_oracle_accuracy": rate(oracle, n),
        "both_branches_incorrect": n - oracle,
        "oracle_gap_to_gate": oracle - selected_correct,
    }
    return summary, long_rows


def fixed_rule_metrics(rows, rule):
    scores = [row_score(row, rule) for row in rows]
    n = len(rows)
    correct = sum(bool(s["correct"]) for s in scores)
    severe = sum(bool(s["severe"]) for s in scores)
    protected_n = sum(bool(r["protected"]) for r in rows)
    protected_severe = sum(bool(r["protected"]) and bool(s["severe"])
                           for r, s in zip(rows, scores))
    reuses = sum(route(row, rule) == "admitted" for row in rows)
    return {"n": n, "correct": correct, "severe": severe,
            "protected_n": protected_n, "protected_severe": protected_severe,
            "reuses": reuses, "accuracy": rate(correct, n),
            "severe_rate": rate(severe, n), "protected_severe_rate": rate(protected_severe, protected_n),
            "utility": (correct - .5 * severe - .01 * reuses) / n,
            "ordinary_utility": (correct - .01 * reuses) / n}


def risk_order(candidate):
    return (candidate["utility"], candidate["correct"], -candidate["reuses"],
            candidate["other_threshold"], candidate["protected_threshold"])


def ordinary_order(candidate):
    return (candidate["ordinary_utility"], candidate["correct"], -candidate["reuses"],
            candidate["other_threshold"], candidate["protected_threshold"])


def candidate_diagnostics(rows, frozen, metadata, thresholds, minimum_support):
    if any(row["split"] != "calibration" for row in rows):
        raise AnalysisError("Candidate diagnostics require calibration records only")
    baseline = fixed_rule_metrics(rows, {"other_threshold": 1.01, "protected_threshold": 1.01})
    saved = {threshold_pair(r): r for r in frozen["grid"]}
    expected_pairs = {(a, b) for a in thresholds for b in thresholds}
    assert_equal(set(saved), expected_pairs, "Frozen candidate grid changed")
    assert_equal(len(frozen["grid"]), 64, "Frozen grid is not 64 unique candidates")
    candidates = []
    for other in thresholds:
        for protected in thresholds:
            rule = {"other_threshold": other, "protected_threshold": protected}
            metrics = fixed_rule_metrics(rows, rule)
            support = metrics["reuses"] == 0 or metrics["reuses"] >= minimum_support
            overall = metrics["severe"] <= baseline["severe"]
            subgroup = metrics["protected_severe"] <= baseline["protected_severe"]
            row = {**metadata, **rule, **metrics, "support_admissible": support,
                   "overall_screen_pass": overall, "protected_screen_pass": subgroup,
                   "constraints_admissible": overall and subgroup,
                   "C_admissible": support and overall and subgroup,
                   "excluded_by_constraints_after_support": support and not (overall and subgroup),
                   "overall_severe_margin_count": baseline["severe"] - metrics["severe"],
                   "protected_severe_margin_count": baseline["protected_severe"] - metrics["protected_severe"],
                   "overall_constraint_at_boundary": metrics["severe"] == baseline["severe"],
                   "protected_constraint_at_boundary": metrics["protected_severe"] == baseline["protected_severe"],
                   "calibration_route_signature": "".join("1" if route(r, rule) == "admitted" else "0" for r in rows)}
            old = saved[other, protected]
            for key in ("correct", "severe", "protected_severe", "reuses", "accuracy", "utility", "ordinary_utility"):
                assert_close(row[key], old[key], f"Frozen candidate mismatch: {metadata}/{other}/{protected}/{key}")
            assert_equal(support, old["enough_support"], "Support mismatch")
            assert_equal(overall and subgroup, old["protected_admissible"], "Constraint mismatch")
            candidates.append(row)
    supported = [r for r in candidates if r["support_admissible"]]
    feasible = [r for r in supported if r["constraints_admissible"]]
    excluded = [r for r in supported if not r["constraints_admissible"]]
    # Reconstruct the historical calibration choice for verification only.
    selected = {"G": max(supported, key=ordinary_order),
                "R": max(supported, key=risk_order), "C": max(feasible, key=risk_order)}
    for name in GATES:
        assert_equal(threshold_pair(selected[name]), threshold_pair(frozen[name]),
                     f"Historical {name} gate could not be reproduced")
    same = threshold_pair(selected["R"]) == threshold_pair(selected["C"])
    assert_equal(same, selected["R"]["constraints_admissible"],
                 "Finite ordered-maximizer identity failed")
    rank = {threshold_pair(r): i + 1 for i, r in enumerate(sorted(supported, key=risk_order, reverse=True))}
    for row in candidates:
        row["supported_risk_order_rank"] = rank.get(threshold_pair(row))
        row["gap_below_R_risk_utility"] = selected["R"]["utility"] - row["utility"]
        row["gap_below_C_risk_utility"] = selected["C"]["utility"] - row["utility"]
        for name in GATES:
            row[f"historically_selected_{name}"] = threshold_pair(row) == threshold_pair(selected[name])
    best_excluded = max(excluded, key=risk_order) if excluded else None
    best_all = max(candidates, key=risk_order)
    report = {
        **metadata, "calibration_n": len(rows), "candidate_n": len(candidates),
        "supported_n": len(supported), "unsupported_n": len(candidates) - len(supported),
        "supported_C_admissible_n": len(feasible), "supported_constraint_excluded_n": len(excluded),
        "supported_overall_fail_n": sum(not r["overall_screen_pass"] for r in supported),
        "supported_protected_fail_n": sum(not r["protected_screen_pass"] for r in supported),
        "supported_both_screens_fail_n": sum(not r["overall_screen_pass"] and not r["protected_screen_pass"] for r in supported),
        "unique_all_calibration_routes": len({r["calibration_route_signature"] for r in candidates}),
        "unique_supported_calibration_routes": len({r["calibration_route_signature"] for r in supported}),
        "unique_C_admissible_calibration_routes": len({r["calibration_route_signature"] for r in feasible}),
        "A_calibration_severe": baseline["severe"],
        "A_calibration_protected_severe": baseline["protected_severe"],
        "calibration_protected_n": baseline["protected_n"],
        "R_is_constraint_feasible": selected["R"]["constraints_admissible"],
        "R_C_same_rule": same,
        "R_C_same_calibration_routes": selected["R"]["calibration_route_signature"] == selected["C"]["calibration_route_signature"],
        "R_risk_utility": selected["R"]["utility"], "C_risk_utility": selected["C"]["utility"],
        "R_minus_C_utility": selected["R"]["utility"] - selected["C"]["utility"],
        "R_utility_gain_over_A": selected["R"]["utility"] - baseline["utility"],
        "best_all_grid_other_threshold": best_all["other_threshold"],
        "best_all_grid_protected_threshold": best_all["protected_threshold"],
        "best_all_grid_reuses": best_all["reuses"],
        "best_all_grid_risk_utility": best_all["utility"],
        "best_all_grid_support_admissible": best_all["support_admissible"],
        "support_filter_changes_risk_winner": threshold_pair(best_all) != threshold_pair(selected["R"]),
        "best_all_grid_minus_R_utility": best_all["utility"] - selected["R"]["utility"],
        "best_excluded_other_threshold": None if best_excluded is None else best_excluded["other_threshold"],
        "best_excluded_protected_threshold": None if best_excluded is None else best_excluded["protected_threshold"],
        "best_excluded_risk_utility": None if best_excluded is None else best_excluded["utility"],
        "R_minus_best_excluded_utility": None if best_excluded is None else selected["R"]["utility"] - best_excluded["utility"],
        "R_overall_margin_count": selected["R"]["overall_severe_margin_count"],
        "R_protected_margin_count": selected["R"]["protected_severe_margin_count"],
    }
    return candidates, report


def feasibility_shift(phase_rows, rule, metadata):
    result = dict(metadata)
    for phase in PHASES:
        rows = phase_rows[phase]
        baseline = fixed_rule_metrics(rows, {"other_threshold": 1.01, "protected_threshold": 1.01})
        selected = fixed_rule_metrics(rows, rule)
        for key in ("n", "protected_n", "correct", "severe", "protected_severe", "reuses",
                    "accuracy", "severe_rate", "protected_severe_rate"):
            result[f"{phase}_gate_{key}"] = selected[key]
        for key in ("correct", "severe", "protected_severe", "accuracy", "severe_rate", "protected_severe_rate"):
            result[f"{phase}_A_{key}"] = baseline[key]
        for key in ("severe", "protected_severe"):
            result[f"{phase}_{key}_margin_count"] = baseline[key] - selected[key]
        for key in ("accuracy", "severe_rate", "protected_severe_rate"):
            left, right = selected[key], baseline[key]
            result[f"{phase}_delta_{key}_pp"] = 100 * (left - right) if left is not None and right is not None else None
        overall = selected["severe"] <= baseline["severe"]
        protected = selected["protected_severe"] <= baseline["protected_severe"]
        result[f"{phase}_overall_no_increase"] = overall
        result[f"{phase}_protected_no_increase"] = protected
        result[f"{phase}_both_no_increase"] = overall and protected
    result["calibration_pass_test_failure"] = result["calibration_both_no_increase"] and not result["test_both_no_increase"]
    return result


def oracle_record(rows, frozen, metadata):
    oracle = sum(r["predictions"]["A"]["score"]["correct"] or r["predictions"]["B"]["score"]["correct"] for r in rows)
    result = {**metadata, "n": len(rows), "label_oracle_correct": oracle,
              "label_oracle_accuracy": oracle / len(rows), "both_branches_incorrect": len(rows) - oracle}
    plot_rows = []
    for policy in ("A", "B", "G", "R", "C"):
        if policy in ("A", "B"):
            correct = sum(r["predictions"][policy]["score"]["correct"] for r in rows)
        else:
            correct = fixed_rule_metrics(rows, frozen[policy])["correct"]
        result[f"{policy}_correct"] = correct
        result[f"oracle_gap_to_{policy}"] = oracle - correct
        plot_rows.append({**metadata, "policy": policy, "n": len(rows), "correct": correct,
                          "accuracy": correct / len(rows), "label_oracle_correct": oracle,
                          "oracle_gap": oracle - correct})
    return result, plot_rows


def synthetic_checks():
    """Exercise missing memory, offsetting changes, and utility ties."""
    def item(a, b, sa, sb, similarity, available=True):
        return {"protected": False, "has_scoped_memory": available, "scoped_similarity": similarity,
                "predictions": {"A": {"score": {"correct": a, "severe": sa}},
                                "B": {"score": {"correct": b, "severe": sb}}}}
    rows = [item(False, True, True, False, .9), item(False, True, True, False, .1),
            item(True, False, False, True, .9), item(True, False, False, True, .1),
            item(True, True, False, False, 0, False), item(False, False, False, True, .9),
            item(False, False, True, False, .1)]
    summary, _ = describe_transitions(rows, {"other_threshold": .5, "protected_threshold": .5}, {})
    assert summary["A_correct"] == summary["B_correct"] == summary["gate_correct"] == 3
    assert summary["label_oracle_correct"] == 5
    assert summary["oracle_gap_to_gate"] == 2
    assert summary["beneficial_B_withheld"] == summary["harmful_B_admitted"] == 1
    assert summary["unavailable"] == 1 and summary["gate_severe"] == 4
    # Equal utility does not imply identical selected rules if the winner is infeasible.
    candidates = [{"utility": 1., "correct": 2, "reuses": 1,
                   "other_threshold": t, "protected_threshold": 0.} for t in (.1, .2, .3)]
    r = max(candidates, key=risk_order)
    for mask in range(1, 1 << len(candidates)):
        subset = [c for i, c in enumerate(candidates) if mask & (1 << i)]
        c = max(subset, key=risk_order)
        assert (c is r) == (r in subset)
    c = max(candidates[:-1], key=risk_order)
    assert threshold_pair(c) != threshold_pair(r) and c["utility"] == r["utility"]


def make_figure(output, records):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "pdf.fonttype": 42, "ps.fonttype": 42})
    fig, axes = plt.subplots(2, 2, figsize=(7.1, 4.9), sharey=True)
    for ax, (model, dataset) in zip(axes.flat, ((m, d) for m in MODELS for d in DATASETS)):
        row = next(r for r in records if r["model"] == model and r["dataset"] == dataset and r["phase"] == "test")
        policies = ("A", "B", "G", "R", "C")
        counts = [row[f"{p}_correct"] for p in policies]
        bars = ax.bar(policies, counts, color=["#637684", "#397f9c", "#6e9a80", "#815b93", "#cc8550"], width=.63)
        ax.bar_label(bars, padding=2, fontsize=8)
        ax.axhline(row["label_oracle_correct"], linestyle=(0, (4, 3)), color="#a54848", linewidth=1)
        ax.text(.98, row["label_oracle_correct"] + 1.2,
                f"Label oracle {row['label_oracle_correct']}", ha="right", va="bottom",
                transform=ax.get_yaxis_transform(), fontsize=8, color="#8a3d3d")
        ax.set_title(f"Qwen {'0.5B' if model == 'qwen05' else '1.5B'} on {'FinQA' if dataset == 'finqa' else 'TAT-QA'}")
        ax.set_ylim(0, 57)
        ax.set_yticks([0, 10, 20, 30, 40, 50])
        ax.grid(axis="y", alpha=.15)
        ax.set_axisbelow(True)
    for ax in axes[:, 0]:
        ax.set_ylabel("Correct questions out of 128")
    fig.text(.5, .012, "Dashed line: unattainable choice using test labels between the two fixed A/B responses.",
             ha="center", fontsize=8)
    fig.tight_layout(rect=(0, .04, 1, 1))
    for suffix in ("png", "pdf"):
        fig.savefig(output / f"fixed_branch_ceiling.{suffix}", dpi=220, bbox_inches="tight")
    plt.close(fig)


def run():
    synthetic_checks()
    validate_complete(ROOT, MODELS, DATASETS)
    protocol = load_json(ROOT / "prepared/protocol.json")
    assert_equal(digest(ROOT / "prepared/protocol.json"), (ROOT / "prepared/protocol.sha256").read_text().strip(),
                 "Protocol hash changed")
    assert_equal(protocol["policy_grid"]["risk_penalty"], .5, "Primary penalty changed")
    assert_equal(protocol["policy_grid"]["review_cost_per_reused_memory"], .01, "Primary cost changed")
    manifest = load_json(ROOT / "prepared/run_source_manifest.json")
    for name, expected in manifest["files"].items():
        assert_equal(digest(ROOT / name), expected, f"Frozen source changed: {name}")
    audit = load_json(ROOT / "results/run_audit.json")
    assert_equal(audit["passed"], True, "Original recorded-run audit did not pass")
    original = load_json(ROOT / "results/summary.json")
    old_summary = {(r["model"], r["dataset"], r["policy"]): r for r in original["summary"]}
    protected_paths = {ROOT / name for name in manifest["files"]}
    protected_paths.update([ROOT / "prepared/run_source_manifest.json", ROOT / "results/run_audit.json", ROOT / "results/summary.json"])
    for model in MODELS:
        folder = ROOT / "results" / model
        protected_paths.update(folder / name for name in ("generations.jsonl", "run_complete.json", "calibration_complete.json"))
        for dataset in DATASETS:
            protected_paths.add(folder / f"{dataset}_frozen_gates.json")
            protected_paths.add(folder / f"{dataset}_memories.json")
            for phase in PHASES:
                protected_paths.add(folder / f"{dataset}_{phase}_scored.jsonl")
                for kind in ("inputs", "gold"):
                    protected_paths.add(ROOT / "prepared" / f"{dataset}_{phase}_{kind}.jsonl")
    before = {str(path.relative_to(ROOT)): digest(path) for path in sorted(protected_paths)}
    transitions, transition_long, shifts, candidates, activity, oracles, figure_data = [], [], [], [], [], [], []
    for model in MODELS:
        folder = ROOT / "results" / model
        generations = {}
        for row in load_jsonl(folder / "generations.jsonl"):
            assert_equal(hashlib.sha256(row["prompt"].encode()).hexdigest(), row["prompt_hash"], "Bad prompt hash")
            if row["prompt_hash"] in generations:
                assert_equal(generations[row["prompt_hash"]]["raw"], row["raw"], "Conflicting cache record")
            generations[row["prompt_hash"]] = row
        for dataset in DATASETS:
            metadata = {"model": model, "dataset": dataset}
            frozen = load_json(folder / f"{dataset}_frozen_gates.json")
            rows_by_phase = {}
            for phase in PHASES:
                rows, _ = read_validated_rows(ROOT, folder, dataset, phase, protocol["selections"], generations)
                rows_by_phase[phase] = rows
                for row in rows:
                    assert_equal(bool(row["protected"]), row["family"] in {"growth", "ratio", "average_percent"}, "Protected definition changed")
                record, plot_rows = oracle_record(rows, frozen, {**metadata, "phase": phase})
                oracles.append(record); figure_data.extend(plot_rows)
                for gate in GATES:
                    for group in GROUPS:
                        summary, long = describe_transitions(group_rows(rows, group), frozen[gate],
                            {**metadata, "phase": phase, "gate": gate, "group": group})
                        transitions.append(summary); transition_long.extend(long)
                    if phase == "test":
                        direct = fixed_rule_metrics(rows, frozen[gate])
                        for key in ("correct", "severe", "protected_severe", "reuses"):
                            assert_equal(direct[key], old_summary[model, dataset, gate][key], "Main test summary differs")
            validate_calibration(rows_by_phase["calibration"], frozen, .5, .01, 8)
            grid, report = candidate_diagnostics(rows_by_phase["calibration"], frozen, metadata,
                protocol["policy_grid"]["similarity_thresholds"], protocol["policy_grid"]["minimum_calibration_reuse"])
            candidates.extend(grid); activity.append(report)
            for gate in GATES:
                shifts.append(feasibility_shift(rows_by_phase, frozen[gate], {**metadata, "gate": gate}))
    assert_equal(len(candidates), 256, "Incomplete four-panel calibration grid")
    for name, expected in before.items():
        assert_equal(digest(ROOT / name), expected, f"Primary input changed during diagnostics: {name}")
    output = ROOT / "iswa_analysis"
    output.mkdir(exist_ok=True)
    tables = {"transition_summary": transitions, "transition_counts": transition_long,
              "feasibility_shifts": shifts, "candidate_grid": candidates,
              "candidate_activity": activity, "fixed_branch_oracle": oracles,
              "four_panel_figure_data": figure_data}
    for name, rows in tables.items():
        write_csv(output / f"{name}.csv", rows)
    result = {"metadata": {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "analysis_type": "post_hoc_descriptive_frozen_branch_diagnostics",
        "new_inference_calls": 0, "primary_outputs_unchanged": True,
        "test_based_selection": False, "new_hypothesis_tests": False,
        "candidate_grid_phase": "calibration only",
        "candidate_gap_definition": "U_R or U_C minus candidate utility. A negative gap is possible for a candidate excluded by support or constraints; it does not change the historical choice.",
        "oracle_warning": "Uses labels to choose the correct A/B response when one exists. Unattainable diagnostic upper bound for the fixed A/B branches only, not a deployable competitor, new gate, bound on N, or ceiling for other models.",
        "interpretation_limits": [
            "Beneficial and harmful label the observed correctness transitions, not financial consequences or a causal reasoning mechanism.",
            "Gate withholding returns A; it is not abstention or human review.",
            "Test no-increase status is a retrospective diagnostic, never a gate-selection input.",
            "The candidate grid is fully retained and only reproduces historical calibration choices.",
            "The selector identity is an elementary finite-set observation, not a new learning theorem or risk guarantee.",
        ],
        "source_sha256": before, "script_sha256": digest(Path(__file__)),
        "synthetic_checks_passed": True,
    }, **tables}
    write_json(output / "diagnostics.json", result)
    make_figure(output, oracles)
    for name, expected in before.items():
        assert_equal(digest(ROOT / name), expected, f"Primary input changed while writing diagnostics: {name}")
    print(json.dumps({"status": "complete", "candidate_rows": len(candidates),
                      "transition_summary_rows": len(transitions), "transition_count_rows": len(transition_long),
                      "oracle_rows": len(oracles), "output_directory": str(output)}))


if __name__ == "__main__":
    try:
        run()
    except (AnalysisError, KeyError, ValueError, OSError) as exc:
        print(f"ISWA diagnostics refused: {exc}", file=sys.stderr)
        raise SystemExit(2)
