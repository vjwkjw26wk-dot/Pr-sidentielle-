# Proposition du chantier P — configuration p11 (pensions M9 corrigées)

Fichiers concernés (non attribués au chantier P) : `src/m23_regimes.py`, `src/m8_reference.py`.

## 1. Clé du cache de la référence (indispensable avant toute activation)

`m8_reference.compte_reference` n'inclut dans `spec_txt` que `PART_REGIMES_POINTS`. Une configuration qui active les
nouvelles options de M9 réutiliserait sinon la référence calibrée de p10 (pensions fausses, sans erreur visible).
Patch proposé, après la ligne `spec_txt += f"|points={_R9.PART_REGIMES_POINTS}"` :

```python
    opts_p = {k: getattr(_R9, k) for k in ("PRIX_OBSERVES_REFERENCE", "LIQUIDATION_AOD_INTEGRALE", "LISSAGE_GENERATION",
                                            "ANNEE_DEBUT_POINTS", "PHASE_25_ANS", "REGLES_AGIRC_ARRCO_COR")
              if getattr(_R9, k, None) not in (False, None)}
    if opts_p:                                           # chantier P (L1-09) : options désactivées par défaut
        spec_txt += "|pensions_P=" + _json.dumps(opts_p, sort_keys=True)
```

Sans option active, la clé (donc les références p4 à p10) est inchangée.

## 2. Configuration p11 = p10 + corrections P1 à P6a

Dans `CONFIGURATIONS` :

```python
"p11": lambda: (CONFIGURATIONS["p10"](), setattr(R9, "PRIX_OBSERVES_REFERENCE", True),
                setattr(R9, "LIQUIDATION_AOD_INTEGRALE", True), setattr(R9, "LISSAGE_GENERATION", True),
                setattr(R9, "ANNEE_DEBUT_POINTS", 1996), setattr(R9, "PHASE_25_ANS", True),
                setattr(R9, "REGLES_AGIRC_ARRCO_COR", "observe")),
```

et, dans `Environnement.charger`, remettre ces six options à leur défaut avant `CONFIGURATIONS[conf]()` (comme
`PART_REGIMES_POINTS`), puis ajouter "p11" à la liste des configurations v2. P6b (convention du COR après 2027) reste une
variante d'hypothèse, pas une correction.

Effet attendu (calcul sans recalibrage, labo/fiches/P/resultats/p_decomposition.md) : dette 2036 de p10 R0 à taux
exogènes 163,8 → 162,2 % ; le recalibrage complet (≈ 4 min) peut modifier légèrement ce chiffre.
