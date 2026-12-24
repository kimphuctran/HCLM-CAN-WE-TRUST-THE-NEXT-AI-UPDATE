# Financial QA correction admission study

**Correction admission in financial question answering: A systems evaluation of risk constraints and error trade-offs**

Author: Kim Phuc Tran.

This directory contains the real-data financial question-answering evaluation associated with the study above. The repository root contains a separate HCLM teaching laboratory. The complete computational record is restored under `financial_qa/experiment/` from the archive parts supplied here.

## Contents and archive storage

Selected source files, method notes, data-licence declarations and summary tables are directly readable under `experiment/`. They are an incomplete view of the record until restoration. The complete frozen record is stored in `frozen_record/record.zip.part*`: ordered binary parts of one compressed archive containing all 141 original experiment files, plus its file manifest.

`frozen_record/archive_manifest.json` records every part's size and SHA-256, the assembled archive checksum, and the original source-manifest checksum. No original experiment file was omitted or changed. The archive retains all public source releases, separated inputs and targets, development archive, selections, corrections, raw generations, frozen gates, scored results, analyses and model manifests. Model weights are not embedded.

`restore_record.py` uses only the Python standard library. It assembles the parts, verifies the archive and all 141 original file checksums, and restores missing files beneath `experiment/`. Existing readable files must already match the frozen bytes; differing files are never overwritten. The full record can also be restored to another directory with `--destination PATH`.

Historical filenames such as `iswa_analysis.py` remain unchanged so the recorded reproduction commands work. This directory contains no manuscript, cover letter, photograph or administrative submission files.

## What this study establishes

The completed pilot uses real FinQA and TAT-QA records and local Qwen2.5 0.5B and 1.5B inference. Each dataset contributes 64 development, 64 calibration and 128 held-out questions. The same 256 held-out questions are evaluated under both models, giving 512 model-question evaluations. Corrections derive from development errors, existing annotations and fixed researcher-written lessons. There are no managerial participants or observed human feedback.

The recorded branches are no-memory A, unrestricted retrieved-correction N and same-family retrieved-correction B. Gates G, R and C select between existing A and B outputs. R and C share the risk utility, candidate grid and tie-break; C adds empirical severe-error screens. Withholding a correction returns A and does not abstain.

The main finding is a limitation: C and R select the same policy in all four primary panels. This also holds across the 72 retained exploratory coefficient settings. The added screens therefore did not change the selected policy in these experiments. This is not a general equivalence or safety guarantee. Absolute performance is limited: C answers 5, 12, 15 and 35 of 128 questions correctly in the 0.5B FinQA, 0.5B TAT-QA, 1.5B FinQA and 1.5B TAT-QA panels, respectively. All four C versus B accuracy intervals include or touch zero.

Paired cluster intervals condition on the frozen correction banks, calibration choices and model outputs. FinQA clusters are companies; TAT-QA clusters are contexts because company grouping is unavailable. The analyses do not measure financial loss, deployed latency, human learning or policy-selection uncertainty. The fixed A/B correctness ceiling is a post hoc, label-based diagnostic upper bound for those two branches, not a deployable policy. The illustrative BlackRock case documents a benchmark-label ambiguity without changing the primary labels or estimating its prevalence. See the accompanying study for definitions and full results.

## Restore and verify before analysis

From the cloned repository root:

```bash
cd financial_qa
python restore_record.py
```

A successful run reports `verified_experiment_files: 141`. The part and archive checksums, ZIP integrity and every frozen file's size and SHA-256 are checked before missing files are installed. Run `python restore_record.py --verify-only` to check the archive and existing files without installing missing files. These checks establish file consistency, not independent validation of scientific claims.

The selected readable code and summary tables are the exact frozen versions; restoration supplies the remaining inputs, model-output traces and other files required by the analyses below. Restoring the record performs no language-model inference.

## Reproduce analyses from recorded outputs

Restore the archive first, then use a working copy so the delivered historical outputs remain intact. The original inference environment used Python 3.12.16 and `llama-cpp-python` 0.3.38. Python 3.12 is recommended for the pinned analysis dependencies. No model weights or new inference are required for these commands:

```bash
cd experiment
python -m pip install -r requirements-analysis.txt
python src/audit_run.py > results/run_audit_reproduced.json
python -m unittest discover -s src -p 'tests_*.py' -v
python src/analyse.py
python src/sensitivity.py
python iswa_analysis.py
```

The primary analysis replays saved policies and produces tables and cluster intervals. Sensitivity retains all declared settings and selects gates using calibration only. The additional diagnostic analysis describes transitions, feasibility shifts, calibration candidate activity and the fixed-branch ceiling; it makes no inference calls or new held-out policy choices. Re-execution may change timestamps, absolute paths and plotted-file bytes even when numerical results match. Keep the included `results/run_audit.json` intact for the diagnostic script. The notebook runs the primary analysis and historical audit; open it with `experiment/` as the working directory. It is an additional interface and was not separately executed end to end.

## Fresh inference is a separate replication

Use another copy of `experiment/`, preserve the supplied `prepared/` selections, and move its original `results/` elsewhere before creating an empty replacement `results/` directory. Do not mix new generations with the historical caches, and do not rerun preparation over the frozen protocol. Then run:

```bash
python -m pip install -r requirements-analysis.txt
python -m pip install --only-binary=:all: --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu llama-cpp-python==0.3.38
python src/acquire_models.py
python src/experiment.py run --model qwen05 --threads 3
python src/experiment.py run --model qwen15 --threads 5
python src/analyse.py
```

The model download requires approximately 1.61 GB. Availability of a compatible inference wheel and numerical reproducibility depend on the platform. Model URLs and hashes are pinned in the supplied manifest. `acquire_models.py` records new download metadata, so run it only in the replication copy.

`audit_run.py` checks the historical execution sequence and amendment, including exactly 138 and 113 retained pre-freeze, prompt-identical, memory-free development/calibration calls for the two models. A clean replication has no such retained calls and does not satisfy this historical audit by design. Do not describe the original audit as validation of a fresh run or overwrite the archived audit with a fresh-run result. The diagnostic script also expects the recorded audit and source provenance; the commands above do not promise a new historical-audit pass.

Recorded resource totals concern retained generation calls. They exclude three earlier exploratory training-only calls without retained generation records, and are not the complete cost of conducting the study.

## Data provenance and reuse

The source material and pinned release identifiers are retained in `experiment/data/provenance_manifest.json` and `experiment/data/raw/`. The official FinQA project page and current TAT-QA README declare CC BY 4.0 for their datasets. Repository software licence files are retained separately. The original TAT-QA paper used noncommercial wording; the package preserves the current source declaration and paper attribution. These declarations do not independently assign a licence to every underlying company filing. Source attribution appears in the accompanying manuscript, its appendices and the retained upstream source documents.

TAT-QA inputs and labels were paired from the same revised labelled release because its identifiers differ from the original unlabelled test release. The pre-test amendment corrected one demonstrable FinQA development-unit inconsistency while preserving sample IDs and all calibration/test targets. The original state and subsequent changes remain available for inspection.

The acquisition script is provided for provenance and independent reacquisition. Running it rewrites acquisition metadata, so use a separate working copy. No new licence is asserted here for third-party data or software.

## Citation

`CITATION.cff` records the study title, author and repository location. Please cite the accompanying study when using these materials. No publication identifier is asserted for an unpublished manuscript.
