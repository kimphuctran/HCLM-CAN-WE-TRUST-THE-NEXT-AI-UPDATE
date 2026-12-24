"""Read-only provenance and sequence audit for the frozen QA experiment.

Run after inference completes. The script prints JSON to stdout and does not
change source, selections, predictions, memories, gates, or result files. It
reconstructs prompts from content-only inputs and training memories, recomputes
calibration selection without consulting test outcomes, and checks chronology.
It is a consistency audit, not a population-risk certificate or proof against
deliberate retrospective modification of local timestamped files.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timedelta
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
from typing import Any

sys.dont_write_bytecode = True


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def timestamp(text: str) -> datetime:
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if value.tzinfo is None:
        raise ValueError("An audit timestamp must include a timezone")
    return value


def generation_started(record: dict) -> datetime:
    """Infer call start from its recorded completion time and measured duration."""
    duration = float(record["seconds"])
    if not math.isfinite(duration) or duration < 0:
        raise ValueError("Invalid recorded inference duration")
    return timestamp(record["utc"]) - timedelta(seconds=duration)


def numerically_equal(left: Any, right: Any) -> bool:
    if isinstance(left, bool) or isinstance(right, bool):
        return left is right
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return math.isclose(left, right, rel_tol=1e-12, abs_tol=1e-12)
    return left == right


class Audit:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.pending: list[str] = []
        self.checks = Counter()
        self.report: dict[str, Any] = {"root": str(self.root), "models": {}}
        self.amendment = None
        self.archive = None
        self.archived_generations: dict[str, dict[str, list[dict]]] = {}

    def check(self, condition: bool, message: str, kind: str) -> bool:
        self.checks[kind] += 1
        if not condition:
            self.errors.append(message)
        return condition

    def read_json(self, path: Path, *, required: bool = True) -> Any:
        if not path.exists():
            (self.pending if required else self.warnings).append(f"Missing {path.relative_to(self.root)}")
            return None
        try:
            return json.loads(path.read_text())
        except (ValueError, OSError) as exc:
            self.errors.append(f"Cannot read {path.relative_to(self.root)}: {exc}")
            return None

    def read_jsonl(self, path: Path) -> list[dict[str, Any]] | None:
        if not path.exists():
            self.pending.append(f"Missing {path.relative_to(self.root)}")
            return None
        try:
            return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        except (ValueError, OSError) as exc:
            self.errors.append(f"Cannot read {path.relative_to(self.root)}: {exc}")
            return None

    def compare_fields(self, actual: dict, expected: dict, fields, label: str, kind: str):
        for field in fields:
            self.check(field in actual and numerically_equal(actual[field], expected[field]),
                       f"{label}: inconsistent {field}", kind)

    def load_frozen_inputs(self):
        prepared = self.root / "prepared"
        protocol = self.read_json(prepared / "protocol.json")
        if protocol is None:
            return None
        declared_hash = (prepared / "protocol.sha256")
        if declared_hash.exists():
            self.check(sha256_file(prepared / "protocol.json") == declared_hash.read_text().strip(),
                       "Protocol SHA256 differs from frozen sidecar", "protocol_hash")
        else:
            self.errors.append("Missing protocol.sha256")
        sources = self.read_json(prepared / "run_source_manifest.json", required=False)
        self.source_frozen = timestamp(sources["frozen_utc"]) if sources else None
        if sources:
            for name, expected in sources["files"].items():
                path = self.root / name
                self.check(path.is_file() and sha256_file(path) == expected,
                           f"Frozen source changed or absent: {name}", "source_hash")
        else:
            self.warnings.append("Source immutability and its freeze time cannot be verified.")
        self.protocol = protocol
        self.protocol_frozen = timestamp(protocol["frozen_utc"])
        self.inputs = {}
        self.gold = {}
        for dataset, parts in protocol["selections"].items():
            self.inputs[dataset] = {}; self.gold[dataset] = {}
            for split, selection in parts.items():
                input_path = prepared / f"{dataset}_{split}_inputs.jsonl"
                gold_path = prepared / f"{dataset}_{split}_gold.jsonl"
                for path, key in ((input_path, "input_sha256"), (gold_path, "gold_sha256")):
                    self.check(path.is_file() and sha256_file(path) == selection[key],
                               f"Frozen data changed: {path.name}", "data_hash")
                rows = self.read_jsonl(input_path)
                labels = self.read_jsonl(gold_path)
                if rows is None or labels is None:
                    continue
                self.check([r["id"] for r in rows] == selection["ids"],
                           f"{dataset}/{split}: IDs or their order changed", "frozen_selection")
                self.check(len(rows) == len({r["id"] for r in rows}) == selection["n"],
                           f"{dataset}/{split}: duplicated or missing IDs", "frozen_selection")
                allowed = {"dataset", "split", "id", "context_id", "report_id", "company", "context", "question", "question_order"}
                for row in rows:
                    self.check(set(row) <= allowed, f"{dataset}/{split}/{row['id']}: unexpected content-only field", "input_schema")
                    context_allowed = {"table", "pre_text", "post_text", "paragraphs"}
                    self.check(set(row["context"]) <= context_allowed,
                               f"{dataset}/{split}/{row['id']}: unexpected context field", "input_schema")
                    for paragraph in row["context"].get("paragraphs", []):
                        self.check(set(paragraph) <= {"order", "text"},
                                   f"{dataset}/{split}/{row['id']}: supervised paragraph metadata", "input_schema")
                self.inputs[dataset][split] = {r["id"]: r for r in rows}
                self.gold[dataset][split] = {r["id"]: r for r in labels}
            for left, right in (("train", "calibration"), ("train", "test"), ("calibration", "test")):
                a = self.inputs[dataset].get(left, {}); b = self.inputs[dataset].get(right, {})
                self.check(not (set(a) & set(b)), f"{dataset}: {left}/{right} ID overlap", "split_separation")
                self.check(not ({r["context_id"] for r in a.values()} & {r["context_id"] for r in b.values()}),
                           f"{dataset}: {left}/{right} context overlap", "split_separation")
                if dataset == "finqa":
                    self.check(not ({r["company"] for r in a.values()} & {r["company"] for r in b.values()}),
                               f"FinQA: {left}/{right} company overlap", "split_separation")
        self.report["data_grouping_limits"] = [
            "FinQA is checked at company level.",
            "TAT-QA release lacks reliable report/company IDs; context separation is not a report-level independence guarantee.",
        ]
        self.audit_target_normalisation_and_amendment()
        return protocol

    def audit_target_normalisation_and_amendment(self):
        """Check canonical labels and the declared amendment without predictions."""
        sys.path.insert(0, str(self.root / "src"))
        from unit_normalization import canonical_finqa_target
        normalisation_counts = {}
        for split, rows in self.inputs.get("finqa", {}).items():
            counts = Counter()
            for source, row in rows.items():
                gold = self.gold["finqa"][split][source]
                computed = canonical_finqa_target(row, gold)
                counts[computed["status"]] += 1
                self.check(numerically_equal(gold["target"], computed["target"]),
                           f"FinQA/{split}/{source}: prepared target is not canonical", "canonical_target")
                self.check(gold.get("unit_normalization") == computed,
                           f"FinQA/{split}/{source}: unit metadata differs from recomputed evidence", "canonical_target_metadata")
            normalisation_counts[split] = dict(counts)
        self.report["canonical_finqa_labels"] = normalisation_counts

        path = self.root / "prepared/amendment.json"
        if not path.exists():
            return
        amendment = self.read_json(path)
        if amendment is None:
            return
        self.amendment = amendment
        archive = (self.root / amendment["archive"]).resolve()
        if not self.check(archive.is_relative_to(self.root),
                          "Amendment archive is outside the experiment directory", "amendment_provenance"):
            return
        self.archive = archive
        original_protocol_path = archive / "prepared/protocol.json"
        original_protocol = self.read_json(original_protocol_path)
        if original_protocol is None:
            return
        self.check(sha256_file(original_protocol_path) == amendment["original_protocol_sha256"],
                   "Original archived protocol hash differs from the amendment", "amendment_provenance")
        self.check(timestamp(amendment["recorded_utc"]) <= self.source_frozen if self.source_frozen else False,
                   "Amendment was not recorded before the final source manifest", "amendment_chronology")
        actual_changes = []
        for dataset, parts in self.inputs.items():
            for split, rows in parts.items():
                old_inputs_path = archive / f"prepared/{dataset}_{split}_inputs.jsonl"
                old_gold_path = archive / f"prepared/{dataset}_{split}_gold.jsonl"
                selection = original_protocol["selections"][dataset][split]
                for old_path, key in ((old_inputs_path, "input_sha256"), (old_gold_path, "gold_sha256")):
                    self.check(old_path.is_file() and sha256_file(old_path) == selection[key],
                               f"Archived frozen data changed: {dataset}/{split}/{key}", "amendment_provenance")
                old_inputs = self.read_jsonl(old_inputs_path)
                old_gold = self.read_jsonl(old_gold_path)
                if old_inputs is None or old_gold is None:
                    continue
                self.check(list(rows) == [r["id"] for r in old_inputs],
                           f"{dataset}/{split}: amendment changed selected IDs/order", "amendment_selection")
                self.check(list(rows.values()) == old_inputs,
                           f"{dataset}/{split}: amendment changed content-only input records", "amendment_selection")
                old_labels = {r["id"]: r for r in old_gold}
                for source in rows:
                    new, old = self.gold[dataset][split][source], old_labels[source]
                    ignored = {"target", "unit_normalization"}
                    self.check({k: v for k, v in new.items() if k not in ignored} == {k: v for k, v in old.items() if k not in ignored},
                               f"{dataset}/{split}/{source}: amendment changed an original annotation", "amendment_annotation_preservation")
                    if not numerically_equal(new["target"], old["target"]):
                        actual_changes.append({"dataset": dataset, "split": split, "id": source,
                                               "old_target": old["target"], "canonical_target": new["target"]})
        declared = amendment["changes"]
        identity = lambda item: (item["dataset"], item["split"], item["id"])
        self.check(len(actual_changes) == len(declared) == 1,
                   "The declared sole target amendment is not the sole actual change", "amendment_target_changes")
        self.check({identity(x) for x in actual_changes} == {identity(x) for x in declared},
                   "Actual amended target IDs differ from the documented amendment", "amendment_target_changes")
        documented = {identity(x): x for x in declared}
        for change in actual_changes:
            original = documented.get(identity(change))
            if original is not None:
                self.compare_fields(original, change, ("old_target", "canonical_target"),
                                    "Documented target amendment", "amendment_target_changes")
                active_metadata = self.gold[change["dataset"]][change["split"]][change["id"]].get("unit_normalization")
                self.check(original.get("unit_normalization") == active_metadata,
                           "Documented amendment evidence differs from prepared metadata", "amendment_target_changes")
        for split, field in (("test", "held_out_targets_changed"), ("calibration", "calibration_targets_changed")):
            count = sum(x["split"] == split for x in actual_changes)
            self.check(count == amendment[field] == 0,
                       f"The amendment changed {split} targets", "amendment_target_changes")
        self.check(amendment["unchanged_selection_ids"] is True,
                   "Amendment does not declare unchanged selected IDs", "amendment_selection")
        self.report["pre_test_amendment"] = {
            "recorded_utc": amendment["recorded_utc"], "archive": amendment["archive"],
            "actual_target_changes": actual_changes,
            "declared_retained_memory_free_generation_counts": amendment["retained_memory_free_generation_counts"],
            "other_pre_test_changes": amendment.get("other_pre_test_changes", []),
        }

    def load_archived_generations(self, model: str):
        if model in self.archived_generations:
            return self.archived_generations[model]
        self.archived_generations[model] = {}
        if self.archive is None:
            return self.archived_generations[model]
        records = self.read_jsonl(self.archive / f"results/{model}/generations.jsonl")
        if records is None:
            return self.archived_generations[model]
        test_ids = {source for parts in self.inputs.values() for source in parts["test"]}
        for record in records:
            self.check(record["id"] not in test_ids,
                       f"{model}: archived pre-amendment log contains a held-out ID", "archive_no_test_inference")
            self.check(hashlib.sha256(record["prompt"].encode()).hexdigest() == record["prompt_hash"],
                       f"{model}: archived prompt hash mismatch", "archive_prompt_hash")
            self.check(timestamp(record["utc"]) <= timestamp(self.amendment["recorded_utc"]),
                       f"{model}: archived generation occurred after the amendment", "amendment_chronology")
            self.archived_generations[model].setdefault(record["prompt_hash"], []).append(record)
        self.check(self.amendment.get("held_out_predictions_existed") is False,
                   "Amendment does not declare the absence of earlier held-out outputs", "archive_no_test_inference")
        return self.archived_generations[model]

    def authorised_retained_generation(self, model: str, record: dict, experiment) -> bool:
        """Allow only exact, archived, input-identical memory-free dev/cal calls."""
        if self.amendment is None or self.archive is None:
            return False
        dataset = record.get("dataset")
        if dataset not in self.inputs or record.get("memory_id") is not None:
            return False
        source = record.get("id")
        if any(source in parts["test"] for parts in self.inputs.values()):
            return False
        permissible = {**self.inputs[dataset]["train"], **self.inputs[dataset]["calibration"]}
        if source not in permissible:
            return False
        expected_prompt = experiment.make_prompt(permissible[source], None)
        if record.get("prompt") != expected_prompt:
            return False
        expected_hash = hashlib.sha256(expected_prompt.encode()).hexdigest()
        if record.get("prompt_hash") != expected_hash:
            return False
        archived = self.load_archived_generations(model)
        # Full record equality includes prompt, raw output, hash, duration, UTC,
        # token usage, original condition, model, ID and every other field.
        return any(record == original for original in archived.get(expected_hash, []))

    def correction_audit(self, dataset: str, memories: list, experiment, score_prediction):
        train = self.inputs[dataset]["train"]
        train_gold = self.gold[dataset]["train"]
        heldout = set(self.inputs[dataset]["calibration"]) | set(self.inputs[dataset]["test"])
        counts = Counter(total_memories=len(memories))
        self.check(len(memories) == len({m["id"] for m in memories}),
                   f"{dataset}: duplicated correction IDs", "memory_provenance")
        for memory in memories:
            source = memory["id"]
            if not self.check(source in train and source not in heldout,
                              f"{dataset}: non-development source memory {source}", "memory_provenance"):
                continue
            original = train_gold[source]
            self.check(numerically_equal(memory["target"], original["target"]),
                       f"{dataset}/{source}: correction target differs from training annotation", "correction_target")
            self.check(memory["question"] == train[source]["question"] and memory["family"] == experiment.family(train[source]["question"]),
                       f"{dataset}/{source}: correction question/family mismatch", "memory_provenance")
            prior = score_prediction(memory["prior_raw"], original["target"])
            self.check(not prior["correct"], f"{dataset}/{source}: memory was not a development error", "correction_source_error")
            calculation = memory.get("calculation", "")
            if calculation:
                counts["calculation_shown"] += 1
                self.check(score_prediction(calculation, original["target"])["correct"],
                           f"{dataset}/{source}: displayed calculation contradicts canonical target", "correction_calculation")
            else:
                counts["target_and_lesson_only"] += 1
                self.check("Expert correction:" not in experiment.correction_block(memory),
                           f"{dataset}/{source}: unvalidated source-program fallback entered prompt", "correction_calculation")
            self.check(bool(memory.get("calculation_validated")) == bool(calculation),
                       f"{dataset}/{source}: calculation validation flag mismatch", "correction_calculation")
            raw_calc = experiment.program_expression(original.get("program", "")) if dataset == "finqa" else original.get("derivation", "").replace(",", "")
            raw_score = score_prediction(raw_calc, original["target"])
            if not raw_calc:
                counts["untranslated_or_empty_source_expression"] += 1
            elif raw_score["invalid"]:
                counts["source_expression_unsupported_by_evaluator"] += 1
            elif not raw_score["correct"]:
                counts["unscaled_source_expression_differs_from_canonical_target"] += 1
            if dataset == "tatqa" and original.get("scale") == "percent":
                counts["percentage_memories"] += 1
                scaled_calc = f"({raw_calc})/100"
                scaled_score = score_prediction(scaled_calc, original["target"])
                if raw_score["correct"] and scaled_score["correct"]:
                    counts["both_scale_candidates_within_declared_tolerance"] += 1
                if calculation == scaled_calc:
                    counts["scaled_expression_selected"] += 1
                elif calculation == raw_calc and calculation:
                    counts["original_fraction_expression_selected"] += 1
                elif not calculation:
                    counts["percentage_target_lesson_fallback"] += 1
            if not calculation:
                if not raw_calc:
                    counts["fallback_untranslated_or_empty_expression"] += 1
                elif raw_score["invalid"]:
                    counts["fallback_unsupported_expression"] += 1
                else:
                    counts["fallback_numeric_disagreement"] += 1
        return dict(counts)

    def audit_model(self, model: str, experiment, score_prediction):
        directory = self.root / "results" / model
        summary: dict[str, Any] = {"datasets": {}}
        self.report["models"][model] = summary
        generations = self.read_jsonl(directory / "generations.jsonl")
        if generations is None:
            return
        by_hash = {}
        retained = 0
        if self.amendment is not None:
            self.load_archived_generations(model)
        for generation in generations:
            hashed = hashlib.sha256(generation["prompt"].encode()).hexdigest()
            self.check(hashed == generation["prompt_hash"],
                       f"{model}/{generation['id']}: recorded prompt hash mismatch", "prompt_hash")
            if hashed in by_hash:
                self.check(generation["raw"] == by_hash[hashed]["raw"],
                           f"{model}: same prompt hash has conflicting cached generations", "cache_consistency")
            by_hash[hashed] = generation
            self.check(generation["model"] == model, f"{model}: different model in cache", "cache_consistency")
            if generation_started(generation) < self.protocol_frozen:
                allowed = self.authorised_retained_generation(model, generation, experiment)
                self.check(allowed,
                           f"{model}/{generation['id']}: pre-freeze generation is not an exact authorised memory-free dev/cal cache record", "retained_cache_provenance")
                retained += int(allowed)
            else:
                self.check(True, "", "chronology")
        summary["unique_generation_prompts"] = len(by_hash)
        summary["verified_retained_pre_freeze_memory_free_generations"] = retained
        if self.amendment is not None:
            declared_retained = self.amendment["retained_memory_free_generation_counts"].get(model)
            self.check(retained == declared_retained,
                       f"{model}: retained-cache count {retained} differs from documented {declared_retained}", "retained_cache_count")
        all_test_times = []; all_test_start_times = []; all_gate_times = []; all_cal_times = []
        for dataset in self.inputs:
            memories = self.read_json(directory / f"{dataset}_memories.json")
            gates = self.read_json(directory / f"{dataset}_frozen_gates.json")
            if memories is None:
                continue
            memory_map = {memory["id"]: memory for memory in memories}
            dataset_summary: dict[str, Any] = {"correction_validation": self.correction_audit(dataset, memories, experiment, score_prediction)}
            summary["datasets"][dataset] = dataset_summary
            retriever = experiment.MemoryRetriever(memories)
            expected_memory_ids = set()
            for source, row in self.inputs[dataset]["train"].items():
                prompt = experiment.make_prompt(row)
                generation = by_hash.get(hashlib.sha256(prompt.encode()).hexdigest())
                if generation is None:
                    self.pending.append(f"{model}/{dataset}: missing development generation {source}")
                elif not score_prediction(generation["raw"], self.gold[dataset]["train"][source]["target"])["correct"]:
                    expected_memory_ids.add(source)
            self.check(set(memory_map) == expected_memory_ids,
                       f"{model}/{dataset}: memories do not equal all observed development mistakes", "memory_source_set")
            split_rows = {}
            for split in ("calibration", "test"):
                scored = self.read_jsonl(directory / f"{dataset}_{split}_scored.jsonl")
                if scored is None:
                    continue
                split_rows[split] = scored
                selected = self.inputs[dataset][split]
                selected_ids = set(selected)
                actual_ids = [r["id"] for r in scored]
                self.check(len(actual_ids) == len(set(actual_ids)),
                           f"{model}/{dataset}/{split}: duplicate scored IDs", "scored_completeness")
                self.check(set(actual_ids) <= selected_ids,
                           f"{model}/{dataset}/{split}: unexpected scored IDs", "scored_completeness")
                if set(actual_ids) != selected_ids:
                    self.pending.append(f"{model}/{dataset}/{split}: {len(selected_ids - set(actual_ids))} selected records unfinished")
                dataset_summary[f"{split}_records"] = len(scored)
                for record in scored:
                    if record["id"] not in selected:
                        continue
                    row = selected[record["id"]]
                    target = self.gold[dataset][split][record["id"]]["target"]
                    naive, ns = retriever.retrieve(row, False)
                    scoped, ss = retriever.retrieve(row, True)
                    expected_features = {"naive_similarity": ns, "scoped_similarity": ss,
                                         "has_scoped_memory": scoped is not None,
                                         "family": experiment.family(row["question"]),
                                         "protected": experiment.protected(row), "target": target}
                    self.compare_fields(record, expected_features, expected_features,
                                        f"{model}/{dataset}/{record['id']}", "input_only_gate_features")
                    for policy, memory in (("A", None), ("N", naive), ("B", scoped)):
                        prediction = record["predictions"][policy]
                        expected_prompt = experiment.make_prompt(row, memory)
                        prompt_hash = hashlib.sha256(expected_prompt.encode()).hexdigest()
                        self.check(prediction["prompt_hash"] == prompt_hash,
                                   f"{model}/{dataset}/{record['id']}/{policy}: prompt reconstruction differs", "prompt_reconstruction")
                        self.check(prediction["memory_id"] == (memory["id"] if memory else None),
                                   f"{model}/{dataset}/{record['id']}/{policy}: source memory mismatch", "retrieval_provenance")
                        generation = by_hash.get(prediction["prompt_hash"])
                        if not self.check(generation is not None,
                                          f"{model}/{dataset}/{record['id']}/{policy}: generation missing from cache", "cache_reference"):
                            continue
                        self.check(generation["prompt"] == expected_prompt,
                                   f"{model}/{dataset}/{record['id']}/{policy}: cached prompt not reconstructed from permitted inputs", "prompt_reconstruction")
                        recomputed_score = score_prediction(generation["raw"], target)
                        self.compare_fields(prediction["score"], recomputed_score,
                                            ("value", "correct", "execution_exact", "severe", "invalid", "sign_error", "scale_error"),
                                            f"{model}/{dataset}/{record['id']}/{policy}", "score_consistency")
                        (all_test_times if split == "test" else all_cal_times).append(timestamp(generation["utc"]))
                        if split == "test":
                            all_test_start_times.append(generation_started(generation))
            if gates is not None:
                gate_time = timestamp(gates["frozen_utc"])
                all_gate_times.append(gate_time)
                calibration = split_rows.get("calibration")
                if calibration and len(calibration) == len(self.inputs[dataset]["calibration"]):
                    self.audit_gate_selection(model, dataset, gates, calibration, experiment)
                dataset_summary["gate_frozen_utc"] = gates["frozen_utc"]
                dataset_summary["gate_reuses_on_calibration"] = {p: gates[p]["reuses"] for p in ("G", "R", "C") if p in gates}
                if gates.get("C", {}).get("reuses") == 0:
                    dataset_summary["zero_memory_admission"] = "Valid frozen calibration outcome; no threshold retuning is implied."
                dataset_cal_times = [timestamp(g["utc"]) for g in generations
                                     if g["dataset"] == dataset and g["id"] in self.inputs[dataset]["calibration"]]
                if dataset_cal_times:
                    self.check(gate_time >= max(dataset_cal_times),
                               f"{model}/{dataset}: gate freeze predates calibration completion", "chronology")
        complete_cal = self.read_json(directory / "calibration_complete.json")
        complete_run = self.read_json(directory / "run_complete.json")
        if all_test_times:
            first_test, last_test = min(all_test_start_times), max(all_test_times)
            summary["first_test_generation_start_utc"] = first_test.isoformat()
            summary["last_test_generation_completion_utc"] = last_test.isoformat()
            self.check(len(all_gate_times) == len(self.inputs) and max(all_gate_times) <= first_test,
                       f"{model}: not all dataset gates frozen before first held-out generation", "chronology")
            self.check(self.protocol_frozen <= first_test,
                       f"{model}: held-out inference starts before the final protocol freeze", "chronology")
            if self.source_frozen:
                self.check(self.source_frozen <= first_test,
                           f"{model}: source manifest frozen after held-out generation began", "chronology")
            if complete_cal:
                self.check(timestamp(complete_cal["utc"]) <= first_test and timestamp(complete_cal["utc"]) >= max(all_gate_times),
                           f"{model}: calibration completion marker has inconsistent time", "chronology")
            if complete_run:
                self.check(timestamp(complete_run["completed_utc"]) >= last_test,
                           f"{model}: run completion marker predates last held-out generation", "chronology")
        else:
            self.pending.append(f"{model}: no completed held-out generation references yet")
        # Also inspect every logged record, including unused cache entries.
        for generation in generations:
            dataset = generation["dataset"]
            if dataset not in self.inputs:
                self.errors.append(f"{model}: unexpected dataset in generation log")
                continue
            all_inputs = {k: v for part in self.inputs[dataset].values() for k, v in part.items()}
            source = generation.get("memory_id")
            self.check(generation["id"] in all_inputs,
                       f"{model}: unselected question appears in generation log", "cache_selection")
            self.check(source is None or source in self.inputs[dataset]["train"],
                       f"{model}: non-development memory source in generation log", "memory_provenance")
            if generation["id"] in self.inputs[dataset]["test"] and all_gate_times:
                self.check(generation_started(generation) >= max(all_gate_times),
                           f"{model}: an unused held-out generation predates gate freeze", "chronology")

    def audit_gate_selection(self, model, dataset, gates, calibration, experiment):
        grid = self.protocol["policy_grid"]
        thresholds = grid["similarity_thresholds"]
        baseline = experiment.policy_summary(calibration, 1.01, 1.01)
        candidates = []
        for t0 in thresholds:
            for tp in thresholds:
                row = experiment.policy_summary(calibration, t0, tp)
                expected_utility = (row["correct"] - grid["risk_penalty"] * row["severe"]
                                    - grid["review_cost_per_reused_memory"] * row["reuses"]) / len(calibration)
                self.check(numerically_equal(row["utility"], expected_utility),
                           f"{model}/{dataset}: utility disagrees with frozen protocol", "gate_protocol")
                row["enough_support"] = row["reuses"] == 0 or row["reuses"] >= grid["minimum_calibration_reuse"]
                row["protected_admissible"] = row["severe"] <= baseline["severe"] and row["protected_severe"] <= baseline["protected_severe"]
                candidates.append(row)
        self.check(len(gates["grid"]) == len(candidates), f"{model}/{dataset}: gate grid size differs", "calibration_only_gate_selection")
        fields = ("other_threshold", "protected_threshold", "correct", "severe", "protected_severe", "reuses", "accuracy", "utility", "ordinary_utility", "enough_support", "protected_admissible")
        for saved, recomputed in zip(gates["grid"], candidates):
            self.compare_fields(saved, recomputed, fields,
                                f"{model}/{dataset}: saved gate grid", "calibration_only_gate_selection")
        for policy in ("G", "R", "C"):
            eligible = [r for r in candidates if r["enough_support"] and (policy != "C" or r["protected_admissible"])]
            objective = "ordinary_utility" if policy == "G" else "utility"
            chosen = max(eligible, key=lambda r: (r[objective], r["correct"], -r["reuses"], r["other_threshold"], r["protected_threshold"]))
            if not self.check(policy in gates, f"{model}/{dataset}: missing frozen {policy} policy", "calibration_only_gate_selection"):
                continue
            self.compare_fields(gates[policy], chosen, fields,
                                f"{model}/{dataset}/{policy}: frozen gate", "calibration_only_gate_selection")

    def finish(self):
        self.report.update({"checks": dict(self.checks), "errors": self.errors,
                            "warnings": self.warnings, "pending": self.pending,
                            "passed": not self.errors and not self.pending,
                            "scope": "Recorded-file consistency and declared sequence; not a universal safety or non-tampering guarantee."})
        return self.report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--model", action="append", help="Model directory to audit; repeat to audit several. Default: every protocol model.")
    parser.add_argument("--allow-incomplete", action="store_true", help="Return zero for pending runs if no failed check; status still says incomplete.")
    args = parser.parse_args()
    audit = Audit(args.root)
    try:
        protocol = audit.load_frozen_inputs()
        if protocol is not None:
            sys.path.insert(0, str(audit.root / "src"))
            spec = importlib.util.spec_from_file_location("frozen_experiment_for_audit", audit.root / "src/experiment.py")
            experiment = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(experiment)
            from evaluation import score_prediction
            for model in args.model or list(protocol["models"]):
                audit.audit_model(model, experiment, score_prediction)
    except Exception as exc:
        audit.errors.append(f"Audit could not complete: {type(exc).__name__}: {exc}")
    result = audit.finish()
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    if audit.errors:
        return 1
    return 0 if not audit.pending or args.allow_incomplete else 2


if __name__ == "__main__":
    raise SystemExit(main())
