# A3 — Traçabilité des flux des mesures Le Pen et Philippe (audit contradicteur, D8, configuration pE8)

13 décembre 2026. **Lecture du code et de résultats déjà calculés, aucune simulation lancée.** Les données viennent de
trois sources : les traductions en cache `/tmp/trads.pkl` (écarts, `comportements`, `mesure_menages`, `curseurs`), les
trajectoires pE8 `labo/fiches/D8/resultats/d8_traj_pE8.pkl` (R2, effort de la référence imposé) et les comptes de base
2022 (Eurostat, via `m8_modele.comptes_menages_apu`, et compte des sociétés `m21_societes.donnees`, en lecture seule).
Script : `a3_bilan.py` → `a3_bilan_le_pen_philippe.csv`. Propositions de registre : `a3_registre_propositions.yaml`.

Méthode (identique à A1) : on mesure l'écart du résidu (somme des capacités de financement − solde extérieur, S12
compris) à la référence, en points de PIB. Une grandeur indexée sur le PIB nominal garde une part constante et ne
contribue pas. Ne contribuent que les flux inscrits chez un seul secteur et les postes dont le coefficient diffère
entre le payeur et le bénéficiaire. Base B = 2022, montants des mesures en € de 2025 (calage, part constante du PIB) ou
de 2024 (`mesure_menages`).

Chaîne exécutée : `m27_corpus` → `traduire_capture` (V3 : P03 remplacé par le paquet M29, écarts fusionnés) →
`executer.construire` → `m25._ecarts` → `appliquer_ecarts` (+ `flux_routage`) → `m8` (`_rdb`, `_finances`, bloc `ext`)
et `m21.compte`.

## 1. Tableau mesure par mesure

Légende : ✔ flux inscrit chez le payeur et chez le bénéficiaire ; ✘ inscrit d'un seul côté ; ≈ inscrit des deux côtés
mais avec des coefficients différents. Les chiffres sont des écarts de résidu en points de PIB, avec le signe du résidu.

### Le Pen (7 curseurs traduits + paquet M29 pour P03)

