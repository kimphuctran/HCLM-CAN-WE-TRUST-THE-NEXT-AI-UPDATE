#!/usr/bin/env python3
"""Analyse complete, frozen correction-memory experiments without retuning.

G, R and C replay their saved input-only thresholds, selecting the existing A or
B prediction. All confidence intervals resample paired clusters within one
dataset/model panel. No model calls, policy search or pooled inference occurs.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from evaluation import paired_cluster_bootstrap, score_prediction


ROOT = Path(__file__).resolve().parents[1]
SEED = 20261209
N_BOOT = 4000
POLICIES = ("A", "N", "B", "G", "R", "C")
LABELS = {
    "A": "No memory",
    "N": "Naive correction retrieval",
    "B": "Same-family correction retrieval",
    "G": "Accuracy and reuse-cost gate",
    "R": "Unconstrained risk-utility gate",
    "C": "HCLM-inspired constrained gate",
}
MODEL_LABELS = {"qwen05": "Qwen2.5-0.5B", "qwen15": "Qwen2.5-1.5B"}
DATASET_LABELS = {"finqa": "FinQA", "tatqa": "TAT-QA"}
CONTRASTS = (("C", "R"), ("C", "B"), ("C", "G"), ("G", "B"), ("C", "A"))
SCORE_FLAGS = ("correct", "execution_exact", "severe", "invalid", "scale_error", "sign_error")
METRIC_FLAGS = {
    "accuracy": "correct", "execution_exact_rate": "execution_exact",
    "severe_rate": "severe", "invalid_rate": "invalid",
    "scale_error_rate": "scale_error", "sign_error_rate": "sign_error",
}


class AnalysisError(RuntimeError):
    pass


def load_json(path: Path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def load_jsonl(path: Path):
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise AnalysisError(f"Timestamp has no timezone: {value}")
    return parsed.astimezone(timezone.utc)


def safe_mean(values):
    return statistics.fmean(values) if values else None


def percentile(values, probability):
    if not values:
        return None
    ordered = sorted(values)
    index = (len(ordered) - 1) * probability
    lower, upper = math.floor(index), math.ceil(index)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (index - lower)


def assert_equal(actual, expected, message):
    if actual != expected:
        raise AnalysisError(f"{message}: actual={actual!r}, expected={expected!r}")


def assert_close(actual, expected, message):
    if not isinstance(actual, (float, int)) or not isinstance(expected, (float, int)):
        assert_equal(actual, expected, message)
    elif not math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12):
        raise AnalysisError(f"{message}: actual={actual!r}, expected={expected!r}")


def validate_complete(root: Path, models, datasets):
    """Check every completion marker before reading any experiment outcomes."""
    required = [root / "prepared/protocol.json", root / "prepared/protocol.sha256"]
    for model in models:
        directory = root / "results" / model
        required.extend(directory / name for name in (
            "run_complete.json", "calibration_complete.json", "generations.jsonl",
        ))
        for dataset in datasets:
            required.extend(directory / f"{dataset}_{name}" for name in (
                "memories.json", "frozen_gates.json", "calibration_scored.jsonl", "test_scored.jsonl",
            ))
            for split in ("train", "calibration", "test"):
                required.extend(root / "prepared" / f"{dataset}_{split}_{kind}.jsonl" for kind in ("inputs", "gold"))
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise AnalysisError("Experiment incomplete; no analysis outputs written. Missing:\n" + "\n".join(missing))


def selected_prediction(row: dict, policy: str, gates: dict):
    """Replay exactly the saved >= threshold rule; never consult a score."""
    if policy in ("A", "N", "B"):
        base = policy
        threshold = None
    else:
        gate = gates[policy]
        threshold = gate["protected_threshold"] if row["protected"] else gate["other_threshold"]
        use_memory = bool(row["has_scoped_memory"]) and row["scoped_similarity"] >= threshold
        base = "B" if use_memory else "A"
    prediction = row["predictions"][base]
    reused = prediction["memory_id"] is not None
    if policy in ("G", "R", "C") and reused != (base == "B"):
        raise AnalysisError(f"Inconsistent scoped memory availability for {row['id']}")
    return prediction, base, reused, threshold


def rates_for(rows, policy, gates, risk_penalty, review_cost):
    selections = [selected_prediction(row, policy, gates) for row in rows]
    scores = [item[0]["score"] for item in selections]
    reuses = sum(item[2] for item in selections)
    counts = {key: sum(bool(s[key]) for s in scores) for key in SCORE_FLAGS}
    protected_n = sum(bool(row["protected"]) for row in rows)
    protected_severe = sum(bool(row["protected"]) and bool(score["severe"]) for row, score in zip(rows, scores))
    n = len(rows)
    return {
        "n": n, "correct": counts["correct"], "execution_exact": counts["execution_exact"],
        "severe": counts["severe"], "invalid": counts["invalid"],
        "scale_error": counts["scale_error"], "sign_error": counts["sign_error"],
        **{name: counts[flag] / n for name, flag in METRIC_FLAGS.items()},
        "reuses": reuses, "memory_reuse_coverage": reuses / n,
        "protected_n": protected_n, "protected_severe": protected_severe,
        "protected_severe_rate": protected_severe / protected_n if protected_n else None,
        "risk_utility": (counts["correct"] - risk_penalty * counts["severe"] - review_cost * reuses) / n,
        "ordinary_utility": (counts["correct"] - review_cost * reuses) / n,
    }


def read_validated_rows(root, directory, dataset, split, selections, generations):
    input_path = root / "prepared" / f"{dataset}_{split}_inputs.jsonl"
    gold_path = root / "prepared" / f"{dataset}_{split}_gold.jsonl"
    spec = selections[dataset][split]
    assert_equal(digest(input_path), spec["input_sha256"], f"Frozen {dataset}/{split} inputs changed")
    assert_equal(digest(gold_path), spec["gold_sha256"], f"Frozen {dataset}/{split} gold changed")
    inputs = load_jsonl(input_path)
    gold_rows = load_jsonl(gold_path)
    input_ids = [r["id"] for r in inputs]
    assert_equal(input_ids, spec["ids"], f"Input selection differs from protocol: {dataset}/{split}")
    assert_equal(len(input_ids), len(set(input_ids)), "Duplicate frozen input IDs")
    gold = {row["id"]: row for row in gold_rows}
    assert_equal(set(input_ids), set(gold), "Gold and input IDs differ")
    raw = load_jsonl(directory / f"{dataset}_{split}_scored.jsonl")
    assert_equal(len(raw), len(input_ids), f"Incomplete or duplicated result rows: {dataset}/{split}")
    observed = {row["id"]: row for row in raw}
    assert_equal(len(observed), len(raw), "Duplicate result IDs")
    assert_equal(set(observed), set(input_ids), "Observed result IDs differ from frozen selection")
    rows = [observed[item] for item in input_ids]
    for row, original in zip(rows, inputs):
        assert_equal(row["dataset"], dataset, "Dataset mismatch")
        assert_equal(row["split"], split, "Split mismatch")
        assert_equal(row["context_id"], original["context_id"], "Context mismatch")
        expected_cluster = original.get("company") if dataset == "finqa" else original["context_id"]
        if expected_cluster is None:
            raise AnalysisError(f"Missing required cluster for {dataset}/{row['id']}")
        assert_equal(row["cluster"], expected_cluster, "Stored cluster differs from declared resampling unit")
        assert_close(row["target"], gold[row["id"]]["target"], "Target differs from frozen gold")
        assert_equal(set(row["predictions"]), {"A", "N", "B"}, "Unexpected generated policies")
        assert_equal(bool(row["has_scoped_memory"]), row["predictions"]["B"]["memory_id"] is not None,
                     "Memory availability and B trace differ")
        for policy, prediction in row["predictions"].items():
            if prediction["prompt_hash"] not in generations:
                raise AnalysisError(f"Missing raw generation for {dataset}/{row['id']}/{policy}")
            generated = generations[prediction["prompt_hash"]]
            assert_equal(prediction["memory_id"], generated["memory_id"], "Trace memory ID differs from generation")
            recalculated = score_prediction(generated["raw"], gold[row["id"]]["target"])
            for key in SCORE_FLAGS:
                assert_equal(prediction["score"][key], recalculated[key], f"Stored score disagrees with evaluation.py ({key})")
            for key in ("value", "target", "absolute_error", "relative_absolute_error"):
                assert_close(prediction["score"][key], recalculated[key], f"Stored numerical score disagrees ({key})")
            prediction["score"] = recalculated
    return rows, inputs


def paired_results(baseline, candidate, clusters):
    """Use the evaluation API for primary and secondary binary metrics alike."""
    primary = paired_cluster_bootstrap(baseline, candidate, clusters, n_boot=N_BOOT, seed=SEED, confidence=.95)
    # The API resamples three binary columns. Remapping provides the identical
    # paired draws for exact correctness, scale errors and sign errors without
    # changing any scoring definition or the resampling algorithm.
    def secondary_columns(scores):
        return [{"correct": s["execution_exact"], "severe": s["scale_error"], "invalid": s["sign_error"]} for s in scores]
    secondary = paired_cluster_bootstrap(secondary_columns(baseline), secondary_columns(candidate), clusters,
                                        n_boot=N_BOOT, seed=SEED, confidence=.95)
    primary["metrics"].update({
        "execution_exact_rate": secondary["metrics"]["accuracy"],
        "scale_error_rate": secondary["metrics"]["severe_rate"],
        "sign_error_rate": secondary["metrics"]["invalid_rate"],
    })
    primary["exact_corrected_errors"] = secondary["corrected_errors"]
    primary["exact_introduced_errors"] = secondary["introduced_errors"]
    return primary


def token(usage, key):
    value = usage.get(key)
    if value is None:
        return None
    if not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise AnalysisError(f"Invalid token count: {key}={value!r}")
    return value


def describe_cost(records):
    seconds = [float(r["seconds"]) for r in records]
    if not all(math.isfinite(x) and x >= 0 for x in seconds):
        raise AnalysisError("Invalid observed generation duration")
    prompt = [token(r["usage"], "prompt_tokens") for r in records]
    completion = [token(r["usage"], "completion_tokens") for r in records]
    total = [token(r["usage"], "total_tokens") for r in records]
    return {
        "n_traces": len(records), "n_unique_prompts": len({r["prompt_hash"] for r in records}),
        "seconds_sum": sum(seconds), "seconds_mean": safe_mean(seconds),
        "seconds_median": statistics.median(seconds) if seconds else None,
        "seconds_p95": percentile(seconds, .95),
        "prompt_tokens_sum": sum(x for x in prompt if x is not None),
        "prompt_tokens_mean": safe_mean([x for x in prompt if x is not None]),
        "completion_tokens_sum": sum(x for x in completion if x is not None),
        "completion_tokens_mean": safe_mean([x for x in completion if x is not None]),
        "completion_tokens_p95": percentile([x for x in completion if x is not None], .95),
        "total_tokens_sum": sum(x for x in total if x is not None),
        "missing_token_usage_records": sum(p is None or c is None or t is None for p, c, t in zip(prompt, completion, total)),
    }


def validate_calibration(rows, gates, risk_penalty, review_cost, minimum_support):
    assert_equal(set(("G", "R", "C")) <= set(gates), True, "Frozen G/R/C gates must all exist")
    expected_baseline = rates_for(rows, "A", gates, risk_penalty, review_cost)
    for key in ("correct", "severe", "protected_severe", "reuses", "accuracy", "ordinary_utility"):
        assert_close(gates["baseline_calibration"][key], expected_baseline[key], "Calibration baseline changed")
    for policy in ("G", "R", "C"):
        saved = gates[policy]
        for key in ("other_threshold", "protected_threshold"):
            if not isinstance(saved[key], (int, float)) or not math.isfinite(saved[key]):
                raise AnalysisError(f"Invalid saved {policy} threshold")
        matching = [candidate for candidate in gates["grid"]
                    if candidate["other_threshold"] == saved["other_threshold"]
                    and candidate["protected_threshold"] == saved["protected_threshold"]]
        assert_equal(len(matching), 1, "Saved gate does not identify a unique frozen grid rule")
        replay = rates_for(rows, policy, gates, risk_penalty, review_cost)
        for key in ("correct", "severe", "protected_severe", "reuses", "accuracy", "ordinary_utility"):
            assert_close(saved[key], replay[key], f"Saved {policy} calibration record disagrees with replay")
        assert_close(saved["utility"], replay["risk_utility"], "Saved risk utility disagrees with frozen rule")
        if not (replay["reuses"] == 0 or replay["reuses"] >= minimum_support):
            raise AnalysisError(f"Saved {policy} gate violates frozen support rule")
        if policy == "C" and (replay["severe"] > expected_baseline["severe"]
                              or replay["protected_severe"] > expected_baseline["protected_severe"]):
            raise AnalysisError("Saved C gate violates its calibration screening constraints")
    # Deliberately do not rerun maximisation or choose a replacement threshold.


def analyse(root: Path, models, datasets):
    validate_complete(root, models, datasets)
    protocol_path = root / "prepared/protocol.json"
    protocol = load_json(protocol_path)
    assert_equal(digest(protocol_path), (root / "prepared/protocol.sha256").read_text().strip(), "Frozen protocol digest mismatch")
    assert_equal(protocol["seed"], SEED, "Unexpected frozen experiment seed")
    grid = protocol["policy_grid"]
    risk_penalty = grid["risk_penalty"]
    review_cost = grid["review_cost_per_reused_memory"]
    minimum_support = grid["minimum_calibration_reuse"]
    selections = protocol["selections"]
    summary, per_question, comparisons, calibration, event_rows, resource_rows, run_rows = [], [], [], [], [], [], []
    warnings = []
    input_digests = {str(protocol_path.relative_to(root)): digest(protocol_path)}
    for model in models:
        if model not in protocol["models"]:
            raise AnalysisError(f"Model {model} is absent from the frozen protocol")
        directory = root / "results" / model
        completion = load_json(directory / "run_complete.json")
        calibration_complete = load_json(directory / "calibration_complete.json")
        assert_equal(completion["model"], model, "Completion model mismatch")
        assert_equal(calibration_complete["model"], model, "Calibration marker model mismatch")
        events = load_jsonl(directory / "generations.jsonl")
        generations = {}
        for event in events:
            assert_equal(event["model"], model, "Generation model mismatch")
            assert_equal(hashlib.sha256(event["prompt"].encode()).hexdigest(), event["prompt_hash"], "Prompt hash mismatch")
            previous = generations.get(event["prompt_hash"])
            if previous is not None:
                assert_equal(previous["raw"], event["raw"], "Duplicate prompt hash has divergent outputs")
                warnings.append(f"{model}: duplicated logged generation for prompt {event['prompt_hash'][:12]}; both events retained in observed resource totals.")
            generations[event["prompt_hash"]] = event
        origin_split = {}
        for dataset in datasets:
            for split in ("train", "calibration", "test"):
                for item in selections[dataset][split]["ids"]:
                    key = (dataset, item)
                    if key in origin_split:
                        raise AnalysisError("Frozen IDs repeat across phases")
                    origin_split[key] = "development" if split == "train" else split
        actual_groups = defaultdict(list)
        first_test_start = None
        for index, event in enumerate(events):
            split = origin_split.get((event["dataset"], event["id"]), "unassigned")
            end_time = utc(event["utc"])
            start_time = end_time - timedelta(seconds=float(event["seconds"]))
            if split == "test":
                first_test_start = min(first_test_start, start_time) if first_test_start else start_time
            actual_groups[(event["dataset"], split, "ALL")].append(event)
            actual_groups[(event["dataset"], split, event["condition"])].append(event)
            event_rows.append({
                "model": model, "event_index": index, "dataset": event["dataset"], "split": split,
                "origin_id": event["id"], "logged_condition": event["condition"],
                "memory_id": event["memory_id"], "prompt_hash": event["prompt_hash"],
                "seconds": event["seconds"], "prompt_tokens": token(event["usage"], "prompt_tokens"),
                "completion_tokens": token(event["usage"], "completion_tokens"),
                "total_tokens": token(event["usage"], "total_tokens"),
                "finish_reason": event["finish_reason"], "utc": event["utc"],
            })
        if first_test_start is None:
            raise AnalysisError(f"No held-out generation events found for completed run {model}")
        if utc(calibration_complete["utc"]) > first_test_start:
            raise AnalysisError("Calibration completion marker is later than first held-out generation")
        for (dataset, split, condition), group_events in sorted(actual_groups.items()):
            row = {"model": model, "dataset": dataset, "split": split, "logged_condition": condition,
                   "cost_interpretation": "Actual logged generation events; condition is the first cache-miss caller",
                   **describe_cost(group_events)}
            row["n_actual_generation_events"] = row.pop("n_traces")
            if condition == "ALL" and split in ("calibration", "test"):
                requested_slots = 3 * selections[dataset][split]["n"]
                row["requested_policy_slots"] = requested_slots
                row["prompt_identical_reuse_slots"] = requested_slots - row["n_unique_prompts"]
            else:
                row["requested_policy_slots"] = None
                row["prompt_identical_reuse_slots"] = None
            resource_rows.append(row)
        run_rows.append({
            "model": model, "logged_run_started_utc": completion["started_utc"],
            "logged_run_completed_utc": completion["completed_utc"],
            "logged_run_elapsed_seconds": (utc(completion["completed_utc"]) - utc(completion["started_utc"])).total_seconds(),
            "threads": completion.get("threads"), "llama_cpp": completion.get("llama_cpp"),
            "n_actual_generation_events": len(events), **describe_cost(events),
            "note": "Marker elapsed time excludes model loading; a resumed run can have earlier cached events. Generation sums are not deployment latency comparisons.",
        })
        for dataset in datasets:
            gate_path = directory / f"{dataset}_frozen_gates.json"
            gates = load_json(gate_path)
            assert_equal(gates["dataset"], dataset, "Gate dataset mismatch")
            if utc(gates["frozen_utc"]) > first_test_start:
                raise AnalysisError(f"{model}/{dataset} gate was not frozen before held-out generation")
            memory_path = directory / f"{dataset}_memories.json"
            memories = load_json(memory_path)
            train_ids = set(selections[dataset]["train"]["ids"])
            if not {m["id"] for m in memories} <= train_ids:
                raise AnalysisError("Correction memory includes a non-development source")
            cal_rows, _ = read_validated_rows(root, directory, dataset, "calibration", selections, generations)
            validate_calibration(cal_rows, gates, risk_penalty, review_cost, minimum_support)
            baseline_cal = rates_for(cal_rows, "A", gates, risk_penalty, review_cost)
            for policy in POLICIES:
                metrics = rates_for(cal_rows, policy, gates, risk_penalty, review_cost)
                saved = gates[policy] if policy in ("G", "R", "C") else {}
                calibration.append({
                    "model": model, "dataset": dataset, "policy": policy, "label": LABELS[policy],
                    "n_development": selections[dataset]["train"]["n"], "n_correction_memories": len(memories),
                    "n_calibration": len(cal_rows), **metrics,
                    "other_threshold": saved.get("other_threshold"), "protected_threshold": saved.get("protected_threshold"),
                    "passes_support_screen": metrics["reuses"] == 0 or metrics["reuses"] >= minimum_support,
                    "passes_observed_severe_screens": metrics["severe"] <= baseline_cal["severe"] and metrics["protected_severe"] <= baseline_cal["protected_severe"],
                    "frozen_utc": gates["frozen_utc"],
                })
            rows, inputs = read_validated_rows(root, directory, dataset, "test", selections, generations)
            clusters = [row["cluster"] for row in rows]
            scores = {p: [selected_prediction(row, p, gates)[0]["score"] for row in rows] for p in POLICIES}
            comparison_cache = {}
            def compare(baseline, candidate):
                key = (baseline, candidate)
                if key not in comparison_cache:
                    comparison_cache[key] = paired_results(scores[baseline], scores[candidate], clusters)
                return comparison_cache[key]
            for policy in POLICIES:
                measures = rates_for(rows, policy, gates, risk_penalty, review_cost)
                against_a = compare("A", policy)
                selected = [selected_prediction(row, policy, gates) for row in rows]
                traces = [entry[0] for entry in selected]
                scoped_available = sum(bool(row["has_scoped_memory"]) for row in rows)
                if policy == "A":
                    available = 0
                elif policy == "N":
                    available = sum(row["predictions"]["N"]["memory_id"] is not None for row in rows)
                else:
                    available = scoped_available
                saved = gates[policy] if policy in ("G", "R", "C") else {}
                record = {
                    "model": model, "dataset": dataset, "policy": policy, "label": LABELS[policy],
                    "split": "test", "n_questions": len(rows), "n_clusters": len(set(clusters)),
                    "cluster_unit": "company" if dataset == "finqa" else "context",
                    "n_correction_memories": len(memories), **measures,
                    "memory_available_n": available,
                    "memory_reuse_given_available": measures["reuses"] / available if available else None,
                    "memory_rejected_n": available - measures["reuses"],
                    "other_threshold": saved.get("other_threshold"), "protected_threshold": saved.get("protected_threshold"),
                    "corrected_errors_vs_A": against_a["corrected_errors"],
                    "introduced_errors_vs_A": against_a["introduced_errors"],
                    "cost_interpretation": "Selected-output trace summaries, not independently measured deployed policy latency",
                    **{f"selected_trace_{key}": value for key, value in describe_cost(traces).items()},
                }
                for metric, estimate in against_a["metrics"].items():
                    interval = estimate["candidate_ci"]
                    record[f"{metric}_ci_low"] = interval[0] if interval else None
                    record[f"{metric}_ci_high"] = interval[1] if interval else None
                summary.append(record)
                for source, original, choice in zip(rows, inputs, selected):
                    prediction, base, reused, threshold = choice
                    scored = prediction["score"]
                    generation = generations[prediction["prompt_hash"]]
                    per_question.append({
                        "model": model, "dataset": dataset, "split": "test", "id": source["id"],
                        "cluster": source["cluster"], "context_id": source["context_id"], "company": source.get("company"),
                        "question": original["question"], "family": source["family"], "protected": source["protected"],
                        "policy": policy, "selected_generated_policy": base, "reused_memory": reused,
                        "memory_id": prediction["memory_id"], "has_scoped_memory": source["has_scoped_memory"],
                        "scoped_similarity": source["scoped_similarity"], "naive_similarity": source["naive_similarity"],
                        "active_threshold": threshold, "target": source["target"],
                        "value": scored["value"], "raw": generation["raw"], "expression": scored["expression"],
                        "parse_error": scored["parse_error"], **{key: scored[key] for key in SCORE_FLAGS},
                        "absolute_error": scored["absolute_error"], "relative_absolute_error": scored["relative_absolute_error"],
                        "prompt_hash": prediction["prompt_hash"], "trace_origin_id": generation["id"],
                        "selected_trace_seconds": prediction["seconds"],
                        "prompt_tokens": token(prediction["usage"], "prompt_tokens"),
                        "completion_tokens": token(prediction["usage"], "completion_tokens"),
                        "total_tokens": token(prediction["usage"], "total_tokens"),
                    })
            for candidate, baseline in CONTRASTS:
                result = compare(baseline, candidate)
                comparisons.append({
                    "model": model, "dataset": dataset, "comparison": f"{candidate}_vs_{baseline}",
                    "candidate_policy": candidate, "baseline_policy": baseline,
                    "principal_constraint_contrast": candidate == "C" and baseline == "R",
                    "cluster_unit": "company" if dataset == "finqa" else "context", **result,
                })
                warnings.extend(f"{model}/{dataset}/{candidate}-{baseline}: {w}" for w in result["warnings"])
            for path in (gate_path, memory_path, directory / f"{dataset}_calibration_scored.jsonl", directory / f"{dataset}_test_scored.jsonl"):
                input_digests[str(path.relative_to(root))] = digest(path)
        for path in (directory / "run_complete.json", directory / "calibration_complete.json", directory / "generations.jsonl"):
            input_digests[str(path.relative_to(root))] = digest(path)
    return {
        "analysis": {
            "created_utc": datetime.now(timezone.utc).isoformat(), "n_boot": N_BOOT, "seed": SEED,
            "confidence": .95, "models": list(models), "datasets": list(datasets), "policy_labels": LABELS,
            "difference_direction": "candidate minus baseline; positive accuracy and negative error differences favour candidate",
            "primary_contrast": "C versus R isolates the addition of the empirical severe-error admission constraints",
            "accuracy_definition": "absolute error <= max(1e-4, 0.01 * abs(target))",
            "execution_exact_definition": "Prediction and target equal after rounding both to 5 decimal places; not the official full-task metric",
            "severe_definition": "Invalid output OR absolute error / max(abs(target), 0.01) > 0.5",
            "scale_definition": "Approximately 100 or 0.01 times nonzero target magnitude, with 1% relative tolerance",
            "sign_definition": "Prediction times target is negative; invalid answers counted separately",
            "bootstrap": "Paired, question-weighted cluster percentile bootstrap; FinQA company, TAT-QA context",
            "inference_limits": [
                "Intervals condition on the sampled benchmark protocol, fitted correction banks, frozen gates and deterministic model outputs; calibration-selection and training uncertainty are not resampled.",
                "Separate dataset/model panels; no pooled confidence interval or cross-model independence assumption.",
                "Comparisons and secondary metrics are reported without a multiplicity adjustment; exploratory intervals do not establish population risk guarantees.",
                "An empirical no-increase constraint on calibration severe errors is not a safety certificate on held-out data or deployment.",
                "Generation event durations include the actual runtime's cache and scheduling conditions; selected-trace totals are not independently observed deployed policy runtimes.",
                "Counterfactual output switching evaluates a technical correction-memory policy, not causal manager learning or realised financial value.",
            ],
            "analysis_script_sha256": digest(Path(__file__)),
            "evaluation_script_sha256": digest(Path(__file__).with_name("evaluation.py")),
            "experiment_script_sha256": digest(Path(__file__).with_name("experiment.py")),
            "source_sha256": input_digests,
        },
        "summary": summary, "comparisons": comparisons, "calibration": calibration,
        "generation_summary": resource_rows, "model_run_summary": run_rows,
        "warnings": sorted(set(warnings)),
        "_per_question": per_question, "_generation_events": event_rows,
    }


def atomic_text(path: Path, text: str):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def write_csv(path: Path, rows):
    if not rows:
        raise AnalysisError(f"Refusing to write an empty results CSV: {path.name}")
    fields = list(dict.fromkeys(key for row in rows for key in row))
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    atomic_text(path, buffer.getvalue())


def flattened_comparisons(rows):
    output = []
    for row in rows:
        record = {key: value for key, value in row.items() if key not in ("metrics", "warnings")}
        record["warnings"] = " | ".join(row["warnings"])
        for metric, values in row["metrics"].items():
            for key, value in values.items():
                if key.endswith("_ci"):
                    record[f"{metric}_{key}_low"] = value[0] if value else None
                    record[f"{metric}_{key}_high"] = value[1] if value else None
                else:
                    record[f"{metric}_{key}"] = value
        output.append(record)
    return output


def make_plots(output: Path, result: dict):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.titlesize": 10,
                         "axes.labelsize": 9.5, "xtick.labelsize": 9.5, "ytick.labelsize": 9.5,
                         "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42,
                         "savefig.dpi": 220})
    panels = [(model, dataset) for model in result["analysis"]["models"] for dataset in result["analysis"]["datasets"]]
    columns = min(2, len(panels))
    rows_n = math.ceil(len(panels) / columns)
    colours = {"A": "#667085", "N": "#A6AAB2", "B": "#D99526", "G": "#0C8A80", "R": "#8264AD", "C": "#194C78"}
    for metric, label, name in (("accuracy", "Numerical accuracy (%)", "accuracy_by_policy"),
                                 ("severe_rate", "Severe numerical error (%)", "severe_error_by_policy")):
        fig, axes = plt.subplots(rows_n, columns, figsize=(6.5, 3.2 * rows_n), squeeze=False, layout="constrained")
        for axis, (model, dataset) in zip(axes.flat, panels):
            data = {row["policy"]: row for row in result["summary"] if row["model"] == model and row["dataset"] == dataset}
            for index, policy in enumerate(POLICIES):
                row = data[policy]
                value = 100 * row[metric]
                low, high = row[f"{metric}_ci_low"], row[f"{metric}_ci_high"]
                if low is not None and high is not None:
                    axis.vlines(index, 100 * low, 100 * high, color=colours[policy], linewidth=1.5)
                    axis.hlines([100 * low, 100 * high], index - .08, index + .08, color=colours[policy], linewidth=1.5)
                axis.scatter(index, value, color=colours[policy], s=40, zorder=3)
            first = data["A"]
            axis.set_title(f"{DATASET_LABELS.get(dataset, dataset)}\n{MODEL_LABELS.get(model, model)}")
            axis.set_xticks(range(len(POLICIES)), POLICIES)
            axis.set_ylim(0, 100)
            axis.set_ylabel(label)
            axis.set_xlabel(f"Frozen policy\nn = {first['n_questions']}; {first['n_clusters']} {first['cluster_unit']} clusters")
            axis.grid(axis="y", alpha=.22)
        for axis in list(axes.flat)[len(panels):]:
            axis.set_visible(False)
        fig.suptitle(label + "\n95% cluster bootstrap intervals", fontsize=11.5)
        for extension in ("png", "pdf"):
            fig.savefig(output / f"{name}.{extension}", bbox_inches="tight")
        plt.close(fig)
    fig, axes = plt.subplots(rows_n, columns, figsize=(6.5, 3.2 * rows_n), squeeze=False, layout="constrained")
    maximum = max(max(row["corrected_errors"], row["introduced_errors"]) for row in result["comparisons"])
    bound = max(3, maximum + 2)
    for axis, (model, dataset) in zip(axes.flat, panels):
        data = {row["comparison"]: row for row in result["comparisons"] if row["model"] == model and row["dataset"] == dataset}
        labels = [f"{candidate} − {baseline}" for candidate, baseline in CONTRASTS]
        chosen = [data[f"{candidate}_vs_{baseline}"] for candidate, baseline in CONTRASTS]
        y = np.arange(len(chosen))
        positive = [row["corrected_errors"] for row in chosen]
        negative = [-row["introduced_errors"] for row in chosen]
        axis.barh(y, positive, color="#287D6D", label="Corrected errors")
        axis.barh(y, negative, color="#BC6B3C", label="Introduced errors")
        for index, (good, bad) in enumerate(zip(positive, negative)):
            if good:
                axis.text(good + .18, index, str(good), va="center", ha="left", fontsize=9.5)
            if bad:
                axis.text(bad - .18, index, str(-bad), va="center", ha="right", fontsize=9.5)
        axis.axvline(0, color="#475467", linewidth=.8)
        axis.set_yticks(y, labels)
        axis.invert_yaxis()
        axis.set_xlim(-bound, bound)
        axis.set_title(f"{DATASET_LABELS.get(dataset, dataset)}\n{MODEL_LABELS.get(model, model)}")
        axis.set_xlabel("Changed answers (count)")
        axis.grid(axis="x", alpha=.18)
    for axis in list(axes.flat)[len(panels):]:
        axis.set_visible(False)
    handles, _ = axes.flat[0].get_legend_handles_labels()
    fig.legend([handles[1], handles[0]], ["Introduced errors (left)", "Corrected errors (right)"],
               loc="outside lower center", ncol=2, frameon=False, fontsize=9.5)
    fig.suptitle("Changes relative to each comparator", fontsize=11.5)
    for extension in ("png", "pdf"):
        fig.savefig(output / f"paired_error_changes.{extension}", bbox_inches="tight")
    plt.close(fig)


def write_outputs(output, result, plots):
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "summary.csv", result["summary"])
    write_csv(output / "per_question_policy.csv", result.pop("_per_question"))
    write_csv(output / "generation_events.csv", result.pop("_generation_events"))
    write_csv(output / "paired_comparisons.csv", flattened_comparisons(result["comparisons"]))
    write_csv(output / "calibration_summary.csv", result["calibration"])
    write_csv(output / "generation_summary.csv", result["generation_summary"])
    write_csv(output / "model_run_summary.csv", result["model_run_summary"])
    atomic_text(output / "summary.json", json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    atomic_text(output / "paired_comparisons.json", json.dumps(result["comparisons"], indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    if plots:
        make_plots(output, result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--models", nargs="+", default=["qwen05", "qwen15"])
    parser.add_argument("--datasets", nargs="+", default=["finqa", "tatqa"])
    parser.add_argument("--no-plots", action="store_true", help="Write all tabular results without rendering figures")
    args = parser.parse_args()
    if len(set(args.models)) != len(args.models) or len(set(args.datasets)) != len(args.datasets):
        parser.error("Duplicate models/datasets are not allowed")
    if not set(args.datasets) <= {"finqa", "tatqa"}:
        parser.error("Unknown dataset")
    try:
        result = analyse(args.root.resolve(), args.models, args.datasets)
        write_outputs(args.root.resolve() / "results", result, plots=not args.no_plots)
    except (AnalysisError, KeyError, ValueError, OSError) as exc:
        print(f"Analysis failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"status": "complete", "summary": str(args.root.resolve() / "results/summary.json"),
                      "panels": len(args.models) * len(args.datasets), "policy_rows": len(result["summary"]),
                      "paired_contrasts": len(result["comparisons"]), "warnings": result["warnings"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
