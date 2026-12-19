const figures = [
  {
    "id": "hclm",
    "tag": "HCLM · Learning under constraints",
    "title": "When should a model accept an update?",
    "caption": "People set the goals and risk limits. The model stays put if any condition fails.",
    "alt": "An engineer sets the conditions. HCLM searches for an observable intervention and checks the actual step. If any requirement fails, the last approved model stays in place. The teaching simulation accepts six of sixty attempts.",
    "sourceName": "HCLM · 2-D teaching simulation · arXiv 2605.22940v3",
    "details": "The model starts with a task gradient. HCLM limits how it can be changed to control representation entropy. Here the engineer requires at least 35% of the baseline local task progress, an entropy decrease rate of 0.05, a budget of 0.90 and a risk cap of 0.24. Approval can be paused. These illustrative checks do not certify risk for a whole population.",
    "url": "https://arxiv.org/abs/2605.22940v3",
    "lab": "https://kimphuctran.github.io/hclm/"
  },
  {
    "id": "feasibility",
    "tag": "HCLM · Local feasibility",
    "title": "Why does the seventh update stop?",
    "caption": "Risk is below its cap. Even so, no allowed step can reduce entropy fast enough.",
    "alt": "At attempt six the correction lands on the boundary of the feasible set. At attempt seven the maximum attainable local rate of entropy decrease drops to 0.01275, below the required 0.05.",
    "sourceName": "HCLM · Default synthetic run · Local bounds from the 2-D model",
    "details": "At attempt 6 the nearest feasible intervention changes from the proposal (−0.474, −0.426) to (−0.582, −0.333). Risk rises from 0.1094 to 0.1438, still below 0.24. At each state, varying only the requested rate locates the largest feasible value. It falls from 0.25813 to 0.01275. The last accepted state remains in use.",
    "url": "https://github.com/kimphuctran/hclm/blob/master/hclm.py",
    "lab": "https://kimphuctran.github.io/hclm/"
  },
  {
    "id": "sovereignty",
    "tag": "AI sovereignty · Collective learning",
    "title": "Can a team act on what it learns?",
    "caption": "Sharing procedures helps, but a team still needs authority and a working alternative to switch.",
    "alt": "At month 18, higher retention and sharing raise reusable procedures from 13.6 to 34.4. Of 100 hypothetical incidents, 94.3 are detected and 27.9 reach a safe switch within 30 days.",
    "sourceName": "AI Sovereignty Lab · Simulated hospital networks · arXiv 2606.00729",
    "details": "Both networks start with four procedures, encounter four learning opportunities per month and lose 5% of their capability each month. The example changes only retention and sharing. Detection, challenge, authorisation and execution are successive conditions. Counts are model expectations, not hospital observations.",
    "url": "https://arxiv.org/abs/2606.00729",
    "lab": "https://kimphuctran.github.io/ai-sovereignty-lab/"
  },
  {
    "id": "co-adaptation",
    "tag": "Human–AI co-adaptation",
    "title": "What stays with the learner after AI leaves?",
    "caption": "Guided practice leads by 22.44 percentage points when trainees return without AI.",
    "alt": "After 24 simulated practice days, assisted accuracy is 86.43% with direct advice and 84.69% with guided practice. On the delayed unaided test, accuracy is 54.10% and 76.54%, respectively.",
    "sourceName": "Human–AI Co-Adaptation · Synthetic learning model · Springer companion",
    "details": "The four-way diagnosis model gives trainees a 20% chance of trying first under direct advice and 85% under guided practice. Daily decay is 2%. The simulated gap depends on these assumptions and is not an estimate from a classroom trial.",
    "url": "https://github.com/kimphuctran/human-ai-co-adaptation/blob/master/lab.py",
    "lab": "https://kimphuctran.github.io/human-ai-co-adaptation/"
  },
  {
    "id": "adaptive",
    "tag": "Adaptive intelligence · Self-modelling",
    "title": "When is the camera worth using?",
    "caption": "A camera self-check cuts expected cost from 25.00 to 17.82 points per parcel.",
    "alt": "With a clear self-check signal, scanning costs 12.62 points compared with 25 for the default. With a fog signal, scanning costs 42.57 points, so the sorter skips the scan.",
    "sourceName": "Adaptive Intelligence Lab · Simulated inspection policy",
    "details": "One parcel in four needs a second route. The sorter can pay to scan the label. Its self-check provides information about the camera, which changes the value of scanning. Weighting the cheaper action in each row by the probability of its signal gives the expected cost.",
    "url": "https://github.com/kimphuctran/adaptive-intelligence-lab",
    "lab": "https://kimphuctran.github.io/adaptive-intelligence-lab/"
  },
  {
    "id": "task-relative",
    "tag": "Task-relative intelligence",
    "title": "What do separate accuracy scores miss?",
    "caption": "Paired data bring the upper cost bound below the cost of manual review.",
    "alt": "Two inspectors each make errors on 18% of items. An illustrative paired audit has 300 disagreements per thousand. The upper cost bound falls from 55.90 to 45.93 points, crossing the manual review cost of 50.",
    "sourceName": "Task-Relative Intelligence Lab · Synthetic audit · KL budget 0.36 nats",
    "details": "A fair coin picks one inspector for each item. The left table illustrates the given rates. The right chart allows a distribution shift of 0.36 nats and uses a one-sided 95% bound on disagreement. It shows a bound on expected cost, not a measured improvement in accuracy.",
    "url": "https://github.com/kimphuctran/task-relative-intelligence/blob/master/model.js",
    "lab": "https://kimphuctran.github.io/task-relative-intelligence/"
  },
  {
    "id": "anomaly",
    "tag": "Explainable anomaly detection",
    "title": "Why does a motor at 57 °C need a review?",
    "caption": "At 40% load the motor should run cooler. Two deviations together trigger a review.",
    "alt": "A fixed reference gives 2.44 points. Relative to the expected temperature and vibration at this load, the motor scores 6.25 plus 4.00 points, beyond the threshold of 9.",
    "sourceName": "Explainable Anomaly Detection · Simulated sensor readings",
    "details": "The model divides each residual by a scale of 2 °C or 0.25 mm/s and squares it. At 40% load the expected readings are 52 °C and 1.40 mm/s. The two contributions explain the alarm score. An engineer still has to diagnose its cause.",
    "url": "https://github.com/kimphuctran/explainable-anomaly-detection/blob/master/lab.py",
    "lab": "https://kimphuctran.github.io/explainable-anomaly-detection/"
  },
  {
    "id": "federated",
    "tag": "Federated learning · Heat transfer",
    "title": "Will the forecast work at a warmer factory?",
    "caption": "Both models use federated learning. Adding heat transfer lowers error in both tests.",
    "alt": "Factories A, B and C fit two models using only local summaries. At a fourth, warmer site, forecast errors are 1.328 and 0.182 °C. With cooling halved they rise to 2.709 and 1.530 °C.",
    "sourceName": "Reliable AI Systems · Federated thermal prediction · Synthetic data",
    "details": "Sites A, B and C use 36, 48 and 60 training observations. They share cross-products for regression. Both models use the same federation. One models heat transfer using the difference between ambient and machine temperature. Site D has 80 test observations. Sharing summaries alone offers no formal privacy guarantee.",
    "url": "https://github.com/kimphuctran/reliable-ai-systems/blob/master/lab.py",
    "lab": "https://kimphuctran.github.io/reliable-ai-systems/"
  },
  {
    "id": "supplier",
    "tag": "Economic agency · AI supplier choice",
    "title": "What if all six labs keep their AI supplier?",
    "caption": "The €42,000 discount costs the state more when it holds shares in the supplier.",
    "alt": "Six labs all stay with the incumbent. They pay €42,000 less. Public cost including lost receipts is €128,400 at zero equity or €153,600 at 75% equity, against a €145,000 budget.",
    "sourceName": "AI Supplier Choice Lab · Hypothetical renewal contracts",
    "details": "Preparing to switch costs €30,000 per lab. Six preparation grants at 60% plus €12,000 to keep a rival available cost €120,000. Lower incumbent earnings cut public receipts by €8,400 or €33,600. These figures track a public budget, not the net benefit to society.",
    "url": "https://github.com/kimphuctran/ai-supplier-choice/blob/master/model.js",
    "lab": "https://kimphuctran.github.io/ai-supplier-choice/"
  },
  {
    "id": "digital-control",
    "tag": "Exact digital actuation budgets",
    "title": "Can a larger budget fix a missing command?",
    "caption": "A larger range of integer commands still misses [0.2, 0.6]. A finer grid puts a command inside it.",
    "alt": "Each interval gives all commands satisfying the constraint at one state. Integer commands work at states −5 and −1 but fail at −2. A half-unit command works at −2.",
    "sourceName": "Exact Digital Actuation Budgets · Mathematical example",
    "details": "The constraint is |x/5 + u| ≤ 0.2. Rectangles show allowed commands and circles show nearby actuator settings. The original controller can choose any integer between −2 and 2. Increasing the range cannot fill the gap at x = −2. The half-step grid is an illustrative change in resolution.",
    "url": "https://github.com/kimphuctran/exact-digital-actuation-budgets/blob/master/examples/residue_counterexample.json",
    "lab": null
  }
];
