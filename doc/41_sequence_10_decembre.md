# 41 — Séquence du 10 décembre 2026 : consolidation du lot 1, défaut de productivité, règle d'or, début du lot 3

Branche `lot0` (dernier commit après `daf4d24`). Suivi : `SUIVI.md`. Provenance : `doc/BRANCHES_ET_VERSIONS.md`.
Configuration de travail proposée : **p8 + `regime_lot1("R2")`**. La configuration p5 reste la référence v4.0
reproductible.

## Socle
- Branches et provenance de la v4.0 documentées.
- Dépendances figées (pandas 2.3.3).
- Non-régression étendue aux résultats historiques : programmes v4.0 en 2036 et règle d'or D du doc 38.
- Isolation des configurations : tests réussis.

## Lot 1 — dette
- Prime souveraine (9 pays, 2000-2025) :
  - le seuil est mal identifié (60-100 %) ;
  - pente au-delà de 90 % : 3,3 pb (MCO) contre 1,0 ± 1,7 pb (2SLS) ; intervalle retenu [1 ; 4,2] pb ;
  - persistance de l'écart OAT-Bund désormais estimée (ρ = 0,42-0,54).
- Écart avec la Commission (DSM 2025) en 2036 : 161,0 % contre 144,0 %, soit +17,6 points, qui se décomposent ainsi :
  - taux apparent : +9,5 (charge d'intérêts 2025 déjà plus élevée : 2,8 % du PIB contre 2,3 %) ;
  - solde primaire : +6,9 (pensions M9) ;
  - inflation : +2,9 ;
  - croissance réelle : −1,8.
- Dépenses d'éducation et de santé liées à l'âge intégrées à la référence (p7).

## Lot 2 — productivité
- Cause 1 du défaut corrigée (p8) : la boucle prix-salaires n'avait pas d'ancrage nominal, et le salaire réel ne
  suivait pas la productivité. La cible salariale est désormais en prix à la consommation (convention de Mésange).
  - Choc de productivité +1 % : la hausse de dette en 2046 passe de +15,4 à +6,7 points.
- Cause 2 encore ouverte (L2-02) : la demande rejoint lentement le potentiel. C'est le prochain chantier.
- Effet de p8 sur la dette des programmes en 2046 : Mélenchon −26,4 → −8,6 points (moins d'inflation) ; Le Pen +21,9 →
  +21,1 ; Philippe +29,7 → +23,6.

## Règle d'or D
- La clause de récession est réservée aux chocs conjoncturels, avec report de l'effort.
- Elle supprime un allègement artificiel : pour Mélenchon (p5), la dette en 2046 passe de +16,6 à −6,7 points.

## Lot 3 — compétences (module M36, recensement 2022)
- Matrice branches × 29 domaines de métiers × 5 niveaux de diplôme.
- Départs en fin de carrière : 622 000 par an, contre environ 700 000 dans Métiers en 2030.
- Capital humain par génération : la contribution à la productivité passe de 0,18 pt/an (2026) à 0,02 (2046).
- Une politique de +10 points de diplômés du supérieur relève la productivité de 1,3 % en 2046. Sa transmission
  macroéconomique reste bridée par L2-02.
