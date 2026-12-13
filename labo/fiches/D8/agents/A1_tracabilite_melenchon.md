# A1 — Traçabilité des flux des mesures Mélenchon (audit contradicteur, D8)

13 décembre 2026. **Lecture du code uniquement, aucune simulation lancée.** Les chiffres viennent de :
(i) la traduction déjà en cache `labo/fiches/V8/resultats/traductions_p5.pkl` (écarts, `comportements`,
`mesure_menages`, `hors_apu`) ; (ii) les trajectoires déjà calculées par D7 (`d7_trajectoires.pkl`, pE3, ρ 0,20) et le
résidu pE6 publié (`d7_comptes_pE6.csv`, R2) ; (iii) les comptes de base Eurostat et TES 2022 (lecture de données).
Scripts : `a1_decomposition.py`, `a1_bilan.py` (dans ce dossier) ; sorties `a1_decomposition_pE3.csv`,
`a1_bilan_melenchon.csv`.

Chaîne exécutée : `m27_corpus.mesures` → `m25_programmes.traduire` (catalogue + `MESURES_HORS_CURSEURS`) →
`executer.construire` (sur l'environnement historique) → `_ecarts` (ratio, différence, valeur, dictionnaire) →
`appliquer_ecarts` sur l'environnement cible → `m8_modele` (`_rdb`, `_finances`, bloc `ext`) et `m21_societes.compte`.
Base des comptes : B = 2022. Toute grandeur indexée sur le PIB nominal garde une part du PIB constante : elle ne
contribue pas à l'écart de résidu. Seuls comptent les flux enregistrés d'un seul côté et les postes dont les
coefficients diffèrent entre payeur et bénéficiaire.

## 1. Tableau mesure par mesure

Légende « deux côtés » : ✔ flux présent chez le payeur et chez le bénéficiaire ; ✘ un seul côté ; ≈ deux côtés mais avec
un coefficient différent. Points de PIB : écart de résidu, signe du résidu (APU + ménages + S11 + S12 − solde extérieur).

| Type (mesures) | Variables modifiées | Payeur → bénéficiaire (code) | Deux côtés ? | Effet sur le résidu |
|---|---|---|---|---|
| `pfu` (L01, 15 points) | `mesure_menages.impots` (net M13, montant statique de la campagne 1.0) | ménages → APU (d5 ménages et d5_men APU) | ✔ | 0 |
| `isf` (L02) | idem | ménages → APU | ✔ | 0 |
| `recette_ciblee` patrimoine (L03, 15 Md€) | `calage["recettes"]` (érosion 25 → 35 %) | personne → APU | ✘ | **+0,33 à +0,38** |
| `recette_ciblee` finance (L13 5, L15 1) | `calage["recettes"]` (érosion 30 %) | personne → APU | ✘ | **+0,14** |
| `recette_ciblee` fraude (L16 2) | `calage["recettes"]` (25 %, montée 3 ans) | personne → APU | ✘ | **+0,02 à +0,05** |
| `successions` (L04, +111 %) | `calage["recettes"]` (0,5 puis 1 × 15 Md€) | personne → APU | ✘ | **+0,25 (2027) puis +0,50** |
| `recette_ciblee` entreprises (L08, L09, L10, L14 : 16,4 Md€) | `calage["recettes"]` (13,94 Md€ nets) + `mesure_menages.profits` (−13,94 Md€) | S11 (`mesure_profits` dans B8G) → APU | ≈ : profits indexés base 2024, calage base 2025 (S11 paie 1,9 % de trop) | −0,01 |
| `impots_production` (L06, 3 Md€) | calage +3 Md€ ; profits −0,9 ; `marges_branche` (répercussion 50 %) ; ancre salaire (λ 0,2) ; calage −0,225 (IS) | S11 → APU, mais S11 ne paie que la part non répercutée alors que l'EBE du modèle (VA − salaires) encaisse la répercussion | ✘ partiel (2,1 Md€ non payés) | **+0,06** |
| `taux_is` (L07, +0,64 point) | `taux_is` (IS de S11 dans `compte`) **et** `mesure_menages.profits` −1,48 Md€ | S11 → APU par le taux ; S11 paie une seconde fois par `mesure_profits` | ✘ double compte | **−0,05** |
| `transferts_menages` (L11 −11, L21 +8, L23 +9,5) | `mesure_menages.prestations` | APU → ménages (d62 des deux comptes) | ✔ | 0 |
| `cotisations_employeurs` (L11, 11 Md€) | `taux_cotisations` ×1,0187 ; `coin_socio_fiscal` ; `choc_salaire` | ménages (D61 = 519 Md€ en base) → APU (D61 reçues = 442 Md€) | ≈ (15 % payés à personne) | −0,02 à −0,03 (compris en 6b) |
| `point_indice` (L20, +10 %) | `niveaux["salaire_public"]` | APU (d1p) → ménages (d1) ; PIB nominal non marchand | ✔ (cotisations sur la hausse omises des deux côtés) | 0 ; **chiffrage 2,2 × l'annonce** (10 % de toute la D1 publique, ≈ 37 Md€ en 2025, contre 17 Md€) |
| `depense_fonction` (L22, L26-L31 : 25,2 Md€) | `conso_publique` ×1,0347 | APU (p3 hors rémunérations + d1p par l'emploi non marchand) → production | ≈ (valorisation prix conso / prix de base) | non chiffré, faible |
| `smic` (L24, +15,03 %, voie `ws`) | `choc_salaire`, `smic_ws`, chômage structurel, **calage −9,92 Md€** (660 M€/point) | APU perd 9,9 Md€ ; ni les employeurs (allègements) ni les agents publics (masse publique) ne le reçoivent | ✘ | **−0,33** |
| `investissement_public` (L32, 10 Md€) | `autres_investissements` ×1,0764, `autres_depenses_pib` +0,334 pt, productivité, `fbcf_apu_pib_supplement` | APU → production | ✔ (demande en volume +1 %/an, dépense en part du PIB : écart < 0,03) | ≈ 0 |
| `investissement_hors_apu` (L33, 100 Md€, additionnalité 0,5, montée 3 ans dès 2028) | `autres_investissements` (ratio 1,4877 en 2030) | personne → production | ✘ | **+0,56 (2028), +1,13, +1,72 (2030), +1,86 (2046)** |
| — terme croisé L32 × L33 | ratio multiplicatif appliqué à une série déjà majorée de 7,64 % par L32 | personne | ✘ | **+0,13 à +0,14** |
| `age_legal` (L34, 62 ans immédiat) | `ajust_prestations` (+8,5 → +22,5 Md€), population active (−260 → −659 k), **`emploi_additionnel` (−144 → −365 k)** | pensions APU → ménages ✔ ; salaires des seniors sortis retirés de la masse des ménages (`_idx_masse`) sans baisse du coût salarial des branches (`n_br`) | ✘ (salaires) | **−0,25 (2027) → −0,64 (2046)** |
| `assurance_chomage` (L35, +7,5 %) | `ajust_prestations` +3 Md€ ; chômage structurel | APU → ménages | ✔ | 0 |
| `bareme_ir_complet` (L05) | `mesure_menages.impots` (barème central, statique phase 9) | ménages → APU | ✔ | 0 |

Non simulées : L12, L25, L36 (variante), L37, L38, L39. Aucune mesure Mélenchon n'est retirée par M26 (« conforme »).

## 2. Postes génériques révélés par le programme (même mécanisme pour tout programme)

| Poste | Mécanisme (code) | Effet Mélenchon (points) |
|---|---|---|
| 6a dividendes | ΔD distribués : ménages 0,476 ΔD + reste du monde 0,469 ΔD ; S11 n'en paie que κ = 0,389 ; part APU (0,055) et part S12 non enregistrées → fuite 0,556 ΔD | −0,15 à −0,25 |
| 6b D61 | ménages paient 519, APU reçoivent 442 (base 2022) : −0,174 × Δcotisations | −0,02 à −0,04 |
| 6c D62 | ménages reçoivent 566, APU versent 510 : +0,110 × Δprestations de base | −0,11 (2027) → +0,02 |
| 6d progressivité IR | `prog_ir` ajouté à d5_men (APU) seulement, absent de `_rdb` | +0,07 → 0 |
| 7 fermeture attribuée (pE6) | ménages paient c_z au prix d'acquisition (c_cp 2022 / C du TES au prix de base = 1,128) ; production servie au prix de base ; `d2` suit `A["C"]` qui exclut c_z : les impôts sur les produits de c_z ne sont perçus par personne | +0,09 (2028) → **+0,72 (2040)** |
| autres (non chiffrés) | `THETA_TRESORERIE × conserve` réduit la demande d'investissement sans réduire `fbcf_s11` (≈ −0,045) ; FBCF des branches → S11 au prorata 312/360 ; EBE S11 / EBE marchand 0,978 | quelques centièmes chacun |

Test de falsification du poste 7 (fait sur les références, sans mesure) : sur 2027-2046, Δrésidu(R2 − R0) contre ΔZ(R2
− R0) donne une pente de −0,127 (corrélation −0,99) ; pour RD, −0,104 (−0,97). La valeur prédite par le code est −0,128
× Z. Ce test est confondu avec les instruments de l'effort budgétaire (corrélés à Z). Il ne réfute donc pas le
mécanisme mais ne l'isole pas non plus.

## 3. Bilan chiffré (écart à la référence R2, points de PIB)

| | 2027 | 2028 | 2030 | 2033 | 2036 | 2040 | 2046 |
|---|---|---|---|---|---|---|---|
| 1 prélèvements sur le patrimoine (L03, L13, L15, L16, L04) | 0,78 | 1,04 | 1,04 | 1,02 | 1,02 | 1,02 | 1,02 |
| 2 hors APU (+ terme croisé L32) | 0 | 0,60 | 1,85 | 1,90 | 1,94 | 1,97 | 2,00 |
| 3 coût public du SMIC | −0,33 | −0,33 | −0,33 | −0,33 | −0,33 | −0,33 | −0,33 |
| 4 + 5 IS (double compte) et impôts de production | 0,01 | 0,01 | 0,01 | 0,01 | 0,01 | 0,01 | 0,01 |
| 6 fuites génériques (dividendes, D61, D62, prog. IR) | −0,21 | −0,29 | −0,26 | −0,26 | −0,25 | −0,21 | −0,18 |
| 7 impôts sur les produits de la fermeture | 0,00 | 0,09 | 0,28 | 0,55 | 0,69 | 0,72 | 0,67 |
| 8 L34 : salaires des seniors sortis | −0,25 | −0,30 | −0,48 | −0,56 | −0,61 | −0,63 | −0,64 |
| **somme identifiée** | 0,01 | 0,83 | 2,11 | 2,33 | 2,48 | 2,55 | 2,55 |
| **résidu observé pE6 (D7)** | 0,09 | 0,82 | 2,21 | 2,62 | 2,87 | 2,94 | 2,90 |
| non expliqué | +0,08 | −0,01 | +0,10 | +0,29 | +0,39 | +0,39 | +0,36 |

Approximations : le poste 2 est valorisé au déflateur du PIB de la variante (prix de l'investissement non disponible
dans les sorties). Le poste 8 utilise la rémunération marchande par tête de 2022 (1 004 Md€ / 20 881 k), indexée sur
le salaire simulé. Les postes 6 à 8 sont tirés de trajectoires pE3, et non pE6 : D7 indique des trajectoires réelles
quasi identiques entre les deux, mais l'effet de richesse m42 les écarte un peu. Incertitude globale ≈ ± 0,3 point.

## 4. Verdict sur le diagnostic de départ

- **(1) hors APU : confirmé, sous-estimé.** Le code ne comporte aucun payeur (`executer.py` l. 585 : demande seule ;
  aucune dépense APU, aucune FBCF de S11). L'ordre de grandeur est de 1,7-1,9 point dès 2030, et non 1,5 :
  l'indice multiplicatif croît de 1 %/an avec la référence et s'ajoute à la majoration de L32 (+7,6 %).
- **(2) recettes : confirmé.** `ajouter_recette_apu` et `recette_ciblee` (patrimoine, finance, fraude), ainsi que
  `successions`, n'ont pas de payeur : 0,78 point en 2027, puis 1,04 et 1,02. La somme des recettes extraite des
  trajectoires (recettes − composantes) reproduit exactement les flux de calage attendus : 1,011 en 2027, 1,269 en 2028.
- **Ce n'est pas toute l'histoire.** Il y a 2,8-3,0 points de flux positifs à un seul côté (patrimoine + hors APU),
  mais le résidu observé reste à 2,9 parce que trois flux négatifs les compensent en partie : SMIC −0,33, L34 −0,25 à
  −0,64 et dividendes −0,15 à −0,25. Le poste 7, positif et croissant (+0,7), est d'origine pE6, pas propre aux mesures.
- **Reste inexpliqué** : +0,1 à +0,4 point après 2030, dans la marge d'incertitude des postes 2, 7 et 8. Candidats
  non chiffrés : valorisation de G et de la VA non marchande (prix conso contre prix de base), répartition de la
  FBCF des branches vers S11, terme `THETA_TRESORERIE`.

## 5. Revue du correctif D8 en cours (diff non commité, `routage_flux`, pE7)

1. **Hors APU sous-routé.** `flux_routage` route `hors_apu_additionnel_Md€_2025` (volume constant), alors que la demande
   effective est `a × md × v_t/v_2025 × (1 + f_L32)`. Résidu restant après D8 : +0,06 (2028), +0,21 (2030), +0,33 (2036),
   **+0,49 (2046)**. Correction : router l'écart effectif de demande, soit Δ`autres_investissements` × (I_autres_B −
   I_men_B)/v_B × pi_idx, net de la part L32 déjà payée par les APU.
2. **Successions : niveau figé.** `suc["net_centrale_M€"]` est codé en dur. Avec les fourchettes (`niveau_m13` haute ou
   basse, `erosion_successions`), le calage utilise un autre net. Exemple : défavorable (0,5) → 10 Md€ au calage contre
   15 Md€ routés, soit −0,17 point. Il faut lire le niveau effectivement appliqué.
3. **Flux non traités par D8** : SMIC (−0,33), L34 (−0,25 à −0,64), double compte de l'IS (−0,05), impôts de
   production (+0,06), fuites génériques 6 et 7. **Prédiction falsifiable pour pE7** (pE6 moins les postes 1 et 2
   routés) : résidu ≈ −0,69 (2027), −0,76 (2028), −0,46 (2030), −0,03 (2033), +0,23 (2036), +0,35 (2040), +0,38 (2046).
   Il ne tiendra pas le critère de L2-D7c (± 0,3) sur 2027-2030 tant que le SMIC et L34 ne sont pas traités.
4. Interprétation : la taxe Zucman (L03, impôt courant sur le patrimoine, D59) est routée hors revenu disponible, alors
   que l'ISF (L02, même nature) réduit le RDB. Les deux traitements sont incohérents ; seules les successions (D91)
   relèvent correctement du compte de capital.

## 6. Autres observations

- `taux_is` : la contrepartie `mm["profits"]` date d'avant le compte des sociétés (M14). Avec `societes = "compte"`, l'IS
  est déjà prélevé par `tau_ratio` : le supplément est retiré deux fois des profits de S11 (1,48 Md€ de 2024).
- `impots_production` : avec l'EBE calculé comme VA − salaires, la taxe doit être retirée en totalité des profits de
  S11. Le prélèvement de (1 − R − λ) ne vaut que si la répercussion n'apparaît pas déjà dans l'EBE. Effet : +0,06 pour
  Mélenchon, et **≈ −0,6 point pour Philippe** (−25 Md€ × 0,7), à vérifier.
- `autres_depenses_pib` est transmis en « différence » alors que la référence n'a pas de valeur après 2025 :
  l'écart vaut alors le niveau complet (ratio0 + mesure). C'est juste tant que l'environnement cible n'a pas non plus
  de valeur après 2025. Un environnement qui en aurait compterait ratio0 deux fois (≈ 12,7 points de PIB) : fragilité,
  pas d'erreur constatée.
- `point_indice` : +10 % appliqués à toute la D1 des APU (370 Md€ en 2025, primes, contractuels et cotisations compris)
  coûtent ≈ 37 Md€, contre 17 Md€ annoncés (masse indiciaire nette ≈ 187 Md€, constante MASSE_POINT_INDICE non
  utilisée par M8). C'est une erreur de traduction, sans effet sur le résidu.

## 7. Tests de falsification proposés (à lancer quand les caches seront libres)

1. Programme Mélenchon sans L33, sans L24, sans L34, puis chaque mesure isolée sous pE6 : le résidu de chaque mesure
   doit égaler la colonne correspondante du § 3 à ± 0,1.
2. pE6 avec c_z valorisé au prix de base (`c_nom = (C_cn × pc + z_dev × pp)`) ou `d2` assis sur C + c_z : le poste 7
   doit disparaître (référence R2 2046 : +0,5 ; Mélenchon : −0,7).
3. pE7 : comparer à la prédiction du § 5.3.