| Mesure | Variables modifiées | Payeur → bénéficiaire (code) | Deux côtés ? | Effet sur le résidu |
|---|---|---|---|---|
| P04 contribution à l'UE −9 Md€ (`recette_ciblee`, assiette « ue », érosion 0) | `calage["recettes"]` +0,301 pt | APU gagnent ; le reste du monde ne perd rien (`rev_prim` inchangé) | ✘ | **+0,30, constant** |
| P05 « réorganisation de l'État » −20,7 Md€ (`autres_depenses` → `depense_fonction`) | `conso_publique` ×0,972 | APU → production (p3) et emploi non marchand (d1p ↔ d1 des ménages) | ✔ (≈ valorisation p3 au prix conso) | ≈ 0 ; **traduit par −222 000 emplois non marchands dès 2027** (9 434 → 9 212 milliers) |
| P08 âge légal 62 ans | `ajust_prestations` (+4,2 → +16,4 Md€), population active, `emploi_additionnel` (−210 → −513 milliers) | pensions APU → ménages ✔ ; salaires des seniors : routés vers l'EBE (pE7) | ✔ (routé) ; reste 2,1 % (G5) | ≈ 0 ; alimente G1 (l'EBE de S11 augmente, donc les dividendes) |
| P10 TVA énergie −10 Md€ (taux normal −1,22 pt, répercussion 0,5) | `niveaux.impots_produits` −2,13 % ; `prix_conso` −0,28 % (0,6 la première année) ; `mesure_menages.profits` +5 Md€ (2024) | APU −10 ; ménages : coin fiscal sur c_nom (≈ 4,4 Md€) ; S11 +5 (non imposé) | ≈ (le coin ne vaut pas rp × 10 ; profil 0,6 non appliqué aux profits) | **−0,11 (2027), puis −0,06** |
| P11, P12, P13 (+6,8 Md€) | `mesure_menages.prestations` | APU → ménages (D62 des deux côtés) | ✔ | 0 (P11, une exonération d'IR, est enregistrée en D62 et non en D5 : interprétation) |
| P03 immigration (M29 : entrées −50 % famille et asile, départs, prestations hors UE avec part protégée 0,6, AME) | composante « migrations » de la population active, chômage structurel, productivité, `conso_publique`, `ajust_prestations` | APU ↔ ménages et production | ✔ | 0 direct |
| P01, P02, P06, P07, P09, P14, P15, P16 | non traduites (enveloppes, régime, composantes de P05, montants absents) | — | — | — |

### Philippe (7 curseurs)

| Mesure | Variables modifiées | Payeur → bénéficiaire (code) | Deux côtés ? | Effet sur le résidu |
|---|---|---|---|---|
| H06 37 heures (`temps_travail`, couverture 0,5) | `choc_salaire` +2,86 % (sur 2 ans), productivité +2 %, **`calage["recettes"]` −16,77 Md€ dès 2027** (= 2,86 % × D61 des ménages de 2025) | APU renoncent aux cotisations ; les ménages paient toujours D61 sur la masse relevée (`_rdb` : `mb.d61 × masse`) | ✘ | **−0,56, constant dès 2027** |
| H11a impôts de production −25 Md€ (dès 2028) | calage −25 + 1,875 (IS sur la part conservée) ; `mesure_menages.profits` +7,5 Md€ ; `marges_branche` −0,524 % (répercussion 0,5) ; `ancre_salaire` +0,33 % (λ = 0,2) | APU −23,1 ; S11 +7,5 (non imposé). La répercussion (prix −12,5, salaires +5) passe par l'EBE du modèle (VA − salaires), qui ne contient pas l'impôt. S11 ne reçoit donc jamais les 25 Md€ et ne paie pas l'IS inscrit au calage | ✘ (17,5 Md€ + 1,9 Md€ d'IS sans payeur) | **−0,52 dès 2028** |
| H11b cotisations employeurs +25 Md€ | `taux_cotisations` ×1,0426 (deux côtés) ; `choc_salaire` +2,2 % ; `coin_socio_fiscal` +0,022 | S11 (coût salarial) → ménages (D1) → APU (D61) | ≈ : les ménages paient 1,173 fois ce que reçoivent les APU (G2) | inclus dans G2 (≈ −0,13) ; 25 % de la hausse porte sur le D61 des agents publics (distribution) |
| H03 −250 000 postes (`emploi_public`, 56 k€ par agent, montée sur 5 ans) | `conso_publique` ×0,981 (14 Md€) | APU → production et emploi non marchand | ✔ | 0 ; **seulement −120 000 emplois non marchands en 2030 et −98 000 en 2046**, et environ la moitié de la coupe porte sur les achats (p3 hors rémunérations) |
| H05 65 ans, 45 annuités | `ajust_prestations` (−1,1 → −19,8 Md€, RSA compris), `emploi_additionnel` (+34 → +342 milliers) | ✔ ; salaires des seniors routés (pE7) | ✔ (2,1 % G5) | ≈ 0 |
| H08 RSA −30 % des effectifs | `ajust_prestations` −3,06 Md€ (sur 3 ans), participation, chômage structurel −0,28 pt | APU → ménages | ✔ | 0 |
| H12 investissement public +2 Md€ | `autres_investissements` ×1,0153, `autres_depenses_pib` +0,067 pt, `fbcf_apu_pib_supplement` | APU → production | ≈ (volume indexé à +1 %/an contre une part constante du PIB) | < 0,01 |

## 2. Postes génériques (même mécanisme pour tout programme, encore actifs dans pE8)

| Poste | Mécanisme (code) | Le Pen | Philippe |
|---|---|---|---|
| G1 dividendes | ménages +0,476 ΔD, reste du monde +0,469 ΔD, S11 ne paie que κ = 0,389 ΔD (`dividendes_s12` désactivé dans pE8) : +0,556 ΔD | +0,02 → **+0,25** | −0,01 → −0,08 |
| G2 D61 | ménages paient 519, APU reçoivent 442 (2022) : −0,173 × Δcotisations | ≈ 0 | **−0,17 (2028) → −0,12** |
| G3 D62 | ménages reçoivent 566, APU versent 510 : +0,110 × Δprestations de base | +0,02 → +0,10 | −0,01 → −0,05 |
| G4 D5 | les ménages paient l'impôt (taux 0,112) sur `ajust_prestations`, les prestations des mesures et l'ARE ; l'assiette APU (`_finances` l. 1776) les exclut ; progressivité de l'IR côté APU seulement | −0,05 → +0,01 | −0,04 → +0,02 |
| G5 EBE | EBE de S11 = 0,979 × EBE marchand : 2,1 % des variations ne sont attribués à personne | −0,03 | +0,02 |
| G6 intérêts | les ménages reçoivent 0,17 × l'écart de charge d'intérêts de t − 1, les APU paient celui de t | 0 → −0,02 | ≈ 0 |

Postes vérifiés et nuls : ARE (même fonction des deux côtés), `rev_pen_prive` (S12 et reste du monde symétriques),
parts des intérêts (0,55 + 0,28 + 0,17 = 1), rémunérations publiques (sp = d1pay/d1 des deux côtés). Postes négligeables :
écart de taux de D5 (0,1144 contre 0,1124 : < 0,005) ; instrument « impôts sur les produits » de R2 (répercussion de 90 %,
10 % non attribués, non nul en référence mais seulement de second ordre en écart) ; dénominateur gonflé par
`_facteur_va_seniors` (VA des seniors sans demande ni revenu : < 0,005 sur le résidu, mais +1,1 % de PIB pour Philippe
en 2046, voir § 5).

