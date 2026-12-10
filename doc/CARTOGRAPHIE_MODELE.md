# Cartographie du modèle Présidentielle (branche `lot0`, 10 décembre 2026)

Mise à jour à chaque intégration. Dépendances d'import relevées automatiquement (analyse syntaxique de `src/`), flux
économiques décrits à la main. Les modules en *italique* sont en construction dans les chantiers parallèles.

## 1. Vue d'ensemble : les quatre étages

```
 DONNÉES OUVERTES (Insee, Eurostat, EU KLEMS, BCE, DREES/COR, OpenFisca, RP 2022, EEC)
        │  telechargement.py (registre, empreintes SHA-256)
        ▼
 ┌─────────────── ÉTAGE 1 : SOCLE STRUCTUREL ─────────────────────────────────────────────┐
 │ M1 démographie ── M29 migrations ── M30 population active ── M31 chômage structurel    │
 │ M5 tableaux entrées-sorties (A64)   M7 séries + équations estimées   M3 cadre comptable │
 │ M9 retraites (activité seniors, pensions)   M36 compétences (RP 2022)   M17 dette       │
 └────────────────────────────────────────────────────────────────────────────────────────┘
        ▼
 ┌─────────────── ÉTAGE 2 : CŒUR MACRO-SECTORIEL BOUCLÉ (M8, annuel) ─────────────────────┐
 │ prix (M18) ⇄ salaires (M19, WS) ⇄ demande (conso, FBCF 25 branches, export, import)     │
 │ ⇄ production Leontief ⇄ emploi ⇄ revenus des ménages ⇄ comptes APU (M17) ⇄ sociétés    │
 │ (M21) ; offre : potentiel Cobb-Douglas/CES, fermeture Z par l'écart de production       │
 │ M8_reference : compte « à politique inchangée » (calage, vieillissement, OAT lot1)      │
 └────────────────────────────────────────────────────────────────────────────────────────┘
        ▼
 ┌─────────────── ÉTAGE 3 : ENVIRONNEMENT, RÉGIMES, PROGRAMMES ───────────────────────────┐
 │ M23 environnements (p4…p8, *p9*) et régimes budgétaires (R0, R2, RD règle d'or D)       │
 │ M24 politique monétaire (règle BCE, prime souveraine à seuil estimé) M11/M26 Europe     │
 │ M25 programmes → M27 corpus des candidats → simulateur/ (catalogue, executer, programmes)│
 │ M12 incertitude (Monte-Carlo), M13/M14 comportements et hétérogénéité, M22 validation   │
 └────────────────────────────────────────────────────────────────────────────────────────┘
        ▼
 ┌─────────────── ÉTAGE 4 : MICRO ET DISTRIBUTION ───────────────────────────────────────┐
 │ M4 population + OpenFisca + prestations ── M10 couplage micro-macro ── M15 offre de     │
 │ travail ── M16 distribution dynamique ── M28 cas types                                  │
 │ Moteur dynamique : M32 population → M33 trajectoires → M35 carrières → M34 moteur       │
 └────────────────────────────────────────────────────────────────────────────────────────┘
 Satellites en construction : *M37 métiers/tensions (chantier C)*, *M38-M39 énergie-industrie (chantier D)*
```

## 2. Dépendances d'import entre modules (relevé automatique)

| Module | Importe |
|---|---|
| m8_modele | m5, m7_equations, m7_series, m14, m17, m18, m19, m21 |
| m8_reference | m7_equations, m8_modele, m9, m29, m30 |
| m9_retraites | m7_series, m8_modele |
| m17_dette | — |
| m18_prix / m19_salaires | m7_equations, m7_series (+ m8 pour m18) |
| m21_societes | m7_series, m17 |
| m23_regimes | m7_equations, m8_modele, m8_reference, m17, m24, m31 |
| m24_monetaire | m8_modele, m11, m17, m23 (import circulaire différé) |
| m25_programmes | m14, m23, m30 |
| m26 / m27 | m23, m24 / m26 |
| m29_migrations | m8_modele, m9, m23, m30 |
| m30_population_active | m9, m29 (circulaire différé avec m29) |
| m32 → m33 → m35 → m34 | m10, m29, m30, m31, m9, m4_*, m14 |
| m10_couplage | m4_population, m4_prestations |
| m36_competences | — (lit RP 2022 et EU KLEMS directement) |

Points d'attention : deux cycles d'import (m23 ↔ m24, m29 ↔ m30) résolus par imports différés ; M36 n'est pas encore
branché au cœur (sa transmission passe par `pi` productivité, dépend de L2-02, chantier A).

## 3. Le cœur M8 : enchaînement d'une année et variables clés

Résolution par point fixe amorti (60 itérations max., amorti 0,5), 25 branches marchandes + non marchand.

