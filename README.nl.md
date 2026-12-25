# HCLM — KUNNEN WE DE VOLGENDE AI-UPDATE VERTROUWEN?

[English](README.md) · [Français](README.fr.md) · **Nederlands** · [Tiếng Việt](README.vi.md)

**HUMAN-CENTERED LEARNING MECHANICS**  
[Kim Phuc Tran](https://orcid.org/0000-0002-6005-1497) · ENSAIT, Université de Lille · GEMTEX

[Probeer het lab](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/?lang=nl#lab) · [Lees de preprint](https://arxiv.org/abs/2605.22940) · [Verken de figuren](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/?lang=nl) · [Download het offline lab](https://raw.githubusercontent.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/master/docs/HCLM_Lab.html)

**Ik heb Human-Centered Learning Mechanics (HCLM) ontwikkeld om vakexperts invloed te geven op de manier waarop AI leert.** Met hun vakkennis helpen ze bepalen wat het model moet verbeteren, wat het moet behouden en wanneer een update moet wachten.

Stel je een zelfrijdende auto voor die een onoverzichtelijk kruispunt nadert. De auto rijdt een stukje vooruit, ziet een fietser en stopt. Volgens het logboek is de auto op tijd gestopt. Een rijinstructeur stelt een vraag die het logboek misschien onbeantwoord laat.

> **Hoe ver stond de auto al op het fietspad toen de fietser in beeld kwam?**

## Hoe vakkennis de leerregel verandert

1. **De rijinstructeur wijst op een verborgen risico.** Vooruitrijden om beter te kunnen zien kan al gevaar opleveren. Wie alleen beoordeelt of de auto op tijd stopt, mist dat risico.
2. **Het team maakt die ervaring toetsbaar.** In een rijsimulator zouden ingenieurs kunnen meten hoe ver de auto het fietspad oprijdt voordat naderend verkeer zichtbaar wordt. De veiligheidsexperts zouden bepalen welke kruispunten ze testen en welke grens aanvaardbaar is.
3. **De toets stuurt de update.** Zodra die maat deel uitmaakt van het leerproces, kan HCLM een update zoeken die de taakprestaties verbetert en tegelijk de grens respecteert. Als geen enkele geteste stap voldoet, blijft het model ongewijzigd. Het team kan de tegenstrijdige eisen onderzoeken, extra gegevens verzamelen of het ontwerp herzien. Mensen kunnen een update ook na een geslaagde toets tegenhouden.

Dit voorbeeld laat zien hoe je een toets ontwerpt. De [kruispuntsimulatie](https://github.com/kimphuctran/autonomy-frontier-theorem) onderzoekt het risico dat ontstaat wanneer de auto beter zicht probeert te krijgen. Het HCLM-lab hieronder gebruikt een eenvoudiger wiskundig model zodat je elke stap kunt volgen.

## Waarom de zevende update uitblijft

[![Bij de zevende poging kan de entropie niet meer zo snel afnemen als het team vraagt.](docs/figures/feasibility.png)](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/?lang=nl#feasibility)

In deze simulatie met twee parameters verlagen de eerste zes updates het taakverlies van **1,0375 naar 0,3166**. Bij de zevende poging bedraagt het risico voor de te beschermen uitkomst **0,1438**, ruim onder de grens van **0,24**. Waarom dan stoppen?

Het team wil ook dat de spreiding van de interne representaties van het model afneemt. De entropie dient daarvoor als maat. Onder de overige voorwaarden kan de entropie op dit punt hooguit met een snelheid van **0,01275** dalen. Het team vraagt **0,05**. HCLM kan dit conflict vaststellen voordat het model verandert.

**Probeer het zelf in [de simulator](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/?lang=nl#lab)**

1. Kies **Evenwichtig** en klik zeven keer op **Eén stap**. Bij de zevende poging blijft het model ongewijzigd.
2. Verander alleen **Entropiedaling r** in **0.01**. Het lab keert automatisch terug naar de begintoestand. Herhaal de zeven stappen. De eerste zes toestanden zijn identiek aan die in de eerste simulatie. Nu wordt ook de zevende update goedgekeurd.
3. Schakel **Toegestaan** uit en probeer nog een stap. Zelfs een haalbare update blijft nu in de wacht staan.

In beide simulaties blijft de risicogrens **0,24**. Alleen de vereiste compressiesnelheid is veranderd. De vakexpert kan nu nagaan of die eis de taak ten goede komt en welke gegevens een aanpassing zouden rechtvaardigen.

## Hoe HCLM een update toetsbaar maakt

Een update kan de gemiddelde fout verkleinen en tegelijk een vaardigheid aantasten die het model zelden nodig heeft. Ook de geometrie van een interne representatie kan veranderen terwijl de voorspellingen gelijk blijven. HCLM volgt daarom afzonderlijk **de taakprestaties, de informatie in de representaties en de uitkomsten die bescherming vereisen**.

In het lab wijst de negatieve taakgradiënt in de richting waarin het verlies lokaal afneemt. De regelaar past de voorgestelde entropiecorrectie zo weinig mogelijk aan om aan de lokale voorwaarden te voldoen. Daarna toetst hij de concrete stap. **Vakexperts beoordelen of de risicomaat weergeeft wat er echt toe doet.** Een model kan voor elke toets slagen en toch een gevaar missen dat het team nooit heeft gemeten.

| Beslissing | Wat de regelaar toetst |
|---|---|
| Wat geldt als vooruitgang? | De update moet een vooraf bepaald deel behouden van de lokale verbetering die de taakgradiënt mogelijk maakt. |
| Wat mag veranderen? | De regelaar mag de leerrichting alleen aanpassen binnen de waarneembare deelruimte en het beschikbare interventiebudget. |
| Wat moet beschermd blijven? | De gewenste informatieverandering en de risicogrens moeten samen haalbaar zijn. Hoe groot de prestatiewinst ook is, de harde grens blijft gelden. |
| Werkt de concrete stap? | De regelaar toetst de kandidaat bij een eindige stapgrootte en verkleint de stap zo nodig. Als geen van de geteste stappen voldoet, blijft de update uit. |
| Wie beslist? | Een mens kan de vrijgave opschorten. Het lab legt vast waarom een update uitblijft en kan het hele traject voor inspectie exporteren. |

[Bekijk de leercyclus](docs/hclm-flow.png) · [Voorbeeld van het lab](docs/lab-preview.png) · [Bestudeer de regelaar](hclm.py) · [Lees de tests](tests/test_hclm.py)

## Wat zou jij in je vakgebied beschermen?

De volgende verwante studies belichten elk een ander aspect van die beslissing. Elke studie heeft haar eigen model en aannames. Het tweedimensionale HCLM-lab laat zien hoe de regelaar over een modelupdate beslist.

### Industriële kwaliteit, autonoom rijden en AI-regeling

- **Industriële kwaliteit.** Twee diagnoseprocedures missen elk tien defecte pompen. Als ze verschillende pompen missen, kunnen bij de overstap tien eerder correcte diagnoses verloren gaan. In [MIPST-KNOW](https://kimphuctran.github.io/MIPST-KNOW/?lang=nl) onderzoeken we welke extra metingen die onzekerheid binnen het beschikbare testbudget kunnen verkleinen.
- **Autonoom rijden.** Op een onoverzichtelijk kruispunt moet een voertuig soms een stukje vooruitrijden om het dwarsverkeer te zien. Ook als het daarna wacht, heeft het zich al aan risico blootgesteld. De [simulatie van kruispunten](https://github.com/kimphuctran/autonomy-frontier-theorem) laat zien hoe een gezamenlijke schatting voor meerdere kruispunten de kosten op één specifiek kruispunt kan verhullen.
- **AI-regeling.** Een stuurregelaar heeft soms al voldoende informatie om het eerste stuursignaal te bepalen voordat de optimalisatie van het volledige traject is afgerond. [Directional MPC](https://github.com/kimphuctran/directional-mpc) toetst wanneer de resterende onzekerheid dat signaal nog kan veranderen. De offlinetoets betreft alleen het eerste signaal. De veiligheid van het hele traject vergt een afzonderlijke beoordeling.

### Economie, financiën en onderwijs

- **Economie en investeringen.** Een betere vraagprognose kan een bedrijf ertoe brengen eerder een machine te kopen, ook als die beslissing onomkeerbaar is. Verander in het [investeringslab](https://kimphuctran.github.io/ai-investment-confidence/?lang=nl) het gewicht van de AI-prognose. Verschuift het voorgestelde investeringsmoment doordat de vraag aantrekt of doordat de bedrijfsleiding meer vertrouwen krijgt in de prognose?
- **Financiën.** Een treasuryteam kan bij 48 betalingen acht extra controles uitvoeren. Als meerdere risicoschattingen dezelfde fout bevatten, kan een cruciale leverancier bij een nieuwe rangschikking van de controlelijst verdwijnen. De [betalingssimulator](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/erp-review.html?lang=nl) vergelijkt controlelijsten onder onzekerheid. Het team blijft bevoegd om betalingen goed te keuren.
- **Onderwijs.** Met een AI-tutor kunnen leerlingen vandaag meer vragen goed beantwoorden, terwijl ze minder zelfstandig oefenen. In een [leersimulatie](https://kimphuctran.github.io/human-ai-co-adaptation/?lang=nl) leverde direct advies tijdens de training de beste resultaten op. Een week later, zonder hulp, was **54,10%** van de antwoorden juist na direct advies en **76,54%** na begeleid oefenen. Dit zijn simulatieresultaten. Welke maatstaf moet de doorslag geven bij de volgende update van de tutor?

### Wetenschappelijke ontdekkingen met AI

**Welke waarneming zou ons van mening doen veranderen?** Als twee verklaringen bij de beschikbare gegevens passen, is het zinvol een experiment te kiezen waarvoor ze verschillende voorspellingen opleveren. Het onderzoeksteam kan dat verschil vastleggen, bepalen wat het kost om de nodige gegevens te verzamelen en vooraf aangeven bij welke bevinding het zijn keuze zou herzien. [Bekijk een voorbeeld van strijdige verklaringen](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/?lang=nl#chatbot).

Twee mogelijke onderzoekstoepassingen illustreren hoe dit principe de evaluatie van een model kan sturen.

| Vakgebied | Wat kan er misgaan? | Welk bewijs is nodig voordat het model verandert? |
|---|---|---|
| Ontdekking van geneesmiddelen | Een model rangschikt stoffen uit bekende families steeds beter, maar wordt te stellig over stoffen uit onbekende families. | Vergelijk de kalibratie van onzekerheid voor stofgroepen die buiten de training zijn gehouden. Vraag om een onafhankelijke beoordeling als de beschikbare gegevens voor een kandidaat onvoldoende houvast bieden. |
| Ontdekking van materialen | Een model geeft de voorkeur aan een sterker gerecycled composiet, maar het voordeel treedt slechts in één productiepartij op. | Toets de sterkte en duurzaamheid in onafhankelijke partijen. Handhaaf de bestaande aanbeveling als de winst verdwijnt of de duurzaamheid onder de afgesproken grens zakt. |

Deze voorbeelden gaan over de opzet van onderzoek. Deze repository bevat geen resultaten van proeven met nieuwe geneesmiddelen of materialen.

## Wat de resultaten laten zien

[Versie 4 van de preprint](https://arxiv.org/abs/2605.22940v4) beschrijft een onderzoek met 288 trainingsruns van neurale netwerken en een reeks vervolgexperimenten. Bij sterkere compressie voorspelden sommige modellen minder goed op apart gehouden testgegevens. In het onderzoek met Fashion-MNIST kwam bij een verandering van de gegevensverdeling het grootste deel van de winst voort uit een evenwichtiger weging van de beschermde doelstelling. Daarom kun je in het lab elke grootheid afzonderlijk inspecteren.

Een empirische toets bestrijkt alleen de uitkomsten en gegevens die erin zijn opgenomen. Ontbrekende gevallen, onzekere metingen en veranderende omstandigheden kunnen een besluit tot vrijgave ondermijnen. Bij uitstel blijven de vorige modelparameters behouden. Als dat model de risicogrens al overschrijdt, heeft de verantwoordelijke nog steeds een terugvaloptie nodig.

### Reproduceer de 60 pogingen

![Taakverlies, entropie van de representaties en risico voor de beschermde uitkomst in de drie gesimuleerde trajecten](docs/trajectories.png)

Alle drie de methoden starten vanuit dezelfde toestand. De risicogrens in deze simulatie is **0,24**. [Bekijk elke stap](results/trajectory.csv) · [Bekijk de samenvatting](results/summary.json)

| Methode | Eindverlies | Eindentropie | Hoogste risico | Toestanden boven de grens |
|---|---:|---:|---:|---:|
| Alleen de taakgradiënt | 0,000000226 | 0,4672 | 0,8286 | 54 |
| Vaste strafterm voor entropie, β = 1,2 | 0,0929 | 0,3235 | 0,4753 | 52 |
| HCLM | 0,3166 | 0,2499 | 0,1438 | 0 |

HCLM keurde **6 updates** goed. Bij de overige **54 pogingen** kreeg de regelaar vanuit dezelfde toestand telkens hetzelfde onhaalbare verzoek. De keerzijde van het naleven van de eisen was een hoger taakverlies. Andere eisen kunnen tot andere trajecten leiden.

## Lokaal uitvoeren

De simulatie gebruikt Python 3.10 of hoger en de standaardbibliotheek. Het browserlab draait volledig op je eigen apparaat.

```bash
git clone https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE.git
cd HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE
python -m unittest discover -s tests -v
python run_experiment.py
python -m http.server 8000 --directory docs
```

Open [localhost:8000](http://localhost:8000). Je kunt ook [docs/index.html](docs/index.html) openen vanuit een lokale kopie van de repository of het [zelfstandige HTML-bestand](docs/HCLM_Lab.html) offline gebruiken.

<details>
<summary><strong>Wiskunde, implementatie en beperkingen van het lab</strong></summary>

De nummers van de vergelijkingen verwijzen naar [versie 3 van de preprint](https://arxiv.org/pdf/2605.22940v3), de technische basis van dit lab.

![Meetkundige weergave van de toegelaten interventies in de begintoestand](docs/feasible-preview.png)

De entropiemaat beschrijft de spreiding van de representaties aan de hand van de covariantiematrix op een logaritmische schaal. De waarde alleen zegt weinig over de nauwkeurigheid van voorspellingen. Het lesmodel gebruikt twee parameters θ = (x,y), M = I en covariantiematrix C = diag(x²,y²) met ν = 0,4. De drie doelfuncties zijn

- L = ½[(x − 1,45)² + (y − 0,12)²].
- H = ¼[log(1 + x²/ν) + log(1 + y²/ν)], genormaliseerd per coördinaat zoals in vergelijking (2).
- R = ½[(x − 0,3)² + (y − 0,7)²], een gesimuleerde maat voor de te beschermen uitkomst.

Met de respectieve gradiënten g, h en k is de snelheid w = −g + u. In de euclidische ruimte geven vergelijkingen (25)–(27) de volgende voorwaarden voor een toegelaten interventie.

- gᵀu ≤ (1−κ)‖g‖²
- hᵀu ≤ gᵀh−r
- kᵀu ≤ γ(τ−R)+kᵀg
- ‖u‖ ≤ B, met u in het volledige vlak of in de gekozen coördinaatdeelruimte.

De oplosser gebruikt de meetkunde van de actieve beperkingen om de voorgestelde informatierichting −βh te projecteren op de doorsnede van de schijf en de halfruimten. Op één as is die doorsnede een interval. De methode bepaalt de kandidaatpunten op de rand analytisch, met een numerieke tolerantie. De oplosser is speciaal ontwikkeld voor twee dimensies. De regelaar controleert bij elke geteste stap hoe sterk het taakverlies en de entropie werkelijk dalen en of de risicogrens gerespecteerd blijft. Zo nodig verkleint hij de stap. Omdat het risico in dit model convex is, geldt de risicogrens ook op het lijnstuk tussen twee goedgekeurde eindpunten. Standaard **blijft de bestaande toestand behouden**, ook als het risico bij aanvang al boven de toegestane grens ligt. Een onhaalbaar verzoek is op zichzelf geen aanwijzing voor een modelgebrek en evenmin een reden om de grens te wijzigen.

`scalar_interval` implementeert het euclidische scalaire resultaat voor een algemene waarnemingsruimte uit propositie B.5. De functie onderscheidt het inproduct van de taakgradiënt met de geprojecteerde informatiegradiënt van het inproduct met de oorspronkelijke informatiegradiënt. Een unittest controleert het voorbeeld uit bijlage B.2.

Deze synthetische demonstratie illustreert het mechanisme voor modelupdates. De preprint beschrijft de neurale experimenten afzonderlijk. De implementatie omvat geen toetsing van populatierisico’s, certificaten voor gradiëntfouten of vertraagde specificaties. Meer informatie daarover staat in de preprint.

### Wegwijzer door de repository

- `hclm.py` — Analytisch model, lokale beperkingen, exacte projectie op de tweedimensionale toelaatbare verzameling en toetsing van eindige stappen.
- `run_experiment.py` — Deterministisch experiment en uitvoer in CSV en JSON.
- `tests/` — Tests van de wiskundige consistentie en de voorwaarden voor vrijgave.
- `docs/` — Browsersimulator, stroomschema, schermafbeeldingen en grafieken van de trajecten.
- `results/` — Ruwe gegevens en samenvatting van de standaardsimulatie.

</details>

## Bronvermelding

[HCLM-preprint](https://arxiv.org/abs/2605.22940) · [DOI](https://doi.org/10.48550/arXiv.2605.22940) · [Alle onderzoeksfiguren](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/all.html?lang=nl)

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
