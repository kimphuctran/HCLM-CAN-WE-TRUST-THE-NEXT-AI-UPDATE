# Exploratory coefficient sensitivity

This supplement follows `../exploratory_sensitivity_plan.json`, recorded at **2026-12-09 14:20:23 UTC**, after calibration diagnostics indicated identical C/R thresholds in three panels inspected so far. It is **exploratory, not preregistered or confirmatory**. The implementing analyst recorded the plan before inspecting held-out outcomes; that statement does not assert that every investigator was blind to all ongoing results.

Run only after both model runs and calibration phases have completion markers:

```bash
/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 empirical/src/sensitivity.py
```

The script refuses incomplete runs before writing analysis outputs. It makes no inference calls and writes only to `empirical/results/exploratory_sensitivity/`. The primary coefficients, gates, results, figures, and analysis remain unchanged.

## Selection and evaluation

For every panel, the script selects R and C for all 18 combinations of severe-error penalty `lambda = [0, .1, .25, .5, 1, 2]` and reuse cost `[0, .01, .05]`. These are dimensionless utility weights, not monetary values. The 64 threshold pairs, minimum support rule, baseline A, severe-error screening conditions, and deterministic tie-break are unchanged. Only calibration scores select a gate. The original `lambda=.5, memory_cost=.01` choice must exactly reproduce the frozen R/C thresholds and utilities.

All 72 selected pairs are saved to `calibration_selections.json` before any held-out scored or gold file opens. The raw generation cache is hashed/scanned earlier to validate calibration predictions; it contains raw outputs but no gold labels, and only calibration prompt hashes are retained for selection. The evaluation phase then replays fixed A/B choices on held-out records, using the existing evaluation API to validate scores.

## Output schema

- `calibration_selections.json`: all 72 calibration-only R/C selections, thresholds, counts, utilities, activation flags, plan hash, and selection timestamp. It is a selection checkpoint, not proof of preregistration.
- `sensitivity.csv`: exactly 72 data rows, one per `(model, dataset, lambda, memory_cost)`.
- `sensitivity.json`: `analysis` metadata and completion status; `settings` with the same 72 flat rows as the CSV; `panel_summary` with four descriptive summaries.

Each setting contains R/C thresholds; calibration counts and utilities; held-out accuracy, severe and protected severe counts/rates; memory reuses/coverage; threshold and route disagreement flags/counts; and corrected/introduced errors for C versus R. Difference fields are `delta_accuracy_pp`, `delta_severe_rate_pp`, `delta_protected_severe_rate_pp`, plus count differences. All differences are **C minus R**. Positive accuracy and negative severe-error differences favour C. Protected rates use the number of protected questions as the denominator; they are null if that number is zero.

Each panel summary includes `n_settings`, `n_thresholds_differ`, `n_calibration_routes_differ`, `n_test_routes_differ`, an `original_primary_setting`, and min/max/positive/zero/negative counts for each difference metric. These are counts of correlated coefficient settings, not independent experimental replications.

Every adverse, equal, and favourable result is retained. The supplement computes no confidence intervals or hypothesis tests and selects/recommends no coefficient pair using held-out performance. It does not account for calibration selection uncertainty, establish deployment safety, or certify population risk. Read the primary result first; this supplement only describes sensitivity to the declared weights.

## Verification

Static review independently checked calibration/test separation, complete-grid retention, deterministic support/admission/tie-break consistency, and isolated output paths. Synthetic checks verified a case in which constraints reduce both accuracy and severe errors, equal gates at a larger penalty, rejection of seven-reuse candidates under the eight-reuse support rule, identical gates when R is admissible, unchanged selections after changing only test outcomes, all 72 settings, and refusal of incomplete runs before writes. No real held-out results were inspected for these checks.