| Étape | Équation (forme) | Variables d'état / sorties | Statut |
|---|---|---|---|
| 1. Prix VA | marge sur coût salarial unitaire, correction d'erreur par branche (M18) | `pva[b]` | [E] 1996-2019 |
| Prix production | modèle de prix entrées-sorties A64, prix d'import par produit | `pp`, `pm` | [D] TES + [H] |
| 2. Salaires | courbe WS : Δln w = f(Δln p_c ou p_va, productivité, part salariale, u − u*) ; p8 : cible en prix à la consommation, `PHILLIPS_W4 = −0,0025` | `w`, `beta_ws` | [E]/[L] |
| 3. Consommation | ECM sur revenu disponible réel (M8 `_rdb`) | `conso` | [E] ; revenu permanent : lacune A |
| Investissement | accélérateur sur production effective + coût d'usage (IS), panel 25 branches | `fbcf[b]`, `k[b]` | [E] ; ancrage potentiel : lacune L2-02 |
| Exportations | demande mondiale × compétitivité-prix | `x` | [E] |
| 4. Importations | équation agrégée, parts par produit du TES × facteur commun ; `parts_importees` (réindustrialisation) | `m`, `phi` | [E] + [H] |
| 5. Production | Leontief `(I − A)⁻¹ × demande intérieure servie` | `q[b]`, `va[b]` | [D] |
| Emploi | demande de travail ECM (tendance productivité ou CES heures), cible avec capital | `n[b]`, `n_nm`, `u` | [E] |
| Offre | ln Y* = ln A + α ln K + (1−α) ln N* + Σπ ; fermeture `Z` de ρ = 0,2, θ = 0,75 | `ly_pot`, `ecart` | [E]/[H] |
| 6. Ménages | masse salariale + EI + patrimoine + prestations − cotisations − impôts | `rdb` | [D] taux apparents |
| APU | recettes à taux apparents, dépenses, pensions (M9), intérêts par cohortes (M17), dette | `solde`, `dette`, `interets` | [D] + [H] |
| Sociétés | EBE, IS, dividendes, financement (M21) | `profits` | [E]/[D] |

Options de spécification : `M8.SPEC` (v08 → v09 → phase4 → v2), commutées par `m23.configuration_active` et restaurées
après chaque simulation.

## 4. Flux entre modules (variables échangées)

| De → vers | Variables | Fréquence / moment |
|---|---|---|
| M1/M29 → M30 | population par âge, sexe, motif migratoire | une fois par environnement |
| M30 → M8 | population active, `u*` (M31) | exogène annuelle |
| M9 → M8 | taux d'activité des seniors, masse des pensions (`fp_pensions_ajust`) | exogène annuelle |
| M8_reference → M23 | trajectoire de référence (`compte_reference_*.pkl`), TRAJECTOIRE_OAT, besoins liés à l'âge | calage (mis en cache) |
| M23 → M8 | environnement (SPEC, σ, Phillips), chocs, mesures (`Exogenes`) | par simulation |
| M24 ⇄ M8/M17 | taux directeur, prime souveraine (dette t−1), taux OAT → coût de la dette par cohorte | à chaque année |
| M23 RegleBudgetaire ⇄ M8 | effort budgétaire (instruments) ← solde, écart de production, dette (t−1) | à chaque année |
| M8 → M10/M16 | salaires, emploi, prix, prestations → distribution par décile | après simulation |
| M10/M4 → M8 | coûts des mesures fiscales et sociales (OpenFisca) | avant simulation |
| M32-M35 ⇄ M8 | trajectoires individuelles ↔ agrégats d'emploi et de salaires | moteur dynamique |
| M36 → M8 (à brancher) | indice de qualité du travail → `pi` (productivité) | *chantier A/C* |
| *M38-M39 → M8* | prix d'import énergie, parts importées, FBCF, coûts intermédiaires | *chantier D* |
| simulateur/ → M23/M25 | programme (liste de mesures) → environnement + régime → indicateurs | interface |

## 5. Configurations de référence

| Code | Contenu | Usage |
|---|---|---|
| p4 | v1.2 | historique (non-régression) |
| p5 | v4.0 | référence reproduite (rapport v4.0) |
| p6 | p5 + trajectoire OAT lot1 | lot 1 |
| p7 | p6 + vieillissement dans la référence | lot 1 |
| p8 | p7 + cible salariale en prix à la consommation (W4) | **configuration de travail** (avec `regime_lot1("R2")`) |
| p9 | p8 + absorption des chocs d'offre (L2-02) | lot 2 |
| p10 | p9 + OAT/Euribor observés, λ M17 estimé, régimes en points (M9) | **configuration de travail proposée** |

## 6. Tests par niveau (voir `tests/niveaux.py`)

| Niveau | Fichiers |
|---|---|
| 1 unitaires | `test_m14_identites`, `test_lot0` (déterminisme, isolation), `test_*_unitaire` des chantiers |
| 2 intégration | `test_refonte_v2`, `test_phase5`, `test_lot52`, `test_lot53`, `test_dynamique` |
| 3 cohérence macro | `test_E_coherence` (chantier E), `validation_M8`, `validation_additivite` |
| 4 non-régression | `test_non_regression_programmes` (lent), `labo/reference/non_regression.py` |
| 5 sensibilité | `simulateur/sensibilite.py`, `labo/fiches/L2/v402_sensibilites` |
| 6 chocs simples | `labo/banc/banc.py` (profils Mésange), `test_A_absorption` (chantier A) |
