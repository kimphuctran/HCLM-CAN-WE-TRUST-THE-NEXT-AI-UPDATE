# Financial QA data audit

No model outputs or outcome-based sample selection were used.

## Release counts

| Dataset | Split | Questions | Contexts/pages | Company-year reports | Companies |
|---|---|---:|---:|---:|---:|
| finqa | train | 6251 | 2110 | 741 | 135 |
| finqa | dev | 883 | 299 | 224 | 97 |
| finqa | test | 1147 | 380 | 278 | 100 |
| tatqa | train | 13215 | 2201 | not provided | not provided |
| tatqa | dev | 1668 | 278 | not provided | not provided |
| tatqa | test | 1663 | 277 | not provided | not provided |

## Within-dataset partition overlap

Counts below are distinct shared keys, not affected question counts.

| Dataset | Pair | Context/page IDs | Company-year reports | Companies | Normalised tables | Normalised full contexts |
|---|---|---:|---:|---:|---:|---:|
| finqa | train__dev | 0 | 197 | 96 | 4 | 0 |
| finqa | train__test | 0 | 243 | 99 | 4 | 0 |
| finqa | dev__test | 0 | 93 | 78 | 1 | 0 |
| tatqa | train__dev | 0 | not provided | not provided | 0 | 0 |
| tatqa | train__test | 0 | not provided | not provided | 1 | 0 |
| tatqa | dev__test | 0 | not provided | not provided | 0 | 0 |

## TAT-QA test-label discrepancy

The official input-only test file has 278 contexts and 1669 questions. The later test-gold file has 277 contexts and 1663 questions. It is a revised release: the two files share 0 question UIDs and 1628 normalised table-plus-question keys. There are 41 old-only and 35 gold-only content keys. The audit JSON records these unmatched keys. This is not simply six missing labels. Both content-only test inputs and evaluation labels are derived from the same self-contained revised gold release, with answer fields removed from the inference copy.

## Files and inference boundary

Use `content_only/*.jsonl` for inference. Each record contains the original report text/table and question with identifying metadata. `gold/*.jsonl` contains evaluation answers/programs and must remain outside inference. FinQA raw `qa` fields contain annotated retrieval results and model inputs; passing entire raw records can leak labels.

TAT-QA question order is annotation order, not a naturally observed conversation. Use the revised gold release's IDs consistently; do not join its IDs against the earlier input-only test release. If corrections are built from source-question gold, declare that feedback is an oracle-annotated experimental intervention and keep target-question gold unavailable to the policy.

## Interpretation limits

- Real financial report extracts and human-authored QA labels; these files contain no observed manager correction logs, experimental manager outcomes, or portfolio returns.
- Any correction injection or staged reuse sequence built from these records is researcher-constructed and must be described as such.
- Official splits predate contemporary LLMs, so model pretraining contamination cannot be excluded from a local split audit.
- FinQA original report pages, company-year reports and companies are distinct grouping levels; inspect all three.
- TAT-QA split allocation was by hybrid context, not necessarily by entire report/company; the release lacks reliable report/company IDs for a complete report-level overlap audit.
- Repeated table/question text can occur naturally; overlaps are reported descriptively and no records are removed or chosen based on outcomes.
- Gold labels are not infallible. Use the original evaluator plus a documented discrepancy audit; never access gold target labels in a purported deployed gate.
- Official evaluators are retained as source, not executed or modified by this acquisition script.

## Provenance and licences

FinQA source commit: `0f16e2867befa6840783e58be38c9efb9229d742`. TAT-QA source commit: `870accc41953dcde885aabeb963d94aabdc0fbc3`. Every acquisition URL, file byte size and SHA256 is retained in `provenance_manifest.json`.

Both repository software licences are retained. The official FinQA project page declares CC BY 4.0 for data. The current TAT-QA README declares CC BY 4.0 for data; its original paper used noncommercial wording. Preserve the current source declaration and paper attribution rather than substituting a third-party dataset-card licence.
