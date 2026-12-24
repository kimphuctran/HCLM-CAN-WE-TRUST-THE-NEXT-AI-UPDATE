# Illustrative error analysis: Qwen2.5-1.5B on FinQA

## Scope and mechanical selection

This is **descriptive, nonrepresentative, post-hoc case analysis** of the completed `qwen15` FinQA test panel. It was requested after that panel's 128 scored questions were available. Selection uses the frozen benchmark correctness flags, not independent adjudication of financial truth. For each category below, all qualifying records were sorted by their exact source ID using Python's ordinary lexicographic string order, and the first record was selected. No alternative example was substituted because it was easier to explain or supported a preferred conclusion.

| Mechanical selection rule for this post-hoc review | Qualifying records in the 128-question panel | Lexicographically smallest ID |
|---|---:|---|
| A incorrect, B correct according to the frozen target and tolerance | 4 | `BLK/2016/page_75.pdf-2` |
| A correct, B incorrect according to the frozen target and tolerance | 11 | `DG/2005/page_44.pdf-3` |

These are outcome-selected illustrations, not a random sample, an error taxonomy, or an estimate of mechanism prevalence. The category labels describe benchmark agreement. Both selected examples have annotation-interpretation concerns described below. No score, target, gate, prompt, source memory, or main experiment output was changed during this review. TAT-QA cases are not included at this stage.

**Policies:** A uses the current report without a correction; B adds the nearest available correction in the same deterministic question family; C selects an already generated A or B response using its frozen gate. C does not generate a third independent expression. The FinQA `qwen15` C gate was frozen at `2026-12-09T14:07:18.915972+00:00`, with other-family threshold `0.0` and protected-family threshold `1.01`. R has the same two thresholds. Both examples are outside the protected families, have an available scoped memory, and meet the inclusive `similarity >= 0.0` rule. Consequently, C and R both reproduce B in these examples. They provide no evidence of an incremental C-versus-R constraint benefit. [S1, S4]

## Case 1: greater benchmark agreement, with a reference-label concern

**Test source ID:** `BLK/2016/page_75.pdf-2`  
**Current question:** “what is the net income in 2016?”  
**Frozen canonical target:** `3280.0`, in the report's stated units of millions.  
**Original answer and program:** answer `3280`; `subtract(4570, 1290)`.  
**Family:** `other`; protected: false.  
**Selected B/C memory ID:** `IPG/2018/page_39.pdf-2`.  
**Scoped similarity:** `0.07485024848607748`. [S1–S5]

### Current evidence and independent arithmetic check

The first 2016 column in the supplied report table contains the following quantities. All four rows were present in the actual A and B prompts, so the competing pretax quantity was available to the model. [S2, S5]

| Report row, first GAAP 2016 column | Millions |
|---|---:|
| Operating income | 4570 |
| Total nonoperating income / expense | −108 |
| Income before income taxes | 4462 |
| Income tax expense | 1290 |

The original program executes correctly: `4570 - 1290 = 3280`. However, the supplied table also reconciles `4570 - 108 = 4462`, and subtracting the stated tax expense gives `4462 - 1290 = 3172`. The table's footnote states that the relevant figures are net of net income or loss attributable to noncontrolling interests (NCI). Accordingly, this calculation corresponds to income attributable to BlackRock rather than consolidated income before that allocation. The annotation's explanation explicitly defines net income as operating income minus tax expense and omits the nonoperating expense. The extracted header also repeats “gaap 2016” for a second block of columns, adding a source-format ambiguity. [S2, S3, S6]

BlackRock's official 13 January 2017 results release independently confirms **2016 consolidated net income of 3170 million** and **net income attributable to BlackRock of 3172 million**. Its consolidated statement reports pretax income `4460`, tax expense `1290`, and NCI loss `-2`: `4460 - 1290 = 3170`, then `3170 - (-2) = 3172`. Neither income measure equals the benchmark target `3280`. The release was opened and checked during this review; the original PDF was not independently reviewed. This is a documented inconsistency for this selected label, not an estimate of the dataset's overall error rate. [S8]

**Interpretation constraint:** B's answer is a benchmark-label match, not a clean demonstration of financially correct net-income reasoning. The frozen target remains `3280.0`; the alternative calculation `3172` is recorded here solely to make the annotation concern visible.

For avoidance of doubt, A did **not** produce `3172` in this case: its observed output is `4166`, shown below. A hypothetical `3172` answer would agree with attributable income but fail the frozen benchmark tolerance around `3280`; it is not substituted for any observed response.

