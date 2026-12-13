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