## 3. Bilan chiffré (écart à la référence R2, pE8, points de PIB)

| Le Pen | 2027 | 2028 | 2030 | 2033 | 2036 | 2040 | 2046 |
|---|---|---|---|---|---|---|---|
| P04 UE | 0,30 | 0,30 | 0,30 | 0,30 | 0,30 | 0,30 | 0,30 |
| P10 TVA | −0,11 | −0,06 | −0,06 | −0,06 | −0,06 | −0,06 | −0,06 |
| G1 à G6 | −0,02 | 0,07 | 0,18 | 0,23 | 0,26 | 0,29 | 0,31 |
| **somme identifiée** | 0,18 | 0,32 | 0,42 | 0,48 | 0,51 | 0,53 | 0,56 |
| **observé** | 0,19 | 0,22 | 0,35 | 0,43 | 0,49 | 0,56 | 0,63 |
| non expliqué | +0,02 | −0,10 | −0,08 | −0,05 | −0,02 | +0,02 | +0,07 |

| Philippe | 2027 | 2028 | 2030 | 2033 | 2036 | 2040 | 2046 |
|---|---|---|---|---|---|---|---|
| H06 exonération | −0,56 | −0,56 | −0,56 | −0,56 | −0,56 | −0,56 | −0,56 |
| H11a impôts de production | 0 | −0,52 | −0,52 | −0,52 | −0,52 | −0,52 | −0,52 |
| G1 à G6 | −0,04 | −0,24 | −0,21 | −0,20 | −0,20 | −0,21 | −0,22 |
| **somme identifiée** | −0,60 | −1,32 | −1,29 | −1,28 | −1,28 | −1,28 | −1,30 |
| **observé** | −0,53 | −1,12 | −1,30 | −1,31 | −1,33 | −1,32 | −1,27 |
| non expliqué | +0,07 | +0,19 | −0,01 | −0,03 | −0,05 | −0,04 | +0,03 |

L'écart est expliqué à ± 0,1 point (± 0,2 en 2028 pour Philippe), sans paramètre ajusté. Le reste non expliqué est
transitoire. Candidats non chiffrés : écart de composition entre la masse salariale marchande des ménages (salaire
moyen × emploi) et le coût salarial des branches (Σ cn_b × n_b) au moment des chocs de salaire de 2028 (H06 + H11b) ;
dividendes de t calculés sur le profit de t − 1 ; valorisation de p3 au prix à la consommation.

**Tentatives d'invalidation.** (1) Si P04 n'était pas la cause principale du résidu Le Pen en 2027, la somme
identifiée sans P04 (−0,13) devrait coller au résidu observé : ce n'est pas le cas (+0,19 observé). (2) Si l'hypothèse
« H06 sans bénéficiaire » était fausse, le résidu de Philippe en 2027, année sans H11, serait proche de 0 : il vaut
−0,53, contre −0,56 − 0,04 prédits. (3) Contrôle du calage : la traduction contient −0,5607 pt en 2027 et −1,3338 pt à
partir de 2028. On retrouve exactement −16,77 − 25 + 1,875 = −39,9 Md€ / PIB 2025. Aucune de ces trois tentatives ne
réfute le diagnostic.

## 4. Corrections à la source proposées (ne rien modifier ici ; à faire par l'intégrateur)

1. **P04 (UE), +0,30.** Le payeur manquant est le reste du monde : la France verse 9 Md€ de moins au titre de la
   ressource RNB (D76). Il faut l'écrire dans `m25.flux_routage` : `out["ue_part_pib"]` (net_M€ / pib0 pour l'assiette
   « ue »), puis dans `m8` (bloc ext, après l'ajout `comptes_exterieurs` v2/v3) :
   `rev_prim += routage_part(ex, "ue_part_pib", t) * fp["pib_nominal"]`. Cela relève `solde_exterieur` et la PEN. Il
   n'y a pas d'effet de demande. Hypothèse discutable sur le fond : les ressources propres relèvent de la décision
   2020/2053 (unanimité). Une baisse unilatérale suppose un manquement, ou des retours (PAC) réduits en contrepartie,
   qui ne sont pas modélisés. Le corpus la classe pourtant « oui » (compatible).
2. **H06 (exonération), −0,56.** Le bénéficiaire manquant est le ménage salarié, qui ne paie plus le D61 sur les heures
   supplémentaires. Il faut l'écrire dans `flux_routage` : `out["exoneration_menages_part_pib"]` (lu dans
   `comportements["temps_travail_v11"]["exoneration_cotisations_M€"]`, de 2027 à 2047), et dans `m8._rdb` :
   `+ routage_part(ex, "exoneration_menages_part_pib", t) * pib_B * pib_nom` (même forme que `r_men`). Traduction à
   corriger en même temps (`executer.py`, branche `temps_travail`) : l'exonération doit suivre la montée des heures
   (n = 2 ans ; 2027 est surévalué de 8,4 Md€). Elle porte aussi sur le D61 des agents publics (base totale de 587 Md€).
