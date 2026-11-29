# Registre des hypothèses de la couche de traduction (`simulateur/executer.py`) — refonte v2

Objet : rendre identifiable chaque hypothèse économique logée dans la traduction des mesures (principe B du mandat). Statut :
[D] donnée observée, [E] estimé (ici ou dans une étude), [C] calibré, [L] littérature, [H] hypothèse structurelle, [X]
hypothèse exploratoire. « Destination » : où l'hypothèse doit vivre à terme.

## 1. Déjà transférées dans un module (configuration p5)

| Hypothèse | Avant (v1.2) | Après (v2) | Statut | Module |
|---|---|---|---|---|
| Incidence de long terme des cotisations employeurs sur les salaires | λ = 0,5 imposé (`INCIDENCE_SALAIRES["cotisations"]`) | **résulte du modèle** : la mesure déplace le coin socio-fiscal ; la courbe de salaire (σ_W = 1) et le chômage structurel endogène (Σ/β) déterminent l'incidence | σ_W [L Mésange 2017], β [C sur Mésange 2017] | M8, M31 |
| Effet du SMIC sur le chômage structurel | u* relevé à la main (1,0 pt pour +15 %) | part permanente → cible WS → u* endogène ; effet de composition (coût relatif des groupes bas) dans M31 | groupes [H], diffusion [L], élasticité [L] | M31 |
| CSG sur l'activité | aucun effet sur le marché du travail | entre dans le coin socio-fiscal (assiette ≈ 72 % de D1) | [C] | M31 |
| Âge légal : actifs seniors | rapport appliqué à la population active | composante « retraites » de M30 ; la part k = 0,89 des actifs supplémentaires reste dans son emploi (maintien dans l'emploi existant, `emploi_additionnel`), la part (1 − k) rejoint le chômage et est absorbée par le marché du travail | k [E, 2010-2019] | M30, M9 |
| Offre de travail (M15) et migrations (M29) | ajouts directs à la population active | composantes « participation » et « migrations » de M30 (point d'entrée unique, contrôles) | inchangés | M30 |
| Variantes démographiques (Insee) | non représentables | composante « demographie » de M30 + dépenses d'éducation et de santé par usager | coûts [E/F], profil [H] | M30 |

## 2. Restant dans la traduction (à transférer ; ordre d'impact)

| Constante | Valeur | Statut | Effet | Destination proposée |
|---|---|---|---|---|
| `INCIDENCE_SALAIRES["is"]`, `["impots_production"]` | 0,3 ; 0,2 | [L]/[H] | partage capital/travail des impôts sur les entreprises | règle de prix (M18 : coût du capital) — l'IS doit passer par le coût d'usage, pas par la cible salariale |
| `REPERCUSSION_IMPOTS_PRODUCTION` | 0,5 | [H] | prix | M18 |
| `REPERCUSSION_TVA_V07`, `PROFIL_REPERCUSSION` | 0,95 / 0,5 ; 0,6 | [E étrangère/L] | prix, pouvoir d'achat | M18 (prix de demande) |
| `EFFET_FORMATION` | 0,02 pt de u* par Md€ | [X] | u* | M31, variante seulement |
| `EFFET_AC` (assurance chômage) | 0,063 pt pour 10 % | [L] | u* | M31 (déterminant de la courbe WS : taux de remplacement) |
| `ADDITIONNALITE_RD`, `ELAST_STOCK_RD`, `ELAST_CAPITAL_PUBLIC` | 0,7 ; 0,08 ; 0,08 | [L]/[X] | productivité | module de productivité (expérimental) |
| `COMPENSATION_PRODUCTIVITE_HORAIRE` | 0,7 | [H] | emploi (35 h) | M31 (durée du travail) |
| `COUT_PUBLIC_POINT_SMIC`, rendements (TVA, PFU, successions, carbone), `COUT_AGENT_PUBLIC` | — | [D]/[E] | chiffrage | registre des données (ce sont des chiffrages, non des comportements) |
| `RECETTES_CIBLEES` (érosion), `HORS_APU` (additionnalité) | fourchettes | [H] | rendement, investissement | M13 (assiettes) et M21 (financement) |

## 3. Règle

Toute nouvelle mesure du catalogue doit se traduire en **paramètres du modèle** (assiette, taux, coin, population,
dépense) ; un effet de comportement ne peut être ajouté dans la traduction que s'il n'existe pas de mécanisme dans le
modèle pour le produire, et il doit alors figurer dans ce registre avec son statut et une fourchette.
