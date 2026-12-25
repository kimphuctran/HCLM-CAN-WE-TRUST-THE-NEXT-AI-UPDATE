# HCLM — CAN WE TRUST THE NEXT AI UPDATE?

**English** · [Français](README.fr.md) · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**HUMAN-CENTERED LEARNING MECHANICS**  
[Kim Phuc Tran](https://orcid.org/0000-0002-6005-1497) · ENSAIT, Université de Lille · GEMTEX

[Try the lab](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/#lab) · [Read the preprint](https://arxiv.org/abs/2605.22940) · [Explore the figures](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/) · [Download the offline lab](https://raw.githubusercontent.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/master/docs/HCLM_Lab.html)

**I developed Human-Centered Learning Mechanics (HCLM) so domain experts can shape how AI learns.** Experts bring knowledge that training data can miss. They help decide what the model should improve, what it must preserve and when an update should wait.

Imagine a self-driving car approaching a blind junction. It edges forward, sees a cyclist and stops. The log says the car stopped in time. A driving instructor asks a question the log may have missed.

> **How far into the cyclist’s path did the car have to move before it could see the cyclist?**

## How expert knowledge changes the learning rule

1. **The instructor identifies a hidden cost.** Moving forward to gain visibility can itself create risk. A score based only on the final stop misses that exposure.
2. **The team turns that insight into a test.** In a driving simulator, engineers could measure how far the vehicle moves into the path of crossing traffic before it can see who is approaching. The safety team would choose which junctions to test and set an acceptable limit.
3. **The test guides the update.** With that measure built into the learning process, HCLM can look for an update that improves the task while respecting the limit. If no tested step qualifies, the model stays unchanged. The team can inspect the conflict, gather evidence or revisit the design. People retain authority to pause an update even when it passes.

This is an example of how to design a test. The [junction simulation](https://github.com/kimphuctran/autonomy-frontier-theorem) studies the cost of obtaining a view. The HCLM lab below uses a simpler mathematical model so you can inspect every step.

## Why the seventh update stops

[![At attempt seven, the fastest feasible entropy decrease falls below the requested rate.](docs/figures/feasibility.png)](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/#feasibility)

In this two-parameter simulation, the first six updates reduce task loss from **1.0375 to 0.3166**. At the seventh attempt, the protected risk is **0.1438**, comfortably below the **0.24** limit. Why stop?

The team also asked the model to reduce a measure of how widely its internal representations vary. Under the remaining constraints, the fastest attainable local decrease is now about **0.01275**. The request is **0.05**. HCLM can identify that conflict before changing the model.

**Try it in [the simulator](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/#lab)**

1. Select **Balanced** and click **Single step** seven times. The seventh attempt leaves the model unchanged.
2. Change only **Entropy decrease r** to **0.01**. The lab resets automatically. Repeat the seven steps. The first six states match, then the seventh update passes.
3. Clear **Authorized** and try another step. Even a feasible update now stays on hold.

The risk limit stays at **0.24** in both runs. What changed was the demand for compression. A domain expert can now ask whether that demand serves the task and what evidence would justify revising it.

## How HCLM makes an update reviewable

An update can reduce average error while losing a rare capability. It can also change the geometry of an internal representation while leaving the predictions unchanged. HCLM tracks **task performance, representation information and protected outcomes** separately.

In the lab, the negative task gradient points towards lower loss. The controller finds the smallest adjustment to the proposed entropy correction that satisfies the local constraints. It then tests the actual step. **A domain expert decides whether the risk measure captures what matters.** A model can pass every test and still miss a hazard the team never measured.

| Decision | What the controller checks |
|---|---|
| What counts as progress? | Preserve a specified fraction of the local improvement available from the task gradient. |
| What may change? | Adjust the learning direction only within the observable subspace and the intervention budget. |
| What must be protected? | Test the information request and the risk limit together. A large gain on the task cannot buy permission to cross a hard limit. |
| Does the actual step work? | Evaluate the candidate at a finite step size. Shorten the step if necessary and hold if no tested step passes. |
| Who has authority? | A person can suspend updates. The lab records the reason for a hold and exports the trajectory for inspection. |

[See the learning loop](docs/hclm-flow.png) · [Preview the lab](docs/lab-preview.png) · [Inspect the controller](hclm.py) · [Read the tests](tests/test_hclm.py)

## What would you protect in your field?

These related studies explore different parts of the decision. Each has its own model and assumptions. The two-dimensional HCLM lab illustrates the update rule.

### Industry, autonomous driving and AI control

- **Industrial quality.** Two diagnostic procedures each miss ten faulty pumps. If they miss different pumps, replacing one with the other can lose ten previously correct diagnoses. [MIPST-KNOW](https://kimphuctran.github.io/MIPST-KNOW/) asks which extra measurements would reduce that uncertainty within a testing budget.
- **Autonomous driving.** A vehicle at a blind junction may need to move forward to see cross traffic. The exposure incurred to obtain the view still counts even if the vehicle ultimately waits. The [simulated junction study](https://github.com/kimphuctran/autonomy-frontier-theorem) shows how a pooled estimate can hide the cost at a particular junction.
- **AI control.** A steering controller may have enough evidence to identify its first actuator command before it finishes optimising the whole trajectory. [Directional MPC](https://github.com/kimphuctran/directional-mpc) tests when the remaining uncertainty could still change that command. The offline test covers the first command only. The full trajectory needs a separate safety assessment.

### Economics, finance and education

- **Economics and investment.** A better demand forecast can bring forward an irreversible equipment purchase. In the [investment lab](https://kimphuctran.github.io/ai-investment-confidence/), vary the weight given to AI. Does the proposed investment date change because demand improved or because management became more confident in the forecast?
- **Finance.** A treasury team has eight additional checks for 48 payments. If several risk estimates share an error, a new ranking can drop a critical supplier from review. The [payment simulator](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/erp-review.html) compares review lists under uncertainty. Payment authority stays with the team.
- **Education.** An AI tutor can improve today’s answers while reducing independent practice. In a [learning simulation](https://kimphuctran.github.io/human-ai-co-adaptation/), direct advice led during training. A week later, unaided accuracy was **54.10%** with direct advice and **76.54%** with guided practice. These are simulated outcomes. Which measure should govern the next tutor update?

### Scientific discovery with AI

**Which observation would make us change our minds?** If two explanations fit the current data, a useful next experiment is one for which their predictions differ. A research team can record that disagreement, the cost of obtaining evidence and the finding that would make it revise its choice. [Explore an example of conflicting explanations](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/#chatbot).

Two proposed research applications illustrate how this principle could guide model evaluation.

| Field | What could go wrong? | Evidence to request before changing the model |
|---|---|---|
| Drug discovery | A ranking model improves on familiar compound families while becoming overconfident on unfamiliar ones. | Compare uncertainty calibration on held-out families. Flag candidates outside the evidence base for independent review. |
| Materials discovery | A model favours a stronger recycled composite, but the improvement appears only in one production batch. | Check strength and durability on independent batches. Keep the existing recommendation if the gain disappears or durability falls below the agreed limit. |

These examples concern the design of research evaluations. This repository reports no drug or materials discovery trials.

## What the evidence shows

The [preprint, version 4](https://arxiv.org/abs/2605.22940v4) describes a 288-run neural study and follow-up experiments. Some models lost predictive performance on held-out data when compression increased. In the Fashion-MNIST study, most of the gain under a change in the data came from balancing the protected objective. This is why the lab lets you inspect each quantity separately.

An empirical check only covers the outcomes and evidence supplied to it. Missing cases, uncertain measurements and changing conditions can all undermine a release decision. A hold preserves the previous parameters. If that model already exceeds the risk limit, the operator still needs a fallback.

### Reproduce the 60 attempts

![Task loss, representation entropy and protected risk over the three simulated trajectories](docs/trajectories.png)

All three policies start at the same point. The synthetic risk cap is **0.24**. [Inspect every step](results/trajectory.csv) · [View the summary](results/summary.json)

| Policy | Final loss | Final entropy | Maximum risk | States above the cap |
|---|---:|---:|---:|---:|
| Task gradient alone | 0.000000226 | 0.4672 | 0.8286 | 54 |
| Fixed entropy penalty, β = 1.2 | 0.0929 | 0.3235 | 0.4753 | 52 |
| HCLM | 0.3166 | 0.2499 | 0.1438 | 0 |

HCLM accepted **6 updates**. The other **54 attempts** repeated the same infeasible request from the same state. Respecting the specification cost some task performance. Different requirements can produce different trajectories.

## Run locally

The simulation uses Python 3.10+ and the standard library. The browser lab runs entirely on your device.

```bash
git clone https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE.git
cd HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE
python -m unittest discover -s tests -v
python run_experiment.py
python -m http.server 8000 --directory docs
```

Open [localhost:8000](http://localhost:8000). You can also open [docs/index.html](docs/index.html) from a local clone or use the [standalone HTML file](docs/HCLM_Lab.html) offline.

<details>
<summary><strong>Mathematics, implementation and limits of the lab</strong></summary>

The equation numbers below refer to [version 3 of the preprint](https://arxiv.org/pdf/2605.22940v3), the technical reference used to build this lab.

![Feasible intervention geometry at the initial state](docs/feasible-preview.png)

The entropy proxy measures covariance spread on a log scale. Its value alone tells us little about predictive accuracy. The teaching model uses two parameters θ = (x,y), M = I, and covariance C = diag(x²,y²) with ν = 0.4. Its objective functions are

- L = ½[(x − 1.45)² + (y − 0.12)²].
- H = ¼[log(1 + x²/ν) + log(1 + y²/ν)], normalized per coordinate as in Eq. (2).
- R = ½[(x − 0.3)² + (y − 0.7)²], a synthetic protected outcome.

For the respective gradients g, h and k, the velocity is w = −g + u. In the Euclidean setting, Eqs. (25)–(27) give the following constraints on the intervention.

- gᵀu ≤ (1−κ)‖g‖²
- hᵀu ≤ gᵀh−r
- kᵀu ≤ γ(τ−R)+kᵀg
- ‖u‖ ≤ B, u in the full plane or the selected coordinate subspace.

The active-set geometry solver projects the proposed information direction −βh onto the disk/halfspace intersection. For an axis, intersection reduces to an interval. Boundary candidates are enumerated analytically, subject to numerical tolerance. The solver is intentionally specialized to two dimensions. A backtracking step checks the actual analytic task and entropy decreases and risk cap. Convexity of the toy risk also protects the segment between accepted endpoints. The default priority rule is **hold**, including when the authorized initial risk threshold is already violated. An infeasible result does not imply fault in the model or an automatically justified threshold change.

`scalar_interval` implements the general-probe Euclidean scalar result (Proposition B.5), distinguishing the projected task cross-product from the unprojected task-information inner product. The example in Appendix B.2 is covered by a unit test.

This simulation covers the update mechanism. The preprint discusses separate requirements for population-risk audits, gradient-error certificates and delayed specifications.

### Repository map

- `hclm.py` — analytic model, local constraints, exact 2-D feasible projection, finite-update checks
- `run_experiment.py` — deterministic experiment and CSV/JSON generation
- `tests/` — mathematical consistency and update governance checks
- `docs/` — browser simulator, flow diagram, actual screenshots and plotted trajectories
- `results/` — default-run raw values and summary

</details>

## Citation

[HCLM preprint](https://arxiv.org/abs/2605.22940) · [DOI](https://doi.org/10.48550/arXiv.2605.22940) · [All research figures](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/all.html)

```bibtex
@misc{tran2026hclm,
  author = {Tran, Kim Phuc},
  title = {Human-Centered Learning Mechanics: Observable Entropy Control under Protected-Risk Constraints},
  year = {2026},
  eprint = {2605.22940},
  archivePrefix = {arXiv},
  primaryClass = {cs.LG},
  doi = {10.48550/arXiv.2605.22940},
  url = {https://arxiv.org/abs/2605.22940}
}
```
