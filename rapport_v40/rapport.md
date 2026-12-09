---
title: "Programmes présidentielles 2027 : croissance, pouvoir d'achat, finances publiques et règle d'or"
subtitle: "Rapport économique de référence — version 4.0 (audit contradictoire, corrections, règle d'or D)"
author: "Projet « Présidentielle » — modèle ouvert de l'économie française"
date: "1er décembre 2026 — configuration p5, moteur dynamique M32-M35, corrections de l'audit V7"
lang: fr-FR
documentclass: report
top-level-division: chapter
classoption: [11pt, a4paper]
geometry: [margin=2.3cm, top=2.4cm, bottom=2.4cm]
mainfont: "TeX Gyre Pagella"
mathfont: "Latin Modern Math"
sansfont: "TeX Gyre Heros"
monofont: "DejaVu Sans Mono"
linestretch: 1.1
toc: true
toc-depth: 2
numbersections: true
colorlinks: true
linkcolor: "blue!50!black"
urlcolor: "blue!50!black"
header-includes: |
  \input{entete.tex}
---

# Résumé exécutif {-}

**Objet.** Ce rapport compare les programmes économiques de Jean-Luc Mélenchon, Marine Le Pen et Édouard Philippe, tels
que traduits à partir du corpus du projet (arrêté au 24 novembre 2026), à une référence « à politique inchangée ». Les
horizons sont 2031 (5 ans), 2036 (10 ans) et 2046 (20 ans, macroéconomie seulement). Il s'appuie sur un modèle
macroéconomique de l'économie française couplé à une microsimulation dynamique : 86 600 personnes suivies chaque année,
impôts et prestations recalculés par OpenFisca.

**Ce qui change depuis la version 3.0.** Un audit contradictoire de l'ensemble du modèle et de la traduction des
programmes a recensé 38 anomalies (chapitre \ref{ch:audit}, annexe \ref{ann:registre}). Les 24 erreurs et mécanismes
défaillants qui pouvaient l'être ont été corrigés, sans recalibrer un paramètre pour rendre un résultat plus intuitif.
Les principales corrections :

- **Le Pen** : le « coût de l'immigration » remplacé par un paquet migratoire explicite, avec ses effets démographiques ;
- **Philippe** : les 37 heures traduites en heures payées, à couverture et productivité horaire explicites ;
- **Mélenchon** : le double compte du point d'indice supprimé, la diffusion du SMIC représentée par rang de salaire ;
- **ensemble** : impôts sur les produits, chômage structurel, droits de succession (érosion), R&D et logement social.

Les conclusions changent en ampleur, pas en signe. La plus forte révision concerne le niveau de vie réel moyen du
programme Mélenchon : +2,1 % en 2036 au lieu de +3,8 %.

## Résultats centraux {-}

*Écarts à la référence, lecture centrale (configuration p5, règle budgétaire figée, moteur dynamique avec boucle de
consommation). Niveau de vie : moyenne réelle par unité de consommation. [SIM]*

| | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| PIB 2031 / 2036 / 2046 | −0,4 / −2,8 / −3,8 % | −2,0 / −2,5 / −3,1 % | −0,5 / +0,9 / +2,1 % |
| Emploi 2036 | −679 000 | −857 000 | −757 000 |
| Prix à la consommation 2036 | +5,9 % | −0,8 % | −1,0 % |
| Revenu disponible réel 2036 | +2,2 % | −1,0 % | −0,2 % |
| Niveau de vie moyen 2031 / 2036 | +2,3 / +2,1 % | −0,6 / −0,8 % | −0,2 / 0,0 % |
| Niveau de vie, 1er décile / dernier décile 2036 | +4,6 / −2,9 % | −0,8 / −1,3 % | −0,5 / +0,1 % |
| Dette 2031 / 2036 / 2046 (points de PIB) | −14,2 / −16,2 / −12,5 | +4,8 / +9,5 / +21,2 | +5,2 / +11,2 / +19,0 |
| Dette 2036 (Md€ courants) | −192 | +163 | +395 |

## Sept enseignements {-}

1. **Le programme Mélenchon augmente le pouvoir d'achat moyen d'environ 2 %, en le redistribuant fortement** :
   +4,2 % pour la médiane, +4,6 % pour le premier décile, −2,9 % pour le dernier en 2036 ; pauvreté −2 points. Ce
   gain résiste à toutes les variantes testées (+1,7 à +3,4 % de revenu réel). Il vient des effets macroéconomiques :
   les mesures fiscales et sociales seules ont un effet moyen légèrement négatif (−0,4 %). Les deux tiers du gain
   tiennent à la hausse du prix de la valeur ajoutée intérieure plus rapide que celle des prix à la consommation. Cette
   hausse dépend de deux hypothèses fragiles : l'indexation des loyers et des prix d'importation exogènes
   (chapitres \ref{ch:pouvoir} et \ref{ch:melenchon}).
2. **Ce programme réduit l'activité à moyen terme** (PIB −2,8 % en 2036, −680 000 emplois), par le coût du travail,
   l'inflation (+5,9 %) et la retraite à 62 ans. **Sa baisse du ratio de dette n'est pas un excédent budgétaire.** Elle
   vient pour 70 % de la hausse du PIB nominal, c'est-à-dire des prix. Le reste tient à une convention de
   périmètre : le pôle public d'investissement est logé hors des administrations publiques. Requalifié en dépense
   publique, il ramène l'effet sur la dette à −1 point ; des taux indexés sur l'inflation française, à −10 points
   (chapitre \ref{ch:dette}).