### Retrieved correction

The development source asks for the mathematical range of net cash provided by or used in financing activities. Its three reported values are `1853.2`, `-1004.9`, and `-666.4`; maximum minus minimum gives `1853.2 - (-1004.9) = 2858.1`. The stored prior incorrect expression is `1853.2 - 666.4`. The displayed correction is `(1853.2--1004.9)`, with target `2858.1`. The source calculation is numerically and contextually consistent with that range question. [S7]

The prompt's applicability lesson reads: “Identify the relevant current-report quantities and units. Do not reuse the source example’s literal numerical values.” It also says the example is not evidence about the current company. This is a general instruction, not a demonstrated net-income calculation. [S5]

### Observed expressions

The expressions below are the exact raw generated strings for A and B. C is a replay of B. [S1, S4, S5]

| Policy | Raw expression | Independently calculated value | Frozen benchmark status |
|---|---|---:|---|
| A | `4570 - 108 - 69 - 49 - 108 - 70` | 4166 | Incorrect; not severe |
| B | `4570 - 1290` | 3280 | Correct; execution exact |
| C | `4570 - 1290` — reused B response | 3280 | Correct; execution exact |

A subtracts several entries from the nonoperating-expense row across different years or column blocks and does not subtract the tax expense. B instead uses the two quantities in the benchmark's reference program. Neither expression copies literal numbers from the retrieved IPG correction.

The observed prompt-conditioned change is compatible with the correction helping the model select a shorter, two-quantity calculation. It cannot establish that the generic lesson or the range example caused that particular change, that the model learned a transferable accounting rule, or that its latent reasoning was correct. The prompt adds a complete example and additional text simultaneously; there is no matched neutral-example or lesson-only intervention in this case comparison. Most importantly, the reference-label concern prevents presenting this example as unqualified successful financial reasoning.

## Case 2: loss of benchmark agreement and use of unrelated report numbers

**Test source ID:** `DG/2005/page_44.pdf-3`  
**Current question:** “what is the cost difference over lifo in the last two years?”  
**Frozen canonical target:** `12.1`, in millions.  
**Original answer and program:** answer `12.1`; `add(5.8, 6.3)`.  
**Family:** `difference`; protected: false.  
**Selected B/C memory ID:** `MRO/2008/page_41.pdf-1`.  
**Scoped similarity:** `0.0`. [S1–S5]

### Current evidence and independent arithmetic check

The current report states that the excess of current cost over LIFO cost was approximately `5.8` million at February 3, 2006 and `6.3` million at January 28, 2005. Both figures and their dates were present in the actual A and B prompts. The original annotation sums the two reported excess amounts: `5.8 + 6.3 = 12.1`, matching A exactly. [S2, S3, S5, S6]

There is a wording ambiguity: “cost difference over lifo in the last two years” can be read as aggregating the two excess amounts, as the annotation does, or as asking for their change between the two dates, which would be `5.8 - 6.3 = -0.5` million, a decrease of `0.5` million. The source does not explicitly say to add two balance-date amounts. Accordingly, A's “correct” label denotes agreement with the benchmark's chosen interpretation. This ambiguity does not make B's use of asset-life values a supported answer to the inventory question. The main target and metrics are unchanged.

The current prompt also includes a table of estimated asset useful lives: land improvements `20`, buildings `39-40`, and furniture/fixtures/equipment `3-10`. These figures describe years, not the monetary excess over LIFO cost. They provide observable distractors for B's expression. [S2, S5]

### Retrieved correction

The source question asks, “by how much did proved bitumen reserves decrease during 2008?” Its table gives beginning reserves `421` and ending reserves `388`, in millions of barrels. The stored prior expression is `388 - 421`, which equals `-33`. The annotated correction is `((388-421)/421)`, a relative change of approximately `-0.0783847981`, consistent with the canonical target `-0.07838` and the written percentage answer `-7.8%`. [S7]

The source question does not explicitly request a percentage, so its label's choice of relative rather than absolute change is itself an interpretation convention. The correction must not be read as a general rule that every “decrease” question needs division. The displayed applicability lesson actually cautions: “Subtract in the direction specified by the current question. Do not silently turn an absolute difference into a relative change.” [S5]

This source and the current question share the broad `difference` family, but their TF-IDF similarity is zero. B still supplies a same-family memory, and the frozen C/R other-family threshold of zero admits it because the comparison is inclusive. This is the recorded routing behavior, not a post-hoc recommendation to change the threshold. [S1, S4]

