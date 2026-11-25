# Version 1.1 (audit scientifique, 25 novembre 2026)

Branche `audit-v1.1`, issue du commit gelé `8a0baf4` (v1.0). Configuration, environnements et régime inchangés (voir
`GEL.md`). Changements : traductions corrigées (`simulateur/executer.py`, dictionnaire `AUDIT`, réversible), canal
`recette_ciblee` (`src/m27_corpus.py`, `src/m25_programmes.py`), campagne `phase8/campagne_v11.py`, tests
`tests/test_audit_v11.py` (9 tests, tous passés), rapport `rapport_v11/` (figures, données, tableaux, PDF dans
`rapport_v11/livrables/`).

Reproduction : `python3 phase8/campagne_v11.py <candidat>` puis `python3 rapport_v11/generer.py` et
`python3 rapport_v11/assembler.py rapport audit guide`. La campagne reproduit exactement la v1.0 (A_v10, B_v10).
