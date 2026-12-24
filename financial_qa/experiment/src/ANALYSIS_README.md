# Frozen experiment analysis

Run only after both model jobs have finished:

```bash
/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 empirical/src/analyse.py
```

The script requires `run_complete.json` and `calibration_complete.json` for each requested model and every expected result, memory and gate file. It fails clearly if incomplete. It verifies frozen protocol and prepared-file hashes, exact sampled ID sets, generation prompt hashes, stored scores against `evaluation.score_prediction`, development-only correction provenance, calibration summaries, and that all gates were frozen before the first held-out generation. It does not choose thresholds or call any language model.

## Replay and comparisons

Policy C is labelled **HCLM-inspired constrained gate** to reflect this implementation's limited scope. Figure panels use the display names Qwen2.5-0.5B, Qwen2.5-1.5B, FinQA and TAT-QA.

Generated predictions are A (no memory), N (naive top-1 correction retrieval), and B (top-1 same-family correction retrieval). B is a simple family-scoped comparator, not an implementation of PAHF or another state-of-the-art memory system.

G, R and C use the thresholds saved in `{dataset}_frozen_gates.json`. A gate selects B precisely when a scoped memory is available and `scoped_similarity >= protected_threshold` for a protected question, or `>= other_threshold` otherwise. It selects A otherwise. It does not abstain. G optimises calibration accuracy minus reuse cost. R uses the same risk utility as C but omits C's severe-error admission constraints. C versus R is the principal contrast for the additional constraints. The other requested contrasts are C−B, C−G, G−B and C−A. All differences are candidate minus comparator.

The analysis uses `evaluation.paired_cluster_bootstrap` with 4,000 replicates, seed 20261209 and 95% percentile intervals. FinQA clusters are companies; TAT-QA clusters are contexts. Whole paired clusters are resampled and rates remain question-weighted. Panels are separate by dataset and model. Exact accuracy, scale error and sign error use the same API with the three indicator columns remapped, preserving identical random draws and scoring definitions. No pooled interval or multiplicity-adjusted inference is produced.

## Output schema

- `results/summary.csv`: one held-out row per model/dataset/policy, with sample and cluster counts, accuracy, execution exactness, severe/invalid/scale/sign error rates and cluster intervals, protected-question severe rate, memory coverage, correction count, thresholds, changed errors relative to A, and selected-output trace cost summaries.
- `results/summary.json`: the same summaries plus calibration, pairwise estimates, source hashes and interpretation limits.
- `results/paired_comparisons.csv` and `.json`: paired differences and intervals for the requested comparisons; corrected and introduced errors use the primary tolerance-based correctness definition, with exact-correctness counts also reported.
- `results/per_question_policy.csv`: a long table of every held-out question under all six policies. Includes policy choice, reused source, threshold/similarity, raw and parsed output, target, every score flag, and generation trace reference.
- `results/calibration_summary.csv`: deterministic replay of A/N/B/G/R/C on calibration only, including the saved gates, support and observed severe-error screens. These are selection-set summaries, not held-out estimates.
- `results/generation_events.csv`: actual logged generation events, without counting prompt-identical cached policy slots as new generation calls.
- `results/generation_summary.csv`: actual observed event durations and token summaries by model/dataset/phase and first cache-miss caller. `logged_condition=ALL` rows are totals; do not sum them again with condition-specific rows.
- `results/model_run_summary.csv`: logged run elapsed times and all actual generation events. A resumed run may contain cached events older than its last start marker.
- Three PNG/PDF figure pairs: policy accuracy and severe error with cluster intervals; paired introduced versus corrected error counts.

## Metric and resource interpretation

Primary numerical correctness uses absolute error at most `max(1e-4, 0.01 * abs(target))`. Execution exactness means equality after rounding prediction and target to five decimals. It is not the official full-dataset leaderboard metric. Severe errors include invalid outputs and relative absolute error above 0.5 using `max(abs(target), 0.01)` as denominator. Scale errors are approximately 100× or 0.01× target magnitude; sign errors use opposite nonzero signs. Invalid outputs have their own flag and also count as severe, so error categories can overlap and should not be added.

G/R/C are policy replays with no additional measured LLM calls. Their selected-output times and token counts identify the actual traces they selected; their sums are not independently observed deployed policy latency. The actual generation-event tables describe the performed workload, including caching and scheduling conditions. The risk utility uses the protocol's research penalties; it is not measured money or business value.

Intervals condition on frozen correction banks, calibration choices and model outputs; they do not capture training or policy-selection uncertainty. Zero-width intervals from identical predictions or constant sampled outcomes are descriptive of this sample, not guarantees. Results concern constructed correction reuse over real financial QA records, not an experiment on managerial learning, strategic portfolios or realised financial outcomes.
