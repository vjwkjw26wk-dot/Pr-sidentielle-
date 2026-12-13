# Lot 4 — Distribution complète des niveaux de vie par décile (13 déc. 2026)

Script : `l403_distribution_complete.py` (M10 statique de la traduction + M16 appliqué aux ménages de la
microsimulation de base + M43). Résultats : `resultats/l403_distribution_pE8.csv`, `l403_coherence_pE8.csv`.

## Décomposition

- **Effets directs des mesures** : (1) microsimulation statique M10 (impôts, prestations, année de base) ; (2) transferts
  hors microsimulation (point d'indice, prestations, chômeurs) et droits de succession (canaux « direct »,
  « transferts », « successions » de M16).
- **Effets indirects (évolution de l'économie)** : salaires, emploi, revenus du patrimoine et des indépendants, prix
  (dont fiscalité indirecte par les prix), indexation des pensions et prestations (M16, à partir des trajectoires de M8).
- **Services publics reçus** (M43, volume).

## Contrôle micro-macro (critère du lot 4 : < 1 %)

Écart entre la variation du revenu disponible réel macroéconomique (M8) et la somme des ménages, effet statique compris
(en % du revenu disponible) : Mélenchon +0,31 / +0,32 / +1,04 (2030 / 2036 / 2046) ; Le Pen −0,30 / −0,55 / −0,82.
**Critère atteint à 2030 et 2036, limite en 2046.** Philippe : microsimulation statique absente de la traduction en
cache (à produire : exécution OpenFisca du programme, L4-01).

## Résultats 2036 (€ par unité de consommation, pE8, R2)

| Décile | Mélenchon direct | indirect | services | **total** | Le Pen direct | indirect | services | **total** |
|---|---|---|---|---|---|---|---|---|
| 1 | +228 | −13 | +1 258 | **+1 472** | +216 | −578 | −509 | **−871** |
| 5 | +564 | −14 | +1 084 | **+1 635** | +250 | −185 | −439 | **−374** |
| 10 | −4 701 | −69 | +988 | **−3 782** | +452 | −1 684 | −400 | **−1 632** |

Philippe (sans effet statique) : services −240 à −190 €/UC, indirect +142 (D1) à +827 (D10).

## Hypothèses provisoires

Seniors des réformes de l'âge : actifs = emploi additionnel de la traduction, pensions = ajustement des prestations [A]
(l'information « seniors » complète n'est pas conservée dans la traduction en cache). Effet statique figé à l'année de
base, en part constante du revenu. Services : conventions de M43.
