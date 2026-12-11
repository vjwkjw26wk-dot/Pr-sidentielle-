# Consolidation C — plan, état de reprise et historique (démarrée le 10 déc. 2026, 22 h)

Mandat de Jean (10 déc., 22 h 06) : première version macroéconomique consolidée à partir de p13, dans l'ordre :
1. anomalies comptables ; 2. population active → emploi → salaires → production ; 3. commerce extérieur et
compétitivité ; 4. effets de richesse et transmission des taux ; 5. réduction progressive de Z.
p13 reste la référence ; chaque étape a sa configuration versionnée (pC1 … pC5) ; les précédentes sont conservées.

## Architecture
- Les mécanismes 2-4 sont des modules séparés (`src/m41_travail.py`, `src/m40_commerce.py`, `src/m42_finance.py`)
  branchés sur le cœur par des crochets (`m8_modele._crochet`, `SPEC["mecanismes"]`) : chantiers parallèles sans
  modification concurrente de `m8_modele.py`. Le directeur ajoute les crochets manquants sur demande
  (`labo/propositions/C_*.md`).
- Outils communs : `labo/fiches/C/c_commun.py` (programmes, chocs simples, indicateurs, Z, bouclage).

## État de reprise (mis à jour à chaque étape)
| Étape | Configuration | État | Commit |
|---|---|---|---|
| C1 comptable | pC1 = p13 + intérêts versés aux détenteurs + borne φ 6 | fait (`resultats/c1_p13_pC1.md`) | voir git log |
| C2 travail | pC2 = pC1 + travail_v1 | fait (`labo/fiches/C2/RAPPORT.md`) | f9f4131 |
| C3 commerce | pC3 = pC1 + commerce_v1 | fait (`labo/fiches/C3/RAPPORT.md`) | 02fbbe8 |
| C4 finance | pC4 = pC1 + finance_v1 | fait (`labo/fiches/C4/RAPPORT.md`) | 22110a9 |
| revue croisée | — | faite par le directeur à l'intégration (pas d'agent : limite hebdomadaire) | |
| C5 consolidée | pC5 = pC1 + 3 mécanismes + calage sans exportations ; pC5x = ancien calage ; Z maintenu (ρ 0,10) | fait (`SYNTHESE_C5.md`) | |

## Historique des corrections et choix de calibration
- C1 (10 déc.) : variation de la charge d'intérêts APU (écart à sa part du PIB 2023 observée) versée à 50 % aux
  non-résidents (revenus primaires) et 17 % aux ménages (revenus de la propriété, un an de retard), le reste aux
  sociétés financières non modélisées [A]. Borne de φ relevée de 3 à 6 (signalement `phi_en_butee`). Effets : résidu
  de bouclage R0 2046 −10,7 → −4,8 pts de PIB ; solde extérieur de référence 2046 −5,3 → −10,8 % du PIB (intérêts
  versés à l'étranger) ; programmes quasi inchangés (Mélenchon 2046 dette +10,8 → +13,1).
