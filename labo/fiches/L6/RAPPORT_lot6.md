# Lot 6 — Évaluation des mesures (MVPF) et optimisation multi-objectifs (13 déc. 2026)

Module `src/m46_evaluation.py` ; scripts `l601a_traductions.py`, `l601b_simulations.py`, `l602_combinaisons.py`,
`l603_validation.py` ; conventions détaillées : `NOTE_MVPF.md`. Configuration pG1 (pF5 + postes publics en effectifs),
régime R0 (sans règle budgétaire : le coût d'une mesure apparaît dans le solde et la dette), BCE, prime de risque centrale.

## Conventions (provisoires, modifiables dans `CONVENTIONS`)

- **Coût net** : valeur actuelle de la dégradation du solde primaire (effets de retour macroéconomiques compris), de 2028
  à l'horizon, M€ de 2025 déflatés par les prix de la référence ; intérêts exclus.
- **Bénéfices (CAP)** : valeur actuelle du revenu disponible réel des ménages (chaque trajectoire à ses propres prix)
  + services publics individualisables au coût (M43, variante « hors services » publiée). Le PIB n'est jamais un bénéfice
  en soi ; les économies budgétaires ne sont jamais un bénéfice.
- **Travail supplémentaire** (âge légal, durée du travail) : le revenu d'activité additionnel est compensé par la perte de
  temps libre (enveloppe) : CAP corrigé = CAP − masse salariale nette réelle additionnelle (taux net 0,77 [H]).
- **MVPF** = CAP / coût net ; coût ≤ 0 et CAP ≥ 0 : infini ; mesure de recettes : coût en bien-être par euro levé.
- **Actualisation** : 3,2 % réel (central), variantes 2 % et 4,5 % ; horizons 2030, 2036, 2046.
- **Déciles** : statique (microsimulation) + indirect (M16) + services (M43), en % du niveau de vie de base, 2036.

## Résultats par mesure (VA 2028-2046, Md€ 2025)

| Mesure | Coût net | CAP | MVPF | Emploi 2046 (k) | Dette 2046 (pt) | D1 − D10 (pt) |
|---|---|---|---|---|---|---|
| Éducation (ou santé) +10 Md€ | 88 | 158 | 1,80 (0,84 hors services) | +87 | +5,5 | +4,7 |
| Investissement public +10 Md€ | 128 | 53 | 0,42 | −2 | +8,7 | 0,0 |
| Aide à la R&D +3 Md€ | 38 | 18 | 0,47 | +2 | +2,7 | 0,0 |
| Formation +2 Md€ | 10 | 35 | 3,5 | +32 | +0,6 | +1,0 |
| Emploi public +100 000 | 13 | 73 | 5,5 | +82 | +0,4 | +2,6 |
| Point d'indice +3 % | 80 | 205 | 2,6 | +2 | +3,9 | +2,4 |
| Cotisations employeurs −10 Md€ | 3 | 206 | 63 | +164 | +1,6 | +1,3 |
| Impôts de production −10 Md€ | 132 | 55 | 0,42 | +15 | +9,7 | −0,2 |
| IS −3 pts | 130 | 69 | 0,53 | +12 | +8,5 | −0,2 |
| TVA −1 pt | 102 | 63 | 0,61 | +19 | +8,0 | +0,2 |
| CSG activité −1 pt | 37 | 290 | 7,9 | +179 | +3,2 | +1,0 |
| IR tranche sup. +5 pts | 3 | −10 | (coût sans recette) | +4 | +0,3 | −0,7 |
| RSA +10 % | 41 | 16 | 0,38 | −22 | +2,8 | +2,5 |
| Prime d'activité +10 % | 28 | 62 | 2,2 | +47 | +2,0 | +0,8 |
| Transferts +0,3 pt PIB | 120 | 157 | 1,3 | +13 | +8,3 | +5,6 |
| SMIC +5 % | 146 | 17 | 0,12 | −173 | +8,5 | 0,0 |
| Âge légal 65 ans | −98 | −19 | 0,19 € perdu par € | +350 | −7,9 | +0,9 |
| ISF 0,5 % | −16 | −39 | 2,4 € perdus par € | +2 | −1,0 | +0,4 |
| Successions +30 % | −59 | −9 | 0,15 € perdu par € | −6 | −4,0 | +0,9 |
| 37 heures | −22 | +204 | infini | +51 | −1,5 | −0,1 |
| Allocations chômage −10 % | −67 | −65 | 0,98 € perdu par € | +17 | −4,4 | −1,2 |
| Fonctionnement −10 Md€ | −88 | −158 | 1,80 € perdu par € | −86 | −5,5 | −4,3 |

## Combinaisons et frontières de Pareto

22 mesures (santé exclue, identique à l'éducation dans le modèle), 4,2 millions de combinaisons par métamodèle additif.
Objectifs : CAP, écart D1−D10, emploi 2036, productivité 2046, dette 2046. Fronts exacts à deux objectifs (chacun contre
la dette) et front à cinq objectifs (1 043 points, sur les fronts 2D et un échantillon de 100 000 combinaisons).
Résultats : `l602_fronts_pG1.csv`, `l602_pareto5_pG1.csv`, `l602_cibles_pG1.csv` (meilleure combinaison pour une dette
2046 au plus de +5, 0, −5 points), `l602_frequence_front_pG1.csv`.

Mesures les plus présentes sur le front : âge légal 65 ans (95 %), 37 heures (91 %), baisses de cotisations et de CSG
(86 %), droits de succession (77 %) ; les moins présentes : SMIC +5 % (6 %), TVA −1 pt (17 %), IS −3 pts (18 %),
impôts de production (34 %).

**Validation de l'additivité** (`l603`, deux combinaisons du front simulées conjointement) : écarts de 0,07 point de PIB,
2 % de l'emploi, 0,5 point de dette en 2046 ; coût actualisé : 9 Md€ d'écart sur la combinaison V1 (11 mesures). Le
métamodèle est fiable à ce niveau pour ces combinaisons ; à revérifier pour les combinaisons à forte composante
commerciale (validation v0.4 : 3,9 points).

## Limites et anomalies (registre L6-01 à L6-05)

- L6-01 : les baisses de prélèvements sur le travail (cotisations, CSG) s'autofinancent presque entièrement (≈ 98 % pour
  les cotisations) : élasticité de l'emploi au coin socio-fiscal calée sur Mésange (variante cotisations), mais retour
  fiscal supérieur aux estimations publiées (de l'ordre de 40 à 60 %). Ces mesures dominent les fronts : **les fronts
  sont conditionnels à L6-01**.
- L6-02 : hausse de l'IR des hauts revenus : rendement net de 0,28 Md€ après comportements (0,85 statique), effacé par une
  perte macroéconomique (TVA, cotisations) plus forte que la recette : à auditer.
- L6-03 : la dépense par fonction (éducation, santé) n'a pas d'effet propre : le capital éducatif de M44 dépend de la
  consommation publique totale.
- L6-04 : la valeur du temps libre n'est corrigée que par la masse salariale ; les 37 heures gardent un CAP élevé (hausse
  de la productivité horaire et des salaires, non corrigée).
- L6-05 : l'immigration de travail (lot 3) : faut-il compter le revenu des entrants dans le CAP ? Choix structurant,
  laissé ouvert (MVPF publié comme non interprétable).
- Les déciles des mesures non microsimulées n'ont que l'effet indirect M16 ; pas de pondération distributive au central.

## Audit du 13 déc. 2026 (soir) — L6-01, L6-02, L6-05 ; configuration pG2

### L6-01 — autofinancement des baisses de prélèvements sur le travail (`l604`, `l605`)

Mécanismes (M08, cotisations employeurs −10 Md€, pG1, points de PIB, 2036) : recettes −0,24 (cotisations −0,30, TVA
+0,07, IS +0,01, IR −0,02) ; dépenses primaires −0,35 : allocations chômage −0,11 (+200 000 emplois, chômage −0,56 pt),
prestations indexées −0,11 (prix −0,33 %, PIB nominal +0,23 %), consommation publique en volume −0,07, rémunérations
publiques −0,05. Coût du travail par tête −1,05 % la 1re année (choc), −0,3 % en 2046 : l'essentiel de la baisse revient
aux salariés à long terme (salaire brut ≈ +0,75 %). Emploi : +77 000 en 2030, +202 000 en 2036, +164 000 en 2046 : la
baisse du coin socio-fiscal (−0,89 %) abaisse u* de Σ·Δcoin/β ≈ 0,5 point (Σ = 1, β = 0,018, Mésange 2017).

| Hypothèse (VA 2028-2046) | Autofinancement | MVPF | Emploi 2046 |
|---|---|---|---|
| Central pG1 | 98 % | 63 | +164 k |
| Paie publique indexée sur le brut (défaut corrigé) | 72 % | 6,9 | +166 k |
| β = 0,044 (équation estimée v1.2) | 54 % | 2,4 | +69 k |
| Σ = 0,5 | 61 % | 2,9 | +84 k |
| Sans choc immédiat de coût | 115 % | infini | +171 k |
| Prudente (paie brute + β 0,044) | 28 % | 2,5 | +70 k |
| ρ = 0,10 / 0,35 | 84 % / 107 % | 7,5 / infini | +163 k / +152 k |
| Prix propres au lieu des prix de la référence | −3 à −4 points | | |
CSG activité −1 pt : 80 % (central), 50 % (β 0,044) ; 65 % / 92 % selon ρ.

Diagnostic : (1) **défaut corrigé** (configuration pG2) : la paie publique suivait le coût salarial marchand, cotisations
employeurs comprises : une baisse de cotisations privées réduisait la paie des fonctionnaires (26 points d'autofinancement
artificiels ; à l'inverse, la hausse de 25 Md€ de cotisations de Philippe augmentait la paie publique : dette Philippe
2046 −4,7 → −9,8 points en pG2) ; (2) le reste tient au calibrage Mésange de la courbe de salaire (β = 0,018, Σ = 1),
conservé au central : avec la pente estimée sur données françaises (0,044) l'effet emploi est divisé par 2,4 ;
(3) différences de périmètre avec les évaluations publiées : baisses générales non ciblées sur les bas salaires (effets
emploi plus faibles dans les évaluations du CICE que pour les allègements ciblés), dépenses publiques fixées en volume
ici (le PIB plus élevé réduit leur poids), horizon long (2046) et fermeture par u*. La base de mesures « β = 0,044 »
(`l601_resultats_pG2b`) et ses fronts (`l602_*_pG2b`) sont publiés à côté du central.

### L6-02 — IR des hauts revenus (`l606`, instrumentation de M8)

Rendement : statique 0,85 Md€, net des comportements 0,28 Md€ (part perdue 67 % au central, M13), cohérent avec les
recettes simulées (+0,011 pt de PIB). La recette était effacée par **un défaut** : la correction de consommation de
M14 pour les dividendes (propension du dernier centile) n'était appliquée qu'aux variantes comportant une mesure
microsimulée, jamais à la référence : biais de −2,0 Md€ de revenu effectif pour la consommation (−0,1 % de
consommation), pour toutes les mesures microsimulées et pour les programmes Mélenchon et Le Pen (pas Philippe).
Corrigé dans pG2 (`conso_effectif_reference`) : IR +5 pts : recette nette actualisée 3,8 Md€, coût en bien-être
1,46 € par euro levé. La part perdue de 67 % (élasticités M13 sur les taux supérieurs) reste élevée par rapport à
e = 0,2 (18 %) : registre L6-02b.

### L6-05 — immigration de travail : deux périmètres (`l307`, M47.cap_residents_initiaux)

+50 000 entrées nettes par an (pG2, R0, VA 2028-2046) : coût net −58 Md€ (gain pour les finances publiques), emploi
+376 000 en 2046. Bénéfice pour l'ensemble des résidents (entrants compris) +149 Md€ (MVPF infini) ; pour la population
résidente initiale −36 Md€ (revenu des entrants et dilution des services publics : 185 Md€), soit 0,61 € de bien-être
perdu par euro gagné par les finances publiques ; si ce gain était rendu aux résidents initiaux, solde de +22 Md€.
Les deux résultats sont conservés ; à moyen terme (2036), MVPF 11 (ensemble) et −5,6 (résidents initiaux).
