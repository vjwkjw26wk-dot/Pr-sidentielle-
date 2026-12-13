# Version courante du modèle : 1.2 (à utiliser à la place de la 1.0) — historique du 29 novembre 2026

> **Note du 13 décembre 2026** : ce document date du 29 novembre. La configuration de travail actuelle est **p8 / pG2**
> (branche `lot0`, voir `SUIVI.md` et `doc/BRANCHES_ET_VERSIONS.md`). La v1.2 reste la version témoin publiée.

**Décision de Jean, 29 novembre 2026 : toute nouvelle conversation de ce projet travaille avec la version 1.2 du
modèle, et non plus avec la version gelée 1.0 (commit `8a0baf4`, branche `phase43`).**

## Où la trouver

- Dépôt : `vjwkjw26wk-dot/Pr-sidentielle-`, branche **`audit-v1.2`** (commit `6c81551`), issue de `audit-v1.1`
  (`ddb8497`), elle-même issue de `phase43`. L'étiquette `v1.2` n'a pas pu être poussée (le serveur refuse les
  étiquettes) : utiliser la branche.
- Clonage : `git clone --depth 1 -b audit-v1.2 https://github.com/vjwkjw26wk-dot/pr-sidentielle-`
- Documentation des changements : `doc/29_audit_v11.md` (audit v1.1 et audit B du pôle public bancaire),
  `doc/30_audit_v12.md` (audit complémentaire v1.2).

## Ce qui change par rapport à la 1.0

- **v1.1** : investissement hors APU de LFI (additionnalité 25/50/100 %, mobilisation, encours, requalification),
  recettes ciblées à rendement incertain, fin des 35 h avec heures rémunérées ; drapeaux dans
  `simulateur/executer.py` (`AUDIT`).
- **v1.2** : SMIC segmenté par groupe de salaire (diffusion, emploi selon le coût relatif) ; barème IR à 14 tranches
  de LFI (trois barèmes hypothétiques, `m27_corpus.BAREMES_IR_14`) ; RSA d'Horizons par les effectifs avec retours à
  l'emploi (`rsa_effectifs`) ; variantes d'érosion des successions ; scénarios des 100 Md€ (fonctionnement,
  transferts, subventions, investissement public) ; cas types OpenFisca (`src/m28_cas_types.py`) ; ménage type
  (`phase9/menage.py`).
- Configuration de référence inchangée (P4, R2 figé, taux exogènes, corpus au 24/11/2026) : voir `GEL.md`.

## Reproduction

```
python3 phase9/bareme_ir.py central modere fort
python3 phase9/campagne_v12.py melenchon      # idem le_pen, philippe
python3 phase9/menage.py && python3 phase9/tableaux_v12.py
python3 -m pytest -q tests/test_audit_v11.py tests/test_v12.py     # 21 tests
python3 rapport_v12/generer.py && python3 rapport_v12/generer_v12.py
python3 rapport_v12/assembler.py rapport audit guide
```

Résultats : `phase9/resultats/` ; rapport : `rapport_v12/livrables/`. Pour retrouver le comportement de la v1.1 :
`AUDIT.update({"smic_v12": False, "rsa_effectifs": False})` et retirer la mesure L05 (`_legacy` dans
`phase9/campagne_v12.py`). Les versions 1.0 (`phase7`, `etude`) et 1.1 (`phase8`, `rapport_v11`) restent dans
le dépôt comme versions témoins.

## Point de vigilance hérité

Avec des taux exogènes, les programmes inflationnistes réduisent le ratio de dette par le PIB nominal même quand la
dette augmente en euros : présenter les écarts de dette en points de PIB **et** en euros courants.
