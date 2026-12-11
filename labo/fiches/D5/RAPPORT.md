# D5 — Recalibrage de la vitesse de rappel de Z (ρ)

Demande de Jean (11 déc., 9 h 37) : estimer plusieurs vitesses de retour à partir des séries longues de chômage de
l'Insee depuis 1975, en distinguant épisodes conjoncturels, ruptures structurelles et changements de régime ; ne pas
déduire mécaniquement une vitesse unique (le chômage structurel est lui-même estimé et incertain) ; comparer avec
Mésange et les rétrosimulations ; mesurer la contribution résiduelle de Z sans chercher à la minimiser.

Script : `d5_vitesse_z.py` (`donnees`, `modele [permanent] conf...`). Résultats : `resultats/d5_donnees.json`,
`resultats/d5_modele.json`.

Données [D] : Insee, taux de chômage BIT, France métropolitaine, CVS, trimestriel 1975 T1-2026 T1 (idbank 001688526,
`data/raw/insee_chomage_bit_001688526.xml`) ; Commission européenne, AMECO, NAWRU et taux de chômage, 13 pays
(`data/raw/ameco_nawru_chomage.csv`). Le NAIRU n'est plus publié dans l'Economic Outlook 120 de l'OCDE.

## A. Données : vitesse de résorption de l'écart de chômage

AR(1) annuel sur l'écart g = u − u*, écarts-types HAC ; demi-vie = ln 0,5 / ln ρ_annuel.

| Mesure de u* (France, 1975-2025) | ρ annuel | demi-vie (ans) | IC 90 % |
|---|---|---|---|
| NAWRU de la Commission | 0,83 (0,06) | 3,8 | [2,2 ; 10,5] |
| Moyennes par régime (ruptures estimées) | 0,69 (0,11) | 1,8 | [1,0 ; 5,0] |
| Moyenne mobile 10 ans | 0,66 (0,09) | 1,7 | [1,1 ; 3,3] |
| Filtre HP λ = 10 000 | 0,60 (0,11) | 1,4 | [0,8 ; 2,8] |
| Filtre HP λ = 1 600 | 0,35 (0,14) | 0,7 | [0,3 ; 1,3] |

**Ruptures structurelles** (moyenne du taux de chômage, recherche exhaustive, BIC) : trois ruptures, régimes débutant
en 1981, 1993 et 2000 ; moyennes 4,4 % (1975-1980), 8,0 % (1981-1992), 9,9 % (1993-1999), 8,4 % (2000-2025).

**Changements de régime** (écart au NAWRU) : demi-vie 4,7 ans sur 1975-1989, 5,6 ans sur 1990-2007 (IC très large),
1,6 an sur 2008-2025.

**Épisodes conjoncturels** (pic de l'écart au NAWRU, délai pour en résorber la moitié) : 1985 → 4 ans ; 1994 → 5 ans ;
1997 → 3 ans ; 2015 → 3 ans.

**Comparaison internationale** (écart au NAWRU, 1985-2025) : demi-vie 1,3 an (États-Unis) à 11,8 ans (Italie) ;
France 3,7 ans ; Royaume-Uni 3,1 ; Pays-Bas 2,3 ; Suède 2,7 ; Espagne 5,5.

**Lecture.** La vitesse dépend fortement de la mesure de u*. Les filtres statistiques attribuent au structurel une partie
des fluctuations et donnent des retours rapides (0,7-1,7 an) ; le NAWRU, estimé avec une courbe de Phillips et lissé,
donne des retours plus lents (3,8 ans). Les épisodes, moins dépendants du filtre au pic, donnent 3 à 5 ans. Aucune
vitesse unique n'est identifiée ; une fourchette de 2 à 5 ans pour la demi-vie est défendable.

## B. Modèle : réponse du chômage selon ρ (configuration pE1, régime R2)

Choc : consommation publique +1 point de PIB à partir de 2027, soit temporaire (2027-2028), soit permanent.
Écart de chômage à la référence, en points.

| ρ | temporaire 2028 | 2030 | 2033 | permanent 2028 | 2030 | 2033 | 2040 | demi-vie (permanent) |
|---|---|---|---|---|---|---|---|---|
| 0,05 | −0,66 | −0,13 | −0,01 | −1,19 | −0,78 | −0,80 | −0,59 | ≈ 12 ans |
| 0,10 (pC5) | −0,64 | −0,10 | +0,03 | −1,19 | −0,74 | −0,72 | −0,42 | ≈ 9 ans |
| 0,20 | −0,62 | −0,05 | +0,08 | −1,19 | −0,67 | −0,57 | −0,21 | ≈ 5 ans |
| 0,35 | −0,58 | +0,01 | +0,13 | −1,19 | −0,57 | −0,39 | −0,11 | ≈ 2-3 ans |
| Z gelé | −0,67 | −0,15 | −0,05 | −1,19 | −0,81 | −0,89 | −0,81 | jamais |

1. **Choc temporaire** : le chômage revient en deux ans quelle que soit ρ, y compris sans Z. Les mécanismes explicites
   suffisent ; Z n'y joue presque aucun rôle (et crée un léger dépassement quand ρ est élevé).
2. **Choc permanent** : sans Z, les mécanismes explicites ne ramènent qu'un tiers de l'écart (de −1,19 à −0,8) et
   l'écart persiste. Toute la convergence vers u* au-delà vient de Z. ρ = 0,10 donne une demi-vie d'environ 9 ans,
   au-delà de toutes les mesures historiques (2 à 5 ans, IC du NAWRU compris jusqu'à 10,5).
3. **Mésange** : demi-vie de l'ordre de 4 ans selon la note D3 [L, valeur reprise du registre, non revérifiée sur le
   document source].

## Proposition (convention provisoire, conforme au mandat d'autonomie)

| Scénario | ρ | demi-vie modèle | Fondement |
|---|---|---|---|
| Lent | 0,10 | ≈ 9 ans | pC5 ; borne haute de l'IC du NAWRU |
| **Central provisoire** | **0,20** | **≈ 5 ans** | NAWRU (3,8), épisodes (3-5), sous-périodes 1975-2007, Mésange (≈ 4) |
| Rapide | 0,35 | ≈ 2-3 ans | filtres statistiques, période 2008-2025 |

Configurations : pE3 (ρ = 0,20), pE3_r10, pE3_r35, pE3_sansZ.

**Conséquence à garder en tête.** Augmenter ρ accroît le rôle de Z dans les variantes permanentes : Z ramène plus vite
le chômage vers u*, donc pèse davantage dans les résultats de moyen terme. Ce n'est pas un gain de réalisme du
mécanisme lui-même : Z reste une fermeture résiduelle. La contribution de Z est mesurée par les comparaisons avec et
sans Z (fiche E, comparatif final).

## Limites

- La vitesse historique mêle chocs temporaires et permanents ; le modèle n'a besoin de Z que pour les seconds.
- Le chômage structurel est estimé (NAWRU, filtres) ; ses révisions changent la vitesse mesurée.
- La rétrosimulation complète du modèle sur 1975-2025 n'est pas possible (le modèle commence en 2023 avec
  ancrage) ; la comparaison porte donc sur des réponses à des chocs, pas sur une rétrosimulation historique.
