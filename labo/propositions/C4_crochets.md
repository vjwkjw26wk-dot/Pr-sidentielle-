# C4 — crochets manquants dans `m8_modele.py` (proposition au directeur technique, 11 déc. 2026)

Chantier C4 (effets de richesse et transmission des taux, `src/m42_finance.py`). Aucun fichier du cœur n'a été modifié.

## 1. Crochet `dIm` (investissement en logement des ménages) — prioritaire

**Constat.** L'équation de logement de M8 (`m8_modele.py`, ≈ l. 1268) ne dépend que du revenu réel :
`dIm = const + c_log + 0,dlrdb·Δln RDBr + λ (ln Imen − ln RDBr)₋₁ + calage`. Aucun taux n'y figure. Or l'investissement
en logement est, dans Mésange et FR-BDF, le premier canal de transmission d'une hausse des taux à l'activité. Sans
lui, le multiplicateur d'un choc Euribor +1 pt reste ≈ −0,1 % de PIB à 2-4 ans (rapport C4, §4), sous la fourchette
−0,2 / −0,5 %.

**Patch proposé** (désactivé par défaut : `_crochet` ne fait rien si `SPEC["mecanismes"]` est vide ; la trajectoire de
p4-p13 ne change pas d'un bit) :

```python
                dIm = (rl["const"] + c_log + rl["dlrdb"] * np.log(rdbr / rdbr1)
                       + ecm("log", rl["ecart_1"] * (np.log(A["Imen"][t - 1]) - np.log(rdbr1))) + _cal(ex, "logement", t))
                if SPEC["mecanismes"]:                                   # consolidation C (C4) : taux réel
                    dIm = _crochet("dIm", dIm, locals())
                Imen = A["Imen"][t - 1] * np.exp(dIm)
```

et ajouter `dIm` à la liste des crochets de la docstring de `m42_finance` / `m8_modele` (commentaire au-dessus de
`MECANISMES`). Aucune autre modification : `_NOMS_REPRISE` contient déjà `dIm`.

**Implémentation côté C4 : déjà prête.** `m42_finance.CROCHETS["dIm"]` (fonction `_dIm`) est enregistré : dès que le
crochet existera, pC4 et pC5 l'utiliseront. Forme : écart de niveau x_t de l'investissement en logement à la référence,
cible −ε_I/100 × (taux réel des crédits à l'habitat − référence), ajustement partiel γ_I = 0,5 ; ε_I = 3 % par point
[L, NV : ordre de grandeur des variantes de taux de Mésange et FR-BDF, à confirmer par estimation — données
disponibles : FBCF des ménages (comptes nationaux, M7), taux MIR habitat 2003-2025]. Effet attendu (calcul de bord,
non simulé) : choc Euribor +1 pt → taux réel habitat +0,5 pt à 3 ans → logement −1,5 % → PIB ≈ −0,08 % en impact
direct (logement ≈ 5,5 % du PIB), ≈ −0,1 % avec le multiplicateur du modèle.

**Après intégration** : relancer `python3 labo/fiches/C4/c4_chocs.py pC1 pC4 pZb1 pZ0` et
`python3 -m pytest -q tests/test_C4_finance.py`. Le test `test_choc_prix_immobiliers_neutre_si_pmc_nulle` reste valable
(le crochet `dIm` réagit au taux, pas au prix).

## 2. Crochet `taux_prives` (facultatif, voir `C4_taux.md`)

Les taux privés corrigés par C4 ne sont lus que par les crochets `lcu` et `dC`. Un crochet au point où M8 lit
`taux_prive_entreprises` pour le compte des sociétés (M21 : charges d'intérêts, si elles en dépendent) permettrait
d'appliquer la même transmission partout. Préférable : intégrer la ré-estimation dans `m24_monetaire.py` (proposition
`C4_taux.md`), ce qui rend ce crochet inutile.

## 3. Variables d'état de la référence

Le mode « ecart » de C4 retrouve les états de la référence par (année, chômage de la référence)
(`Exogenes.u_reference`, posé par `m23._simuler`). C'est robuste pour `m23.evaluer` et `c_commun.evaluer`, mais une
variante simulée sans la référence du même régime dans le même processus laisse les canaux C4 neutres (avertissement
imprimé). Proposition (facultative) : que `m23._simuler` pose aussi `ex.reference_trajectoire = ref_traj` (ou un
identifiant de la référence), pour une correspondance explicite.
