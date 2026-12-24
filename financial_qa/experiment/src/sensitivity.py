#!/usr/bin/env python3
"""Descriptive coefficient sensitivity, separate from the frozen primary study.

Select every coefficient-specific R/C gate using calibration records only.
Commit all 72 selections before opening held-out scored or gold files. Replay
existing A/B predictions; never call an LLM or choose a best test coefficient.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from analyse import (
    AnalysisError, assert_close, assert_equal, digest, load_json, load_jsonl,
    rates_for, read_validated_rows, selected_prediction, utc, validate_calibration,
    validate_complete,
)


ROOT = Path(__file__).resolve().parents[1]
MODELS = ("qwen05", "qwen15")
DATASETS = ("finqa", "tatqa")
LAMBDAS = (0, 0.1, 0.25, 0.5, 1, 2)
COSTS = (0, 0.01, 0.05)
THRESHOLDS = (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.65, 1.01)
ORIGINAL_LAMBDA = 0.5
ORIGINAL_COST = 0.01
MINIMUM_SUPPORT = 8
DELTA_NAMES = ("delta_accuracy_pp", "delta_severe_rate_pp", "delta_protected_severe_rate_pp")


def now():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def input_routes(rows, gate):
    """The routing decision uses only frozen input-derived features."""
    return [bool(row["has_scoped_memory"]) and row["scoped_similarity"] >= (
        gate["protected_threshold"] if row["protected"] else gate["other_threshold"]
    ) for row in rows]


def route_disagreements(rows, left, right):
    return sum(a != b for a, b in zip(input_routes(rows, left), input_routes(rows, right)))


def threshold_pair(gate):
    return gate["other_threshold"], gate["protected_threshold"]


def calibration_candidates(rows):
    """Compute the unchanged 64-rule class from calibration data only."""
    if not rows or any(row["split"] != "calibration" for row in rows):
        raise AnalysisError("Coefficient selection requires nonempty calibration-only rows")
    baseline = rates_for(rows, "A", {}, ORIGINAL_LAMBDA, ORIGINAL_COST)
    candidates = []
    for other in THRESHOLDS:
        for protected in THRESHOLDS:
            gate = {"other_threshold": other, "protected_threshold": protected}
            metrics = rates_for(rows, "R", {"R": gate}, ORIGINAL_LAMBDA, ORIGINAL_COST)
            candidates.append({
                **gate,
                **{key: metrics[key] for key in ("n", "protected_n", "correct", "severe", "protected_severe", "reuses")},
                "enough_support": metrics["reuses"] == 0 or metrics["reuses"] >= MINIMUM_SUPPORT,
                "protected_admissible": metrics["severe"] <= baseline["severe"]
                    and metrics["protected_severe"] <= baseline["protected_severe"],
            })
    assert_equal(len(candidates), 64, "Wrong candidate-grid size")
    return candidates, baseline


def select_calibration_pair(candidates, risk_penalty, memory_cost):
    """This function accepts no held-out rows, labels, or outcomes."""
    weighted = [{**candidate, "utility": (
        candidate["correct"] - risk_penalty * candidate["severe"] - memory_cost * candidate["reuses"]
    ) / candidate["n"]} for candidate in candidates]
    eligible = [candidate for candidate in weighted if candidate["enough_support"]]
    constrained = [candidate for candidate in eligible if candidate["protected_admissible"]]
    if not eligible or not constrained:
        raise AnalysisError("No feasible gate; the zero-reuse candidate should always be feasible")
    key = lambda candidate: (
        candidate["utility"], candidate["correct"], -candidate["reuses"],
        candidate["other_threshold"], candidate["protected_threshold"],
    )
    return {"R": max(eligible, key=key), "C": max(constrained, key=key)}


def generation_subset(directory, model, prompt_hashes):
    """Return raw cache records only for the current phase's requested prompts.

    Cache records contain no gold labels. During selection, this filter retains
    only calibration prompts; held-out scored/gold files are opened in phase 2.
    """
    selected = {}
    with (directory / "generations.jsonl").open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            event = json.loads(line)
            if event["prompt_hash"] not in prompt_hashes:
                continue
            assert_equal(event["model"], model, "Generation model mismatch")
            assert_equal(hashlib.sha256(event["prompt"].encode()).hexdigest(), event["prompt_hash"], "Prompt hash mismatch")
            if event["prompt_hash"] in selected:
                assert_equal(selected[event["prompt_hash"]]["raw"], event["raw"], "Divergent outputs for one prompt")
            selected[event["prompt_hash"]] = event
    assert_equal(set(selected), set(prompt_hashes), "Missing phase-specific raw generations")
    return selected


def phase_rows(root, directory, model, dataset, split, selections):
    traces = load_jsonl(directory / f"{dataset}_{split}_scored.jsonl")
    hashes = {prediction["prompt_hash"] for row in traces for prediction in row["predictions"].values()}
    generations = generation_subset(directory, model, hashes)
    rows, _ = read_validated_rows(root, directory, dataset, split, selections, generations)
    for row in rows:
        assert_equal(bool(row["protected"]), row["family"] in {"growth", "ratio", "average_percent"},
                     "Protected membership differs from frozen family definition")
    return rows


def validate_plan(plan):
    assert_equal(plan["full_coefficient_grid"]["severe_error_penalty_lambda"], list(LAMBDAS), "Exploratory lambda grid changed")
    assert_equal(plan["full_coefficient_grid"]["memory_use_cost"], list(COSTS), "Exploratory cost grid changed")
    assert_equal(plan["full_coefficient_grid"]["total_panel_settings"], 72, "Exploratory setting count changed")
    assert_equal([(p["model"], p["dataset"]) for p in plan["panels"]],
                 [(model, dataset) for model in MODELS for dataset in DATASETS], "Exploratory panels changed")
    for name in ("other_similarity_thresholds", "protected_similarity_thresholds"):
        assert_equal(plan["policy_grid"][name], list(THRESHOLDS), "Exploratory rule grid changed")
    assert_equal(plan["policy_grid"]["minimum_calibration_reuses"], MINIMUM_SUPPORT, "Support rule changed")
    assert_equal(plan["frozen_primary"]["severe_error_penalty_lambda"], ORIGINAL_LAMBDA, "Primary penalty changed")
    assert_equal(plan["frozen_primary"]["memory_use_cost"], ORIGINAL_COST, "Primary cost changed")


def directional_summary(values):
    values = [value for value in values if value is not None]
    return {
        "min": min(values) if values else None, "max": max(values) if values else None,
        "n_positive": sum(value > 1e-12 for value in values),
        "n_zero": sum(abs(value) <= 1e-12 for value in values),
        "n_negative": sum(value < -1e-12 for value in values),
        "n_defined": len(values),
    }


def summarise_panels(settings):
    summaries = []
    for model in MODELS:
        for dataset in DATASETS:
            rows = [row for row in settings if row["model"] == model and row["dataset"] == dataset]
            assert_equal(len(rows), 18, "Missing exploratory coefficient settings")
            primary = [row for row in rows if row["original_primary_pair"]]
            assert_equal(len(primary), 1, "Missing or duplicated original coefficient setting")
            summaries.append({
                "model": model, "dataset": dataset, "n_settings": len(rows),
                "n_thresholds_differ": sum(row["constraint_thresholds_differ"] for row in rows),
                "n_calibration_routes_differ": sum(row["calibration_routes_differ"] for row in rows),
                "n_test_routes_differ": sum(row["test_routes_differ"] for row in rows),
                **{name: directional_summary([row[name] for row in rows]) for name in DELTA_NAMES},
                "R_test_reuses": {"min": min(row["R_test_reuses"] for row in rows), "max": max(row["R_test_reuses"] for row in rows)},
                "C_test_reuses": {"min": min(row["C_test_reuses"] for row in rows), "max": max(row["C_test_reuses"] for row in rows)},
                "original_primary_setting": primary[0],
            })
    return summaries


def evaluate_selected_pair(rows, selection):
    """Evaluate fixed selections; this function never selects or updates a gate."""
    if not rows or any(row["split"] != "test" for row in rows):
        raise AnalysisError("Held-out evaluation requires nonempty test-only rows")
    gates = {policy: selection[policy] for policy in ("R", "C")}
    coefficients = selection["lambda"], selection["memory_cost"]
    metrics = {policy: rates_for(rows, policy, gates, *coefficients) for policy in ("R", "C")}
    scores = {policy: [selected_prediction(row, policy, gates)[0]["score"] for row in rows] for policy in ("R", "C")}
    corrected = sum(not bool(r["correct"]) and bool(c["correct"]) for r, c in zip(scores["R"], scores["C"]))
    introduced = sum(bool(r["correct"]) and not bool(c["correct"]) for r, c in zip(scores["R"], scores["C"]))
    route_changes = route_disagreements(rows, gates["R"], gates["C"])
    record = {key: selection[key] for key in (
        "model", "dataset", "lambda", "memory_cost", "original_primary_pair",
        "constraint_thresholds_differ", "calibration_routes_differ", "calibration_route_disagreement_n",
    )}
    record.update({
        "test_n": len(rows), "test_protected_n": metrics["R"]["protected_n"],
        "test_routes_differ": bool(route_changes), "test_route_disagreement_n": route_changes,
        "corrected_errors_C_vs_R": corrected, "introduced_errors_C_vs_R": introduced,
    })
    for policy in ("R", "C"):
        for key in ("other_threshold", "protected_threshold"):
            record[f"{policy}_{key}"] = selection[policy][key]
        for key in ("n", "protected_n", "correct", "severe", "protected_severe", "reuses", "utility"):
            record[f"{policy}_calibration_{key}"] = selection[policy][key]
        for key in ("correct", "accuracy", "severe", "severe_rate", "protected_severe", "protected_severe_rate", "reuses", "memory_reuse_coverage"):
            record[f"{policy}_test_{key}"] = metrics[policy][key]
    for key in ("correct", "severe", "protected_severe", "reuses"):
        record[f"delta_{key}_count"] = metrics["C"][key] - metrics["R"][key]
    for key in ("accuracy", "severe_rate", "protected_severe_rate"):
        left, right = metrics["C"][key], metrics["R"][key]
        record[f"delta_{key}_pp"] = 100 * (left - right) if left is not None and right is not None else None
    assert_equal(record["delta_correct_count"], corrected - introduced, "Paired error counts fail net-correctness identity")
    return record


def run(root):
    # This preflight only checks file presence, before any outcome files open.
    validate_complete(root, MODELS, DATASETS)
    plan_path = root / "exploratory_sensitivity_plan.json"
    if not plan_path.is_file():
        raise AnalysisError("Missing recorded exploratory sensitivity plan")
    plan = load_json(plan_path)
    validate_plan(plan)
    protocol_path = root / "prepared/protocol.json"
    protocol = load_json(protocol_path)
    assert_equal(digest(protocol_path), (root / "prepared/protocol.sha256").read_text().strip(), "Frozen protocol digest mismatch")
    assert_equal(protocol["policy_grid"]["similarity_thresholds"], list(THRESHOLDS), "Primary rule grid mismatch")
    assert_equal(protocol["policy_grid"]["risk_penalty"], ORIGINAL_LAMBDA, "Frozen primary penalty mismatch")
    assert_equal(protocol["policy_grid"]["review_cost_per_reused_memory"], ORIGINAL_COST, "Frozen primary memory cost mismatch")
    assert_equal(protocol["policy_grid"]["minimum_calibration_reuse"], MINIMUM_SUPPORT, "Frozen primary support mismatch")
    selections = protocol["selections"]
    source_paths = [plan_path, protocol_path, root / "prepared/protocol.sha256"]
    for model in MODELS:
        directory = root / "results" / model
        completion = load_json(directory / "run_complete.json")
        calibration_marker = load_json(directory / "calibration_complete.json")
        assert_equal(completion["model"], model, "Run completion model mismatch")
        assert_equal(calibration_marker["model"], model, "Calibration completion model mismatch")
        if utc(calibration_marker["utc"]) > utc(completion["completed_utc"]):
            raise AnalysisError("Calibration marker follows run completion")
        source_paths.extend(directory / name for name in ("run_complete.json", "calibration_complete.json", "generations.jsonl"))
        for dataset in DATASETS:
            source_paths.extend(directory / f"{dataset}_{suffix}" for suffix in (
                "memories.json", "frozen_gates.json", "calibration_scored.jsonl",
            ))
    # Held-out scored/gold files are not opened or hashed until phase 2.
    protected_hashes = {str(path.relative_to(root)): digest(path) for path in source_paths}
    all_selections = []
    calibration_baselines = []
    # PHASE 1: complete all calibration selections before held-out files open.
    for model in MODELS:
        directory = root / "results" / model
        for dataset in DATASETS:
            rows = phase_rows(root, directory, model, dataset, "calibration", selections)
            frozen = load_json(directory / f"{dataset}_frozen_gates.json")
            validate_calibration(rows, frozen, ORIGINAL_LAMBDA, ORIGINAL_COST, MINIMUM_SUPPORT)
            memory = load_json(directory / f"{dataset}_memories.json")
            if not {item["id"] for item in memory} <= set(selections[dataset]["train"]["ids"]):
                raise AnalysisError("Correction memory has a non-development source")
            candidates, baseline = calibration_candidates(rows)
            calibration_baselines.append({"model": model, "dataset": dataset, **baseline})
            for risk_penalty in LAMBDAS:
                for memory_cost in COSTS:
                    pair = select_calibration_pair(candidates, risk_penalty, memory_cost)
                    original = risk_penalty == ORIGINAL_LAMBDA and memory_cost == ORIGINAL_COST
                    if original:
                        for policy in ("R", "C"):
                            assert_equal(threshold_pair(pair[policy]), threshold_pair(frozen[policy]),
                                         f"Original {model}/{dataset}/{policy} thresholds not reproduced")
                            assert_close(pair[policy]["utility"], frozen[policy]["utility"], "Original utility not reproduced")
                    changes = route_disagreements(rows, pair["R"], pair["C"])
                    all_selections.append({
                        "model": model, "dataset": dataset, "lambda": risk_penalty, "memory_cost": memory_cost,
                        "original_primary_pair": original, **pair,
                        "constraint_thresholds_differ": threshold_pair(pair["R"]) != threshold_pair(pair["C"]),
                        "calibration_routes_differ": bool(changes), "calibration_route_disagreement_n": changes,
                    })
    keys = {(item["model"], item["dataset"], item["lambda"], item["memory_cost"]) for item in all_selections}
    assert_equal(len(all_selections), 72, "Incomplete exploratory selection grid")
    assert_equal(len(keys), 72, "Duplicated exploratory selection settings")
    output = root / "results/exploratory_sensitivity"
    output.mkdir(parents=True, exist_ok=True)
    selection_completed = now()
    checkpoint = {
        "status": "calibration_selection_complete_before_held_out_evaluation",
        "plan_recorded_utc": plan["recorded_utc"], "plan_sha256": digest(plan_path),
        "selection_completed_utc": selection_completed, "n_settings": 72,
        "calibration_baselines": calibration_baselines, "settings": all_selections,
    }
    checkpoint_path = output / "calibration_selections.json"
    write_json(checkpoint_path, checkpoint)
    checkpoint_hash = digest(checkpoint_path)
    # PHASE 2: fixed selections are now durable. Test labels only evaluate them.
    evaluation_started = now()
    for model in MODELS:
        for dataset in DATASETS:
            path = root / "results" / model / f"{dataset}_test_scored.jsonl"
            protected_hashes[str(path.relative_to(root))] = digest(path)
    settings = []
    for model in MODELS:
        directory = root / "results" / model
        for dataset in DATASETS:
            rows = phase_rows(root, directory, model, dataset, "test", selections)
            fixed = [item for item in all_selections if item["model"] == model and item["dataset"] == dataset]
            settings.extend(evaluate_selected_pair(rows, item) for item in fixed)
    assert_equal(len(settings), 72, "Incomplete descriptive evaluation grid")
    assert_equal(digest(checkpoint_path), checkpoint_hash, "Calibration selections changed during evaluation")
    for relative, expected in protected_hashes.items():
        assert_equal(digest(root / relative), expected, f"Primary input changed during sensitivity: {relative}")
    result = {
        "analysis": {
            "status": "complete", "analysis_type": "exploratory_descriptive_coefficient_sensitivity",
            "plan_recorded_utc": plan["recorded_utc"], "plan_sha256": digest(plan_path),
            "timing_disclosure": plan["timing_disclosure"],
            "selection_completed_utc": selection_completed, "evaluation_started_utc": evaluation_started,
            "evaluation_completed_utc": now(), "n_settings": len(settings), "n_panels": 4,
            "coefficients": {"lambda": list(LAMBDAS), "memory_cost": list(COSTS)},
            "primary_coefficients": {"lambda": ORIGINAL_LAMBDA, "memory_cost": ORIGINAL_COST},
            "selection_checkpoint_sha256": checkpoint_hash, "primary_inputs_unchanged": True,
            "difference_direction": "C minus R; positive accuracy is better; negative severe rates are better",
            "delta_unit": "percentage points for *_pp; number of questions for *_count",
            "coefficient_settings_are_not_independent_replicates": True,
            "hypothesis_tests": False, "confidence_intervals": False, "best_setting_selected": False,
            "warnings": [
                "Added after calibration diagnostics; not preregistered or confirmatory.",
                "All 72 settings are retained; no coefficient pair is selected or recommended using test outcomes.",
                "Descriptive differences do not include calibration selection uncertainty or certify population risk.",
                "Constructed correction memories and small public benchmarks do not establish human learning or financial outcomes.",
            ],
            "source_sha256": protected_hashes,
            "script_sha256": digest(Path(__file__)),
        },
        "panel_summary": summarise_panels(settings),
        "settings": settings,
    }
    write_json(output / "sensitivity.json", result)
    with (output / "sensitivity.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(settings[0]))
        writer.writeheader()
        writer.writerows(settings)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Experiment root; outputs remain in its exploratory_sensitivity directory")
    args = parser.parse_args()
    try:
        result = run(args.root.resolve())
    except (AnalysisError, KeyError, ValueError, OSError) as exc:
        print(f"Sensitivity analysis refused: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "status": result["analysis"]["status"], "n_settings": result["analysis"]["n_settings"],
        "plan_recorded_utc": result["analysis"]["plan_recorded_utc"],
        "output_directory": str(args.root.resolve() / "results/exploratory_sensitivity"),
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
