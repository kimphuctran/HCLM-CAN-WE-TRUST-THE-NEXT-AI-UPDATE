# Human-Centered Learning Mechanics (HCLM)

[English](README.md) · **Français** · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**Contrôle de l’entropie observable sous contraintes de risque**

Kim Phuc Tran · ENSAIT – Université de Lille · GEMTEX

[Article](https://arxiv.org/abs/2605.22940v3) · [DOI](https://doi.org/10.48550/arXiv.2605.22940) · [Laboratoire interactif](https://kimphuctran.github.io/hclm/?lang=fr) · [Télécharger le fichier HTML autonome](https://raw.githubusercontent.com/kimphuctran/hclm/master/docs/HCLM_Lab.html)

[Explorer les figures](https://kimphuctran.github.io/hclm/figures/?lang=fr) · [Toutes les figures](https://kimphuctran.github.io/hclm/figures/all.html?lang=fr)

HCLM encadre l’adaptation d’un modèle. La personne responsable détermine les progrès à préserver, les directions observables, les limites de risque et les conditions d’autorisation de chaque mise à jour.

![Laboratoire HCLM](docs/lab-preview.png)

## Comment une mise à jour est-elle autorisée ?

![Boucle d’apprentissage](docs/hclm-flow.png)

Le gradient de la tâche définit la vitesse de référence. L’utilisateur précise la fraction de progrès à conserver, la baisse d’entropie souhaitée, l’espace et le budget d’intervention ainsi que les seuils de risque. Le contrôleur vérifie si ces exigences sont compatibles, puis teste le pas proposé à taille finie. Il conserve l’état approuvé si les contraintes sont incompatibles ou si l’autorisation est suspendue. Les seuils restent en vigueur. Un contrôle empirique ne garantit pas le risque dans la population.

## Exécution locale

Python 3.10 ou plus récent et un navigateur suffisent. La simulation utilise la bibliothèque standard. L’interface HTML, CSS et JavaScript fonctionne sans service externe.

```bash
git clone https://github.com/kimphuctran/hclm.git
cd hclm
python -m unittest discover -s tests -v
python run_experiment.py
python -m http.server 8000 --directory docs
```

Ouvrez http://localhost:8000, `docs/index.html` ou le fichier hors ligne `docs/HCLM_Lab.html`.

![Interventions admissibles à l’initialisation](docs/feasible-preview.png)

Modifiez les contraintes et l’autorisation, puis comparez 60 tentatives de mise à jour pour les trois méthodes. Inspectez les trajectoires, la géométrie locale et les décisions. Exportez les données en CSV pour vérifier les valeurs.

## Modèle analytique

Le modèle pédagogique utilise θ = (x,y), M = I et C = diag(x²,y²) avec ν = 0.4. Les fonctions décrivent la perte, l’entropie par coordonnée (équation 2) et le risque synthétique associé au résultat à protéger.

- L = ½[(x − 1.45)² + (y − 0.12)²]
- H = ¼[log(1 + x²/ν) + log(1 + y²/ν)]
- R = ½[(x − 0.3)² + (y − 0.7)²]

Avec les gradients respectifs g, h, k, la vitesse vaut w = −g + u. Dans le plan ou le sous-espace choisi, les équations (25)–(27) imposent les contraintes euclidiennes suivantes.

- gᵀu ≤ (1−κ)‖g‖²
- hᵀu ≤ gᵀh−r
- kᵀu ≤ γ(τ−R)+kᵀg
- ‖u‖ ≤ B

Le solveur bidimensionnel projette −βh sur l’intersection du disque et des demi-espaces. Sur un axe, il suffit d’un intervalle. Il énumère analytiquement les candidats de frontière à une tolérance numérique près. Une recherche par réduction du pas contrôle les baisses réelles de perte et d’entropie et le respect du plafond de risque. La convexité de R protège aussi le segment entre deux états acceptés. Par défaut, **l’état est conservé**, même si le plafond est déjà dépassé au départ. L’infaisabilité ne justifie à elle seule ni un changement de seuil ni un diagnostic de défaillance du modèle.

`scalar_interval` applique la proposition B.5 en distinguant le produit scalaire projeté lié à la tâche du produit tâche–information sans projection. Un test couvre l’exemple de l’annexe B.2.

Cette démonstration synthétique ne reproduit pas les 288 exécutions du réseau neuronal. Les audits du risque en population, les certificats d’erreur de gradient et les spécifications différées sont traités dans l’article.

## Résultats par défaut

![Trajectoires simulées](docs/trajectories.png)

`results/trajectory.csv` · 60 tentatives · même état initial · plafond de risque 0.24

| Méthode | Perte finale | Entropie finale | Risque maximal | États au-dessus du seuil |
|---|---:|---:|---:|---:|
| Tâche seule | 0.000000226 | 0.4672 | 0.8286 | 54 |
| Régularisation fixe, β = 1.2 | 0.0929 | 0.3235 | 0.4753 | 52 |
| HCLM | 0.3166 | 0.2499 | 0.1438 | 0 |

HCLM a accepté six mises à jour et conservé l’état pour 54 tentatives. La perte finale plus élevée mesure ici le coût des exigences fixées. D’autres réglages changent les trajectoires et la faisabilité. Ces chiffres ne démontrent aucune supériorité générale.

## Fichiers

- `hclm.py` — Modèle, contraintes, projection et vérification des mises à jour.
- `run_experiment.py`, `results/` — Expérience déterministe et résultats CSV/JSON.
- `tests/`, `docs/` — Tests de cohérence, simulateur et figures.

## Référence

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