3. **Le programme Le Pen dégrade l'activité, le niveau de vie et la dette.** Le retour à 62 ans en est la cause
   principale : −617 000 emplois et +10 points de dette à lui seul. Le résultat dépend de façon critique de l'emploi
   des seniors. Si les seniors maintenus en activité ne trouvent pas d'emploi supplémentaire, le programme réduit la
   dette de 1,6 point au lieu de l'augmenter de 9,5. Le paquet migratoire, désormais représenté avec ses effets sur la
   population, réduit la dette de 0,8 point mais coûte 106 000 emplois : les économies ne sont plus comptées sans
   leurs conséquences.
4. **Le programme Philippe est proche de la neutralité pour le niveau de vie, mais il augmente la dette** (+11 points
   en 2036) **et le chômage** (+3,4 points). Les 37 heures sont la cause principale : +11 points de dette, −410 000
   emplois. C'est le résultat le moins fiable du rapport, car le modèle ne représente pas la durée du travail. La
   bascule des impôts de production vers les cotisations coûte 526 000 emplois dans le modèle ; la retraite à 65 ans
   est le seul bloc qui améliore à la fois l'emploi (+262 000) et la dette (−3,2 points).
5. **La référence elle-même n'est pas soutenable** : dette de 164 % du PIB en 2036 et 258 % en 2046 sans réaction
   budgétaire. L'écart entre taux d'intérêt et croissance nominale y atteint +2,5 à +2,8 points. **Sous la règle d'or D**
   (règle d'or nette, plafond européen de dépenses nettes, frein à la dette), l'effort exigé croît chaque année de la
   vitesse maximale (0,8 point), jusqu'à 15 points de PIB en 2046. Le chômage monte à 13,7 %, et la dette atteint
   encore 189 % (chapitre \ref{ch:regle}). **Aucun programme ne respecte la règle.** Mélenchon heurte d'abord le
   plafond européen de dépenses (dépassement de 6,5 points en 2036). Le Pen et Philippe heurtent d'abord la règle d'or
   nette (déficit courant supérieur de 1,4 à 1,5 point à la référence). Ces conclusions dépendent d'une hypothèse de
   taux élevée (OAT 4,9 %).
6. **Mesures efficaces, incertaines, coûteuses** (chapitre \ref{ch:efficacite}).
   - *Efficaces pour le niveau de vie médian, à coût budgétaire donné* : prime d'activité, allocations familiales,
     CSG sur l'activité.
   - *Efficaces pour l'emploi* : allègements de cotisations ; l'effet est probablement surestimé pour un allègement
     non ciblé.
   - *Incertaines, ou sous-estimées par construction* : éducation, santé, investissement public, R&D. Leurs bénéfices
     (services rendus, capital humain, rendement du capital) sont mal ou pas représentés.
   - *Coût disproportionné* : baisse des impôts de production, de la TVA et de la première tranche de l'IR.
7. **Des combinaisons de mesures** (chapitre \ref{ch:combinaisons}) {{COMBI_RESUME}}

## Ce qui est robuste et ce qui ne l'est pas {-}

| Résultat | Robuste ? | Ce qui le fait varier |
|---|---|---|
| Signe des effets sur le niveau de vie (Mélenchon +, Le Pen −, Philippe ≈ 0) | **oui** (toutes variantes, trois méthodes) | — |
| Redistribution de Mélenchon vers le bas de la distribution | **oui** | ampleur : diffusion du SMIC |
| Baisse de l'activité à dix ans avec Mélenchon et Le Pen | **oui pour le signe** | ampleur −0,7 à −4 % : fermeture du modèle, pente de la courbe de salaire |
| Baisse du ratio de dette avec Mélenchon | **non** | périmètre APU (−16 → −1 point), taux (−10 points) |
| Hausse de la dette avec Le Pen | **non** | emploi des seniors (+9,5 → −1,6 point) |
| Hausse de la dette avec Philippe | **en partie** | traduction des 37 heures |
| Saturation de la règle d'or D | **oui dans la référence** | taux d'intérêt (stabilisation vers 155-160 % avec OAT 3,8 %) |

## Volets de la mission {-}

| Volet | Où | Statut |
|---|---|---|
| V1 Audit contradictoire du modèle et de la traduction | chapitres \ref{ch:audit}, \ref{ch:traduction} ; annexe \ref{ann:registre} | traité : 38 anomalies, 24 corrigées |
| V2 Pouvoir d'achat et inflation (Mélenchon) | chapitres \ref{ch:pouvoir}, \ref{ch:melenchon} | traité |
| V3 Efficacité des mesures, combinaisons, successions | chapitres \ref{ch:efficacite}, \ref{ch:combinaisons} | traité |
| V4 Finances publiques et dette | chapitre \ref{ch:dette} | traité |
| V5 Règle d'or, variante D | chapitre \ref{ch:regle} ; annexe \ref{ann:regle} | traité |
| V6 Corrections et nouvelles simulations | chapitre \ref{ch:audit} ; annexe \ref{ann:registre} | traité ; 14 limites documentées non corrigées |
| V7 Rapport complet | ce document | — |

{{CHAP:00_guide}}

{{CHAP:01_audit}}

{{CHAP:02_traduction}}

{{CHAP:03_simulateur}}

{{CHAP:04_reference}}

{{CHAP:05_macro}}

{{CHAP:06_niveau_vie}}

{{CHAP:05_pouvoir_achat}}

{{CHAP:09_melenchon}}

{{CHAP:09a_blocs}}

{{CHAP:08_dette}}

{{CHAP:07_regle_or}}

{{CHAP:10_efficacite}}

{{CHAP:11_combinaisons}}

{{CHAP:12_conclusions}}

\appendix

{{CHAP:annexes}}
