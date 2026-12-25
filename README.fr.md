# HCLM — PEUT-ON FAIRE CONFIANCE À LA PROCHAINE MISE À JOUR DE L’IA ?

[English](README.md) · **Français** · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**HUMAN-CENTERED LEARNING MECHANICS**  
[Kim Phuc Tran](https://orcid.org/0000-0002-6005-1497) · ENSAIT, Université de Lille · GEMTEX

[Essayer le simulateur](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/?lang=fr#lab) · [Lire la prépublication](https://arxiv.org/abs/2605.22940) · [Explorer les figures](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/?lang=fr) · [Télécharger le simulateur hors ligne](https://raw.githubusercontent.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/master/docs/HCLM_Lab.html)

**J’ai développé Human-Centered Learning Mechanics (HCLM) pour que les spécialistes d’un domaine puissent guider l’apprentissage de l’IA.** Leur expertise aide à définir ce que le modèle doit améliorer, ce qu’il doit préserver et quand il faut suspendre une mise à jour.

Imaginez une voiture autonome qui arrive à un carrefour sans visibilité. Elle avance légèrement, aperçoit un cycliste et s’arrête. Le journal de bord indique qu’elle s’est arrêtée à temps. Une monitrice d’auto-école pose une question que le journal de bord laisse peut-être sans réponse.

> **Jusqu’où la voiture a-t-elle dû s’engager sur la trajectoire du cycliste avant de pouvoir le voir ?**

## Comment l’expertise métier modifie la règle d’apprentissage

1. **La monitrice repère un risque passé inaperçu.** Avancer pour mieux voir peut déjà créer un danger. Une évaluation qui porte uniquement sur l’arrêt final néglige cette exposition.
2. **L’équipe traduit cette observation en un test.** Dans un simulateur de conduite, les ingénieurs pourraient mesurer la distance parcourue sur la voie transversale avant que le véhicule puisse voir les usagers qui s’approchent. Les responsables de la sécurité choisiraient les carrefours à tester et fixeraient une limite acceptable.
3. **Le test guide la mise à jour.** Une fois cette mesure intégrée à l’apprentissage, HCLM peut chercher une mise à jour qui améliore les performances tout en respectant la limite. Si aucun des pas testés ne convient, le modèle reste inchangé. L’équipe peut examiner le conflit, recueillir de nouvelles données ou revoir la conception. Elle garde le pouvoir de suspendre une mise à jour même si celle-ci réussit les tests.

Cet exemple illustre la conception d’un test. La [simulation du carrefour](https://github.com/kimphuctran/autonomy-frontier-theorem) étudie le risque pris pour gagner en visibilité. Le simulateur HCLM ci-dessous utilise un modèle mathématique plus simple pour permettre d’examiner chaque étape.

## Pourquoi la septième mise à jour est-elle suspendue ?

[![À la septième tentative, la baisse d’entropie maximale réalisable devient inférieure à la baisse demandée.](docs/figures/feasibility.png)](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/?lang=fr#feasibility)

Dans cette simulation à deux paramètres, les six premières mises à jour font passer la perte associée à la tâche de **1,0375 à 0,3166**. À la septième tentative, le risque surveillé vaut **0,1438**, bien en deçà du plafond de **0,24**. Pourquoi s’arrêter ?

L’équipe a aussi demandé au modèle de réduire une mesure de la dispersion de ses représentations internes. Compte tenu des autres contraintes, la baisse locale maximale réalisable est désormais d’environ **0,01275**. L’équipe demande **0,05**. HCLM peut détecter cette incompatibilité avant de modifier le modèle.

**Faites l’essai dans [le simulateur](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/?lang=fr#lab)**

1. Sélectionnez **Équilibré** et cliquez sept fois sur **Un pas**. À la septième tentative, le modèle reste inchangé.
2. Modifiez uniquement **Baisse d’entropie r** en fixant sa valeur à **0.01**. Le simulateur se réinitialise automatiquement. Répétez les sept pas. Les six premiers états sont identiques à ceux du premier essai, puis la septième mise à jour est acceptée.
3. Décochez **Autorisé** et faites un pas de plus. Même une mise à jour réalisable reste alors en attente.

Le plafond de risque reste à **0,24** dans les deux essais. Seule l’exigence de compression a changé. Les spécialistes peuvent alors examiner son utilité pour la tâche et les éléments qui justifieraient de la revoir.

## Comment HCLM permet d’examiner une mise à jour

Une mise à jour peut réduire l’erreur moyenne tout en dégradant la capacité du modèle à traiter un cas rare. Elle peut aussi modifier la géométrie d’une représentation interne sans changer les prédictions. HCLM suit séparément **la performance sur la tâche, l’information portée par la représentation et les résultats à protéger**.

Dans le simulateur, la direction opposée au gradient de la tâche fait diminuer la perte localement. Le contrôleur ajuste le moins possible la correction d’entropie proposée pour satisfaire les contraintes locales. Il vérifie ensuite le pas effectivement proposé. **Il appartient aux spécialistes du domaine de juger si la mesure du risque reflète ce qui compte.** Un modèle peut réussir tous les tests et laisser passer un danger que l’équipe n’a jamais mesuré.

| Question | Vérification du contrôleur |
|---|---|
| Qu’entend-on par progrès ? | Préserver une fraction fixée à l’avance de l’amélioration locale que permet le gradient de la tâche. |
| Que peut-on modifier ? | Ajuster la direction d’apprentissage dans les limites du sous-espace observable et du budget d’intervention. |
| Que faut-il protéger ? | Vérifier ensemble la variation d’information demandée et le plafond de risque. Même un gain important sur la tâche ne permet pas de franchir une limite impérative. |
| Le pas proposé tient-il ses promesses ? | Évaluer effectivement le modèle obtenu après un pas de taille finie. Réduire le pas si nécessaire et conserver le modèle approuvé si aucun pas testé ne convient. |
| Qui décide ? | La personne responsable peut suspendre les mises à jour. Le simulateur consigne le motif de chaque suspension et permet d’exporter la trajectoire pour l’examiner. |

[Voir la boucle d’apprentissage](docs/hclm-flow.png) · [Aperçu du simulateur](docs/lab-preview.png) · [Examiner le contrôleur](hclm.py) · [Consulter les tests](tests/test_hclm.py)

## Dans votre domaine, que faudrait-il protéger ?

Les études présentées ici explorent différentes facettes de la décision. Chacune repose sur son propre modèle et ses propres hypothèses. Le simulateur HCLM à deux dimensions illustre la règle de mise à jour.

### Industrie, conduite autonome et commande par IA

- **Qualité industrielle.** Deux procédures de diagnostic laissent chacune passer dix pompes défectueuses. Si elles se trompent sur des pompes différentes, passer de l’une à l’autre peut faire perdre dix diagnostics auparavant corrects. [MIPST-KNOW](https://kimphuctran.github.io/MIPST-KNOW/?lang=fr) étudie les mesures supplémentaires qui permettraient de réduire cette incertitude dans les limites du budget d’essais.
- **Conduite autonome.** À une intersection sans visibilité, un véhicule peut devoir avancer pour observer la circulation transversale. Il faut comptabiliser le risque pris pour obtenir cette information, même si le véhicule décide finalement d’attendre. [L’étude sur des intersections simulées](https://github.com/kimphuctran/autonomy-frontier-theorem) montre comment une estimation globale peut masquer le coût propre à une intersection.
- **Commande par IA.** Un contrôleur de direction peut disposer de suffisamment d’informations pour déterminer le premier ordre à envoyer à l’actionneur avant d’avoir fini d’optimiser la trajectoire. [Directional MPC](https://github.com/kimphuctran/directional-mpc) examine si l’incertitude résiduelle peut encore modifier cet ordre. Le test hors ligne porte uniquement sur la première commande. La sécurité de la trajectoire complète requiert une évaluation distincte.

### Économie, finance et éducation

- **Économie et investissement.** Une meilleure prévision de la demande peut avancer la date d’un achat d’équipement irréversible. Dans le [simulateur d’investissement](https://kimphuctran.github.io/ai-investment-confidence/?lang=fr), faites varier le poids accordé à l’IA. Si la date proposée change, est-ce parce que les perspectives de demande s’améliorent ou parce que la direction accorde davantage de crédit à la prévision ?
- **Finance.** Une équipe de trésorerie peut effectuer huit contrôles supplémentaires sur 48 paiements. Si plusieurs estimations du risque partagent une même erreur, un nouveau classement peut écarter du contrôle un fournisseur essentiel. Le [simulateur de paiements](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/erp-review.html?lang=fr) compare les listes de paiements à vérifier en tenant compte de cette incertitude. L’équipe conserve le pouvoir d’autoriser les paiements.
- **Éducation.** Un tuteur d’IA peut améliorer les réponses du jour tout en laissant moins de place à la pratique autonome. Dans une [simulation d’apprentissage](https://kimphuctran.github.io/human-ai-co-adaptation/?lang=fr), les conseils directs donnaient les meilleurs résultats pendant l’entraînement. Une semaine plus tard, sans assistance, le taux de bonnes réponses atteignait **54,10 %** après des conseils directs et **76,54 %** après une pratique guidée. Ces résultats sont simulés. Quel indicateur devrait guider la prochaine mise à jour du tuteur ?

### Découverte scientifique avec l’IA

**Quelle observation nous ferait changer d’avis ?** Lorsque deux explications concordent avec les données disponibles, une expérience utile est celle pour laquelle elles conduisent à des prédictions différentes. L’équipe de recherche peut consigner ce désaccord, le coût de la collecte de nouvelles données et le résultat qui la conduirait à revoir son choix. [Explorer un exemple d’explications concurrentes](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/?lang=fr#chatbot).

Deux pistes de recherche illustrent comment ce principe pourrait guider l’évaluation des modèles.

| Domaine | Quel risque ? | Quelles données demander avant de modifier le modèle ? |
|---|---|---|
| Découverte de médicaments | Un modèle classe mieux les composés des familles connues, mais surestime la fiabilité de ses prédictions pour les familles nouvelles. | Comparer la calibration des estimations d’incertitude sur des familles exclues de l’entraînement. Soumettre à un examen indépendant les candidats qui sortent du domaine couvert par les données. |
| Découverte de matériaux | Un modèle privilégie un composite recyclé plus résistant, mais le gain n’apparaît que sur un seul lot de production. | Vérifier la résistance et la durabilité sur des lots indépendants. Conserver la recommandation en vigueur si le gain disparaît ou si la durabilité passe sous le seuil convenu. |

Ces exemples portent sur la conception des protocoles d’évaluation. Ce dépôt ne présente aucun essai de découverte de médicaments ou de matériaux.

## Ce que montrent les résultats

La [version 4 de la prépublication](https://arxiv.org/abs/2605.22940v4) décrit une étude comprenant 288 entraînements de réseaux de neurones et des expériences complémentaires. Chez certains modèles, une compression accrue a dégradé les performances prédictives sur des données réservées à l’évaluation. Dans l’étude sur Fashion-MNIST, l’essentiel du gain observé lors d’un changement de distribution provenait du rééquilibrage des objectifs en faveur du critère à protéger. C’est pourquoi le simulateur permet d’examiner chaque grandeur séparément.

Un contrôle empirique porte uniquement sur les résultats et les données dont il dispose. Des cas absents, des mesures incertaines ou des conditions changeantes peuvent fragiliser la décision d’autoriser une mise à jour. La suspension conserve les paramètres antérieurs. Si le modèle en place dépasse déjà le plafond de risque, l’opérateur a toujours besoin d’une solution de repli.

### Reproduire les 60 tentatives

![Perte liée à la tâche, entropie de la représentation et risque surveillé pour les trois trajectoires simulées](docs/trajectories.png)

Les trois stratégies partent du même état. Le plafond de risque de cette simulation est de **0,24**. [Examiner chaque pas](results/trajectory.csv) · [Voir la synthèse](results/summary.json)

| Stratégie | Perte finale | Entropie finale | Risque maximal | États au-dessus du plafond |
|---|---:|---:|---:|---:|
| Gradient de la tâche seul | 0,000000226 | 0,4672 | 0,8286 | 54 |
| Pénalité d’entropie fixe, β = 1,2 | 0,0929 | 0,3235 | 0,4753 | 52 |
| HCLM | 0,3166 | 0,2499 | 0,1438 | 0 |

HCLM a accepté **6 mises à jour**. Les **54 autres tentatives** ont répété la même demande irréalisable à partir du même état. Le respect des exigences a eu un coût en matière de performance sur la tâche. D’autres exigences peuvent produire d’autres trajectoires.

## Exécution locale

La simulation utilise Python 3.10 ou une version ultérieure et sa bibliothèque standard. Le simulateur s’exécute entièrement sur votre appareil, dans le navigateur.

```bash
git clone https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE.git
cd HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE
python -m unittest discover -s tests -v
python run_experiment.py
python -m http.server 8000 --directory docs
```

Ouvrez [localhost:8000](http://localhost:8000). Vous pouvez aussi ouvrir [docs/index.html](docs/index.html) depuis une copie locale du dépôt ou utiliser le [fichier HTML autonome](docs/HCLM_Lab.html) hors ligne.

<details>
<summary><strong>Fondements mathématiques, implémentation et limites du simulateur</strong></summary>

Les numéros d’équations ci-dessous renvoient à la [version 3 de la prépublication](https://arxiv.org/pdf/2605.22940v3), la référence technique utilisée pour construire le simulateur.

![Géométrie des interventions admissibles à l’état initial](docs/feasible-preview.png)

L’indicateur d’entropie mesure la dispersion des représentations à partir de leur matrice de covariance, sur une échelle logarithmique. Sa valeur seule renseigne peu sur la précision des prédictions. Le modèle pédagogique utilise deux paramètres θ = (x,y), M = I et la matrice de covariance C = diag(x²,y²) avec ν = 0,4. Les fonctions étudiées sont les suivantes.

- L = ½[(x − 1,45)² + (y − 0,12)²].
- H = ¼[log(1 + x²/ν) + log(1 + y²/ν)], normalisée par coordonnée comme dans l’équation (2).
- R = ½[(x − 0,3)² + (y − 0,7)²], un risque synthétique associé au résultat à protéger.

En notant g, h et k les gradients respectifs de ces fonctions, la vitesse s’écrit w = −g + u. Dans le cas euclidien, les équations (25) à (27) imposent les contraintes suivantes à l’intervention u.

- gᵀu ≤ (1−κ)‖g‖²
- hᵀu ≤ gᵀh−r
- kᵀu ≤ γ(τ−R)+kᵀg
- ‖u‖ ≤ B, avec u dans le plan entier ou dans le sous-espace de coordonnées choisi.

Le solveur géométrique à contraintes actives projette la direction proposée −βh sur l’intersection du disque et des demi-espaces. Sur un axe, cette intersection se réduit à un intervalle. Le solveur énumère analytiquement les candidats situés sur la frontière, à une tolérance numérique près. Il est conçu spécifiquement pour deux dimensions. Une recherche par réduction du pas vérifie les baisses effectives de la perte et de l’entropie ainsi que le respect du plafond de risque. Grâce à la convexité de R, ce plafond est également respecté sur le segment entre deux états acceptés. Par défaut, **le modèle reste inchangé**, même si le plafond est déjà dépassé à l’état initial. L’absence de solution admissible ne suffit à justifier ni un diagnostic de défaillance du modèle ni une modification du seuil.

`scalar_interval` met en œuvre le résultat scalaire euclidien de la proposition B.5 pour une application d’observation générale. Il distingue le terme croisé projeté lié à la tâche du produit scalaire non projeté entre les gradients de tâche et d’information. Un test unitaire couvre l’exemple de l’annexe B.2.

Cette démonstration synthétique illustre le mécanisme de mise à jour. L’article présente séparément les expériences sur les réseaux de neurones. Il traite également des audits du risque à l’échelle de la population, des certificats d’erreur sur les gradients et des spécifications appliquées avec retard, que le simulateur ne met pas en œuvre.

### Organisation du dépôt

- `hclm.py` — Modèle analytique, contraintes locales, projection exacte sur l’ensemble admissible en deux dimensions et vérification des pas finis.
- `run_experiment.py` — Expérience déterministe et génération des fichiers CSV et JSON.
- `tests/` — Tests de cohérence mathématique et vérification des règles d’autorisation des mises à jour.
- `docs/` — Simulateur dans le navigateur, schéma de la boucle, captures d’écran et graphiques des trajectoires.
- `results/` — Valeurs brutes et synthèse de l’expérience avec les réglages par défaut.

</details>

## Référence

[Prépublication HCLM](https://arxiv.org/abs/2605.22940) · [DOI](https://doi.org/10.48550/arXiv.2605.22940) · [Toutes les figures de recherche](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/all.html?lang=fr)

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