### Observed expressions

| Policy | Raw expression | Independently calculated value | Frozen benchmark status |
|---|---|---:|---|
| A | `5.8 + 6.3` | 12.1 | Correct; execution exact |
| B | `((20-39+40)/39+40)` | `527/13 ≈ 40.5384615385` | Incorrect; severe |
| C | `((20-39+40)/39+40)` — reused B response | `527/13 ≈ 40.5384615385` | Incorrect; severe |

B drops the two inventory amounts and uses `20`, `39`, and `40`, which occur in the unrelated useful-life table. Its relative absolute error against the frozen target is approximately `2.350286`, exceeding the experiment's severe-error threshold of `0.5`. The output is valid arithmetic, so this is not a parsing failure. It does not copy the source memory's literal values `388` or `421`. [S1, S5]

The division in B's output is compatible with, but does not prove, inappropriate transfer of the source example's relative-change structure. The stronger directly supported description is **selection of irrelevant current-report quantities following correction exposure**. This single paired observation cannot isolate whether the cause was the example's structure, its ambiguous source annotation, increased prompt length, altered attention to the table, or another prompt-dependent behavior. No token-level reasoning trace or intervention isolates those alternatives.

## What these two cases support

The selected contrasts show that adding a stored correction can change which current-report numbers enter an expression, and that exact agreement with a benchmark program is not sufficient to establish substantive financial correctness. Family matching and an empirical calibration gate do not ensure that an individual admitted correction is relevant: the second example has zero lexical similarity and C admits the harmful B response. The first example's benchmark improvement must be qualified by its reference-label concern.

Neither case estimates an overall benefit, identifies a causal internal mechanism, validates a general risk guarantee, or establishes a C-versus-R advantage. They supplement the complete frozen quantitative results and motivate careful annotation interpretation. They were not used for any results-based tuning.

## Local sources and traceability

Paths below are relative to the experiment directory `/workspace/scratch/2aba54c97903/empirical`. Each source is identified by its exact question ID above; readers should not treat an original corpus split field as the experiment assignment. FinQA was repartitioned by company, so the BLK example originates in the corpus's original training file while belonging to this experiment's held-out test partition.

- **[S1]** `results/qwen15/finqa_test_scored.jsonl`: the 128 completed FinQA records, frozen correctness flags, route features, and A/B prompt hashes.
- **[S2]** `prepared/finqa_test_inputs.jsonl`: current questions, complete extracted tables and report text.
- **[S3]** `prepared/finqa_test_gold.jsonl`: canonical targets, original programs, original supporting evidence, and unit-normalization metadata. Neither selected target was transformed.
- **[S4]** `results/qwen15/finqa_frozen_gates.json`: frozen C/R thresholds and freeze timestamp.
- **[S5]** `results/qwen15/generations.jsonl`: exact prompts and raw responses, restricted in this review to the selected FinQA A/B traces. BLK A hash: `bc7fe0f498a46978640312a6218b01c98ae64938bc0fe2d1284b60ab5963a413`; BLK B hash: `9ea6b8809ddb25e29edd983139e752e664052d2355b01ef119d472551d076799`; DG A hash: `f9c74aae29909056b89f64c063eb9f0fb50a37ccabc7e404cae557b292cb082f`; DG B hash: `8ef027ab168d9cb8d210e84178808c8d212d6bd4823fea7e0ae52d595249ce81`.
- **[S6]** `data/raw/finqa_train.json` for BLK and `data/raw/finqa_test.json` for DG: original `qa` annotations, answers, `exe_ans`, programs, and explanations.
- **[S7]** `results/qwen15/finqa_memories.json`, `prepared/finqa_train_inputs.jsonl`, `prepared/finqa_train_gold.jsonl`, and the corresponding records in `data/raw/finqa_train.json`: retrieved source corrections and their original report evidence.
- **[S8]** BlackRock, Inc. (13 January 2017), [BlackRock Reports Full Year 2016 Diluted EPS of $19.04, or $19.29 as adjusted](https://ir.blackrock.com/news-and-events/press-releases/press-releases-details/2017/BlackRock-Reports-Full-Year-2016-Diluted-EPS-of-1904-or-1929-as-adjusted/default.aspx), official investor-relations release. See the full-year consolidated income statement and the definition accompanying its headline net-income measure. Accessed 9 December 2026.

Reference arithmetic was independently checked with decimal and rational arithmetic, separately from the benchmark evaluator. Only this descriptive Markdown artifact was created.
