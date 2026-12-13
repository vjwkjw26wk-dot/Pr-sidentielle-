# 40 — Exécution de la feuille de route post-audit : lot 0 terminé, lot 1 bien avancé, lot 2 commencé (9 décembre 2026)

Branches GitHub : `v40-reconstruction` (point de restauration v4.0), `lot0` (travail courant). Suivi : `SUIVI.md` ;
registre : entrées L0-*, L1-*, L2-*.

## Lot 0 — terminé
- La v4.0 n'avait jamais atteint GitHub. Elle a été reconstruite par rejeu des correctifs de la transcription de la
  session du 1er décembre. La règle d'or D, écrite par un agent et donc perdue, a été réimplémentée d'après le chapitre 7.
- Tableau du doc 38 reproduit (2036) : Mélenchon +2,09 % / −2,84 % / −683 000 / −15,9 pts ; Le Pen −0,77 / −2,47 / −858 000 /
  +9,6 ; Philippe −0,03 / +0,93 / −749 000 / +10,9 ; règle D en 2046 : effort 15,2 pts, dette 189,0 %.
- Pandas figé en 2.3.3 (`requirements-lock.txt`).
- Isolation des configurations (`m23.configuration_active`).
- Empreinte de non-régression.
- Calage avec reprise : 247 s au lieu de 1 700 s, identique au bit près.
- Tests : 25 réussis, 1 échec attendu.

## Lot 1 — dette endogène
- Prime souveraine (L1-01, panel de 9 pays, 2000-2025, hors crise) :
  - +3,1 pb par point de dette au-delà de 90 % du PIB, nulle en deçà ;
  - −4 pb par point de solde ;
  - inflation relative sans effet.
- Configuration p6 : la trajectoire de référence des taux ne gèle plus le pic d'octobre 2026 (OAT 4,89 %, écart au
  Bund de 147 pb).
- `regime_lot1` : règle de la BCE et prime estimée ; variante Fisher de contrôle.
- Test de l'inflation mondiale (+1 pt/an) : la dette réelle 2036 passe de −164 Md€ (taux exogènes) à −29 Md€.
- Programmes (L1-04), dette en points de PIB en 2046 :
  - Mélenchon : −12 → −26 ;
  - Philippe : +18,5 → +29,6 ;
  - Le Pen : +21,3 → +21,8.

  En 2036, les écarts restent de ±1,5 point.
- Référence R2 : 151 % du PIB en 2036, au-dessus des projections centrales publiées (≈ 125-130 %), proche des
  scénarios défavorables. Elle n'est pas forcée.

## Lot 2 — commencé
- Défaut L2-00 : un gain de productivité augmente la dette (+3,8 pts en 2036). Le gain passe par les prix plutôt que
  par le revenu ; l'emploi baisse de 232 000.
- Décomposition de la croissance 1995-2019 reproduite à partir d'EU KLEMS (écart moyen 0,01 pt). Depuis 2008, la
  composition du travail contribue pour 0,53 pt/an et la PGF pour environ 0.
- Indice de capital humain (éducation × âge × sexe) : corrélation de 0,98 à 1,00 avec EU KLEMS par branche.
- Données du lot 3 identifiées : enquête Emploi 2024, fichier détail ouvert (diplôme, métier, branche, heures).