3. **H11a et P15 (impôts de production), −0,52 ; même mécanisme que L06 de Mélenchon (+0,06).** Le bénéficiaire (ou
   payeur) manquant est S11, pour la totalité de la variation de D29, et non seulement pour la part non répercutée.
   Correction : passer la variation de l'impôt dans l'EBE du compte des sociétés (`m21.compte` : `ebe -= Δd29`, argument
   alimenté par `flux_routage["impots_production_part_pib"]`), et retirer la contribution de la mesure à
   `mesure_menages["profits"]` ainsi que le calage d'IS (`executer.py`, branche `impots_production`, l. 625 et l. 641).
   L'IS se calcule alors sur la bonne base : aujourd'hui, l'IS endogène baisse avec l'EBE du modèle (−17 Md€), alors que
   le profit avant impôt augmente de 7,5 Md€. Cela sous-évalue d'environ 6 Md€ l'IS des APU, une erreur sur le solde
   public sans effet sur le résidu.
4. **P10 (TVA), −0,06 à −0,11.** Il faut rendre la part de S11 égale à la recette perdue moins le coin effectivement
   rendu aux ménages, année par année (profil 0,6 compris). Dans `flux_routage`, il faut calculer
   `tva_profits = rec − c_nom × (1 − e^{−prix_conso})` à la place de `mm["profits"] = (1 − rp) × rec`. Une autre
   solution est de caler `prix_conso` sur `rp × rec / c_cp`.
5. **G1 (dividendes), jusqu'à +0,25 pour Le Pen.** L'option `dividendes_s12` existe déjà (L2-D8c, active dans pF3). Il
   faut l'activer dans toute configuration utilisée pour publier : la part non payée par S11 (0,556 ΔD) est à la charge
   de S12.
6. **G2/G3 (D61, D62).** Les écarts 519/442 et 566/510 correspondent aux cotisations et prestations des régimes
   privés et d'employeurs (S12 assureurs et institutions de prévoyance, D612 imputées aux employeurs). Il faut ajouter
   à `capacite_s12_interets` (ou à un nouveau poste S12) les termes `(1 − ab.d61rec/mb.d61) × Δd61_ménages` et
   `−(mb.d62/ab.d62pay − 1) × Δprestations de base`, en écart à leur part du PIB de base.
7. **G4 (D5).** Dans `m8._finances` l. 1776, l'assiette APU doit reprendre celle de `_rdb`, ajustements de prestations
   compris (ajust + prestations des mesures + ARE).

Effet attendu des corrections 1 à 4 : Le Pen 2046 ≈ +0,63 − 0,30 + 0,06 ≈ +0,39, puis ≈ +0,05 avec 5 et 6 ;
Philippe ≈ −1,27 + 0,56 + 0,52 ≈ −0,19, puis ≈ +0,0 avec 5 et 6. **Prédiction falsifiable.**

## 5. Observations hors résidu (traduction et interprétation)

- **L'emploi public n'est pas traduit en emplois.** H03 (−250 000 postes) devient une baisse de 14 Md€ du volume de G,
  répartie au prorata entre les rémunérations et les achats (49 % d'achats). Elle se traduit par −120 000 emplois non
  marchands en 2030 et −98 000 en 2046. À l'inverse, P05 (Le Pen : centralisation de la TVA, transferts aux
  collectivités, en grande partie des flux internes aux APU) coûte −222 000 emplois non marchands dès 2027. Le
  traitement est asymétrique et sans rapport avec les annonces : la traduction devrait agir sur `n_nm`/`d1p` pour
  `emploi_public`.
- **H11b.** `taux_cotisations` s'applique à toute la masse salariale, y compris publique : environ 6 Md€ de la hausse
  « aides aux entreprises supprimées » sont payés par le D61 des agents publics. Le total est juste, mais la
  répartition est fausse.
- **VA des seniors.** `va_seniors` = 1,0 et `retention_seniors` sont actifs dans pE8. Les +342 000 seniors de Philippe
  ajoutent environ 1,1 % de PIB en 2046, sans demande ni revenu en contrepartie (V2-04). Une partie du gain de PIB
  publié pour Philippe (+2,6 % en volume en 2046) est donc une production vendue à personne. Pour Le Pen, c'est
  l'inverse (−2 %).
- `mesure_profits` (TVA : 5 Md€ ; impôts de production : 7,5 Md€) n'est soumis à aucun IS dans `m21.compte`.
