# 31 — Ouverture du laboratoire et chantier migrations (rapports v2.0 et v2.1, 29 novembre 2026)

Code : branche `labo` du dépôt GitHub (commit 0d98bf3). **Référence : v1.2** (branche `audit-v1.2` fusionnée dans `labo`). Compatibilité vérifiée : environnement identique ; campagnes v1.2 et v1.0 reproduites exactement dans le même code (`labo/banc/banc.py --version v12|v10`) ; tests v1.1, v1.2 et M29 : 27/27 ; scénarios migratoires identiques sous les deux versions. La v1.2 ne modifie que la traduction des programmes (LFI, Horizons) ; le RN est inchangé.

## Laboratoire
- 4 agents (`.claude/agents/`) : Veille, Contradicteur (audit + red team), Confrontation (empirique + benchmark), Ingénieur. Intégration réservée à la session principale (critères `labo/REGLES.md`).
- Registre des lacunes (`labo/registre_lacunes.yaml`), sources notées A-D, banc d'essai (`labo/banc/`), 19 cibles externes (`labo/confrontation/cibles.yaml`).

## Découvertes sur le modèle central (valables en v1.0 et v1.2, moteur identique)
- **MAC-03** : chocs de population active absorbés lentement (76 % à 18 ans) ; PIB ≈ 10× plus rapide que Mésange à 1 an.
- **MAC-04** : baisses de cotisations sans effet durable (multiplicateur 0,10 à 19 ans contre 1,73 à long terme dans Mésange).

## Migrations (M29 v0.2)
- Cohortes d'écart par motif, sexe, âge, durée ; calage de l'emploi sur le recensement 2022 (écart 5,0 → 1,5 pt) ; red team : 18 faiblesses, 13 corrigées.
- Résultats (2046, solde +70 000 au lieu de +150 000/an) : PIB −1,6 % (−2,3 % en absorption complète) ; PIB/hab +1,0 % (+0,3 %) ; solde +0,4 pt dans le modèle bouclé mais ≈ 0 en absorption complète.
- Paquet de type RN (traduction hypothétique) : dépenses directes évitées 5,6 Md€ (2031) et 12,2 Md€ (2046), contre 15 à 29 Md€ annoncés ; solde +0,13 pt de PIB en absorption complète. La mesure P03 était probablement surestimée dans les rapports antérieurs.
- M29 conservé en variante (non intégré) tant que MAC-03 n'est pas corrigée.

## Suite
MAC-03 et MAC-04 (priorité 1) ; retraites (RET-01, RET-02) ; cycle hebdomadaire autonome écrit, à activer avec l'accord de Jean.
