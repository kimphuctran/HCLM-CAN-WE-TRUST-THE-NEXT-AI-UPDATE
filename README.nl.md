# Human-Centered Learning Mechanics (HCLM)

[English](README.md) · [Français](README.fr.md) · **Nederlands** · [Tiếng Việt](README.vi.md)

**Sturing van waarneembare entropie onder risicobeperkingen**

Kim Phuc Tran · ENSAIT – Université de Lille · GEMTEX

[Artikel](https://arxiv.org/abs/2605.22940v3) · [DOI](https://doi.org/10.48550/arXiv.2605.22940) · [Interactief lab](https://kimphuctran.github.io/hclm/?lang=nl) · [Zelfstandig HTML-bestand downloaden](https://raw.githubusercontent.com/kimphuctran/hclm/master/docs/HCLM_Lab.html)

[Figuren verkennen](https://kimphuctran.github.io/hclm/figures/?lang=nl) · [Alle figuren](https://kimphuctran.github.io/hclm/figures/all.html?lang=nl)

HCLM regelt hoe een model zich mag aanpassen. De verantwoordelijke bepaalt welke taakvoortgang behouden moet blijven, welke richtingen waarneembaar zijn, welke risicogrenzen gelden en wanneer een update mag worden vrijgegeven.

![HCLM-lab](docs/lab-preview.png)

## Wanneer wordt een update vrijgegeven?

![Leerproces](docs/hclm-flow.png)

De taakgradiënt bepaalt de uitgangssnelheid. De gebruiker kiest hoeveel voortgang behouden moet blijven, de gewenste entropiedaling, de interventieruimte, het budget en de risicogrenzen. De regelaar controleert of alle voorwaarden tegelijk haalbaar zijn en toetst daarna de werkelijke stap. Bij strijdige eisen of opgeschorte toestemming blijft de goedgekeurde toestand behouden. De risicogrenzen blijven gelden. Empirische controles geven geen garantie voor de populatie.

## Lokaal uitvoeren

Python 3.10 of hoger en een browser volstaan. De simulatie gebruikt de standaardbibliotheek. De interface werkt met HTML, CSS en JavaScript zonder externe diensten.

```bash
git clone https://github.com/kimphuctran/hclm.git
cd hclm
python -m unittest discover -s tests -v
python run_experiment.py
python -m http.server 8000 --directory docs
```

Open http://localhost:8000, `docs/index.html` of het offlinebestand `docs/HCLM_Lab.html`.

![Toegelaten interventies bij aanvang](docs/feasible-preview.png)

Wijzig de voorwaarden en toestemming. Vergelijk voor de drie methoden 60 pogingen tot bijwerken. Bekijk trajecten, lokale geometrie en besluiten. Exporteer de gegevens als CSV om de waarden te controleren.

## Analytisch model

Het lesmodel gebruikt θ = (x,y), M = I en C = diag(x²,y²) met ν = 0.4. De functies beschrijven het verlies, de entropie per coördinaat (vergelijking 2) en het gesimuleerde risico voor de te beschermen uitkomst.

- L = ½[(x − 1.45)² + (y − 0.12)²]
- H = ¼[log(1 + x²/ν) + log(1 + y²/ν)]
- R = ½[(x − 0.3)² + (y − 0.7)²]

Met de respectieve gradiënten g, h, k is de snelheid w = −g + u. In het vlak of de gekozen deelruimte geven vergelijkingen (25)–(27) de volgende euclidische beperkingen.

- gᵀu ≤ (1−κ)‖g‖²
- hᵀu ≤ gᵀh−r
- kᵀu ≤ γ(τ−R)+kᵀg
- ‖u‖ ≤ B

De tweedimensionale oplosser projecteert −βh op de doorsnede van de schijf en de halfruimten. Op één as volstaat een interval. De randkandidaten worden analytisch bepaald met een numerieke tolerantie. Door de stap te verkleinen controleert de methode de werkelijke afname van verlies en entropie en de risicogrens. De convexiteit van R beschermt ook het lijnstuk tussen aanvaarde toestanden. Standaard **blijft de toestand behouden**, zelfs als het risico bij aanvang te hoog is. Onhaalbaarheid is op zichzelf geen modelgebrek of rechtvaardiging om de grens aan te passen.

`scalar_interval` past propositie B.5 toe en onderscheidt het geprojecteerde inproduct voor de taak van het ongeprojecteerde inproduct van taak en informatie. Een test behandelt het voorbeeld uit bijlage B.2.

Deze simulatie reproduceert de 288 proeven met het neurale netwerk niet. Zie het artikel voor populatierisico, certificaten voor gradiëntfouten en vertraagde specificaties.

## Standaardresultaten

![Gesimuleerde trajecten](docs/trajectories.png)

`results/trajectory.csv` · 60 pogingen · dezelfde begintoestand · risicogrens 0.24

| Methode | Eindverlies | Eindentropie | Hoogste risico | Toestanden boven de grens |
|---|---:|---:|---:|---:|
| Alleen taak | 0.000000226 | 0.4672 | 0.8286 | 54 |
| Vaste regularisatie, β = 1.2 | 0.0929 | 0.3235 | 0.4753 | 52 |
| HCLM | 0.3166 | 0.2499 | 0.1438 | 0 |

HCLM gaf zes updates vrij en behield bij 54 pogingen de bestaande toestand. Het hogere eindverlies laat zien wat deze eisen kosten. Andere instellingen veranderen de haalbaarheid en de trajecten. Dit voorbeeld bewijst geen algemene superioriteit.

## Bestanden

- `hclm.py` — Model, beperkingen, projectie en toetsing van updates.
- `run_experiment.py`, `results/` — Deterministisch experiment en CSV/JSON-uitvoer.
- `tests/`, `docs/` — Consistentietests, simulator en figuren.

## Bronvermelding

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
