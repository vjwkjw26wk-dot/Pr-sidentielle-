# Journal de l'intégrateur

## 2026-11-29 — ouverture du laboratoire

- **Référence provisoire : v1.0** (gel `8a0baf4`, branche `phase43`). Les versions 1.1 et 1.2 sont absentes du dépôt
  (bundles remis hors dépôt) → V12-01, bloquée en attente des fichiers. L'étiquette `v1.0-gel-2026-11-25` n'a pas pu
  être poussée (refus du proxy git) ; la branche `phase43` fait foi.
- Données re-téléchargées : 121 fichiers, empreintes identiques au gel. Environnements p4 reconstruits (≈ 51 min chacun).
- Dispositif : 4 agents (`.claude/agents/`), règles (`REGLES.md`), registre, banc d'essai, cibles externes.
- Premier cycle (module M29 migrations) :
  - Confrontation : 19 cibles chiffrées + 5 non trouvées (`confrontation/cibles.yaml`).
  - Contradicteur : 18 faiblesses (IMM-RT-01 à 18), 7 erreurs démontrées ; 13 corrigées en v0.2 (statut `teste`).
  - Calage de l'emploi sur le recensement 2022 : écart absolu moyen 5,0 → 1,5 point.
- **Découverte : MAC-03** (absorption lente et incomplète des chocs d'offre de travail dans M8 ; PIB environ dix fois
  plus rapide que Mésange, 76 % d'absorption à 18 ans). Priorité 1. Conséquence : résultats migratoires publiés avec la
  borne « absorption complète ».
- **Décision** : M29 v0.2 **gardé en variante** (non intégré à la référence) tant que MAC-03 n'est pas corrigée ; les
  scénarios sont publiés dans le rapport v2.0 comme résultats d'étude, pas comme recalcul des programmes.
- Rapport PDF v2.0 (`rapport_v20/livrables/`).

## 2026-11-29 (13 h) — passage de la référence à la v1.2

- Jean a poussé `audit-v1.1` et `audit-v1.2`. Fusion sans conflit dans `labo` : la v1.2 ne touche que la traduction des
  programmes (`executer.py`, `m25`, `m27`, nouveau `m28`) ; moteur M8, environnements et M9 inchangés.
- Vérifications : environnement identique (`f6b5511669ee`) ; campagne v1.2 reproduite exactement ; v1.0 reproduite
  exactement dans le code v1.2 (`banc.py --version v10`, 0 alerte contre le banc du gel) ; tests v1.1, v1.2 et M29 :
  27/27 ; scénarios migratoires identiques sous v1.0 et v1.2 (écart max 6e-14).
- **Décision** : référence = v1.2 ; V12-01 intégrée. MAC-03 et MAC-04 inchangées (moteur identique).
- Rapport v2.1 (remplace la v2.0, conservée).

## Cycles autonomes

*(rempli par la tâche planifiée hebdomadaire)*
