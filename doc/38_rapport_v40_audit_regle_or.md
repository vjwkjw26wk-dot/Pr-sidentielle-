# Rapport v4.0 — audit contradictoire, corrections, règle d'or D (1er décembre 2026)

Branche `moteur-dynamique`, commits 6093b15 (corrections), c276473 (audits), f338c43 (rapport complet) — **jamais poussés** ; reconstruits sur `v40-reconstruction` (commit 1427459), voir `BRANCHES_ET_VERSIONS.md`.
PDF : `rapport_v40/livrables/Rapport_programmes_2027_v4.0.pdf` (96 pages).

## Corrections (registre V7, 40 anomalies : 18 corrigées dans le code, 7 variantes, 6 traitées dans le rapport, 9 ouvertes)
- Point d'indice : double compte micro supprimé, inclus dans le PIB nominal (V7-PA-01, V7-D06).
- Diffusion du SMIC par rang de salaire (V7-PA-03) ; asymétrie salariale dans le décalage de u* (V7-PA-04).
- Impôts sur les produits : 41 % assis sur la consommation (V7-03).
- Le Pen : « coût de l'immigration » remplacé par un paquet migratoire M29 explicite.
- Philippe : 37 h en heures payées, couverture 0,5, production par heure 0,7.
- Successions : érosion 25 % (10-40 %), montée en charge 2 ans ; R&D additionnalité 0,5 ; logements sociaux additionnalité 0,5.

## Résultats centraux 2036 (écarts à la référence, lecture dynamique)
| | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| Niveau de vie moyen | +2,1 % | −0,8 % | 0,0 % |
| PIB | −2,8 % | −2,5 % | +0,9 % |
| Emploi | −679 000 | −857 000 | −757 000 |
| Dette (pt PIB) | −16,2 | +9,5 | +11,2 |

Robustesse : dette Mélenchon −1 pt si le pôle d'investissement est en APU, −10,4 avec taux indexés sur l'inflation (Fisher) ; loyers indexés sur les salaires → RDB réel +1,8 % au lieu de +2,2 %. Dette Le Pen −1,6 pt si les seniors maintenus ne trouvent pas d'emploi.

## Règle d'or D
Saturée dans tous les mondes (effort +0,8 pt/an, 15 pts en 2046, dette de référence 189 %). Mélenchon heurte d'abord le plafond européen de dépenses (C1), Le Pen et Philippe la règle d'or nette (C2).

## Combinaisons (v4.0)
C1 médiane +2,4 %, dette +0,7 ; C2 +0,7 %, dette +1,7 (contrainte dépassée) ; C3 +1,5 %, −0,3 ; C3b (sans successions) +1,3 %, −0,1. Toutes dépassent leur contrainte en fermeture explicite (p5x).

## Suite
Interface publique non commencée. Priorités modèle : taux endogènes, durée du travail, absorption des chocs d'offre.
