# Human-Centered Learning Mechanics (HCLM)

**English** · [Français](README.fr.md) · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**Observable entropy control under protected-risk constraints**

Kim Phuc Tran · ENSAIT – Université de Lille · GEMTEX

[Read the paper](https://arxiv.org/abs/2605.22940v3) · [DOI](https://doi.org/10.48550/arXiv.2605.22940) · [Interactive laboratory (GitHub Pages)](https://kimphuctran.github.io/hclm/) · [Standalone HTML download](https://raw.githubusercontent.com/kimphuctran/hclm/master/docs/HCLM_Lab.html)

[Explore the figures](https://kimphuctran.github.io/hclm/figures/) · [All figures](https://kimphuctran.github.io/hclm/figures/all.html)

HCLM is a framework for governed model adaptation: information control is constrained by task progress, observable directions, protected outcomes, and human release authority.

![Interactive HCLM laboratory](docs/lab-preview.png)

## Mechanism

![HCLM learning loop](docs/hclm-flow.png)

The task gradient supplies a baseline velocity; a human specifies task-progress fraction, representation-information request, intervention space and budget, and risk thresholds. Then the controller computes whether the specification is jointly attainable. A candidate is tested at finite step size before release. Incompatible requests or paused authorization retain the approved state.

The controller does not silently remove risk constraints. Empirical risk checks are not a population-risk guarantee.

## Run locally

Requires Python 3.10+ and a web browser. The core simulation uses only the Python standard library. The interactive lab is pure HTML/CSS/JavaScript with no external services or dependencies.

```bash
git clone https://github.com/kimphuctran/hclm.git
cd hclm
python -m unittest discover -s tests -v
python run_experiment.py
python -m http.server 8000 --directory docs
```

Open http://localhost:8000. Alternatively, download and open `docs/HCLM_Lab.html` (single offline HTML file), or open `docs/index.html` from the cloned repository.

![Feasible intervention geometry at initialization](docs/feasible-preview.png)

**Interactive controls:** task preservation, entropy-decrease rate, protected-risk cap, intervention budget, observable subspace, and release authorization. Run the same 60 update attempts for task-only gradient descent, fixed entropy regularization, and HCLM. The dashboard displays actual trajectory values, local feasibility geometry, update status, and exports CSV data.

## Analytic model and relation to the paper

The teaching model uses two parameters θ = (x,y), M = I, and covariance C = diag(x²,y²) with ν = 0.4. Its objective functions are

- L = ½[(x − 1.45)² + (y − 0.12)²].
- H = ¼[log(1 + x²/ν) + log(1 + y²/ν)], normalized per coordinate as in Eq. (2).
- R = ½[(x − 0.3)² + (y − 0.7)²], a synthetic protected outcome.

For gradients g, h, k, the velocity is w = −g + u. The admissible intervention satisfies the Euclidean specialization of Eqs. (25)–(27):

- gᵀu ≤ (1−κ)‖g‖²
- hᵀu ≤ gᵀh−r
- kᵀu ≤ γ(τ−R)+kᵀg
- ‖u‖ ≤ B, u in the full plane or the selected coordinate subspace.

The active-set geometry solver projects the proposed information direction −βh onto the disk/halfspace intersection. For an axis, intersection reduces to an interval. Boundary candidates are enumerated analytically, subject to numerical tolerance. The solver is intentionally specialized to two dimensions, not a general conic optimizer. A backtracking step checks the actual analytic task and entropy decreases and risk cap. Convexity of the toy risk also protects the segment between accepted endpoints. The default priority rule is **hold**, including when the authorized initial risk threshold is already violated. An infeasible result does not imply fault in the model or an automatically justified threshold change.

`scalar_interval` implements the general-probe Euclidean scalar result (Proposition B.5), distinguishing the projected task cross-product from the unprojected task-information inner product. The example in Appendix B.2 is covered by a unit test.

This is a reproducible **synthetic mechanism demonstrator**, not the original 288-run neural experiment or full replication package. It does not implement population-risk audits, gradient-error certificates or delayed specifications. For these, see the paper.

## Default run

![Default synthetic trajectories](docs/trajectories.png)

From the committed `results/trajectory.csv` (60 attempted updates, starting from the same model; risk cap 0.24):

| Policy | Final loss | Final entropy | Max risk | Cap violations (states) |
|---|---:|---:|---:|---:|
| Task-only | 0.000000226 | 0.4672 | 0.8286 | 54 |
| Fixed entropy, β = 1.2 | 0.0929 | 0.3235 | 0.4753 | 52 |
| HCLM | 0.3166 | 0.2499 | 0.1438 | 0 |

HCLM released six steps and held 54 attempts. The loss trade-off is an explicit cost of the specification; the outcome is not evidence that HCLM always dominates other learning algorithms. Changing specifications can produce different feasibility and trajectories.

## Repository

- `hclm.py`: analytic model, local constraints, exact 2-D feasible projection, finite-update checks
- `run_experiment.py`: deterministic experiment and CSV/JSON generation
- `tests/`: mathematical consistency and update governance checks
- `docs/`: browser simulator, flow diagram, actual screenshots and plotted trajectories
- `results/`: default-run raw values and summary

## Citation

```bibtex
@misc{tran2026hclm,
  author = {Tran, Kim Phuc},
  title = {Human-Centered Learning Mechanics: Observable Entropy Control under Protected-Risk Constraints},
  year = {2026},
  eprint = {2605.22940},
  archivePrefix = {arXiv},
  primaryClass = {cs.LG},
  doi = {10.48550/arXiv.2605.22940},
  url = {https://arxiv.org/abs/2605.22940v3}
}
```
