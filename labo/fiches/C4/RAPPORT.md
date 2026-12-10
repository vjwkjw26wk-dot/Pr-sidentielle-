# Chantier C4 — effets de richesse et transmission des taux (mécanisme `finance_v1`, configuration pC4)

11 décembre 2026, branche `lot0`, consolidation C (étape 4). Aucun fichier du cœur modifié ; pas de commit.
pC4 = pC1 + `finance_v1` (`src/m42_finance.py`). Étiquettes : [D] donnée, [E] estimé, [L] littérature, [H] hypothèse,
[A] approximation, [NV] non vérifié dans ce chantier.

## 0. Résumé

1. **Mécanisme implémenté** (crochets `dC`, `lcu`, `fin_annee` ; `dIm` prêt mais inactif faute de crochet dans M8) :
   patrimoine financier net et immobilier des ménages (comptes de patrimoine 2025), accumulés par l'épargne,
   l'investissement en logement et les prix d'actifs ; effet de richesse sur la cible de long terme de la consommation ;
   taux réel en niveau dans la consommation ; coût d'usage en taux **réel** (Z2-06) ; transmission des taux ré-estimée
   (MCE mensuelle 2003-2025) et coût composite des SNF (crédits + obligations).
2. **La référence est inchangée par construction** (mode « ecart » : canaux en écart à la référence du même régime) :
   écart relatif maximal pC4/pC1 = 0,0 sur toute la trajectoire de référence ; non-régression p5 = 0,0.
3. **Multiplicateurs de taux : améliorés mais toujours trop faibles.** Euribor +1 pt permanent : PIB −0,089 / −0,095 /
   −0,095 % en 2029-2031 (pC1 : −0,069 / −0,066 / −0,058) ; OAT +1 pt : −0,075 / −0,077 / −0,073 % (pC1 : −0,001 /
   +0,016 / +0,032). Repère Mésange/FR-BDF : −0,2 à −0,5 %. **Cible non atteinte.** Principal canal manquant :
   l'investissement en logement, insensible aux taux dans M8 (crochet `dIm` proposé, C4-02).
4. **Données** : PMC du patrimoine financier estimée 0,027 (t = 2,7) ; effet du patrimoine immobilier **négatif** (−0,007,
   t = −2,8) → PMC immobilière centrale 0. Un choc de −10 % des prix immobiliers est donc sans effet en central (−0,11 %
   de PIB à 4 ans avec une PMC de 0,01).
5. **Pas de force de rappel vers l'équilibre** : l'effet Pigou est trop petit (actifs nominaux nets ≈ 1,2 RDB × PMC 0,02)
   et le taux réel (consommation, coût d'usage) est **pro-cyclique** en union monétaire (BCE : poids 20 %). Choc G +1 pt
   Z neutralisé : PIB 2036 +1,151 % contre +1,127 en pC1 ; Zdev inchangé avec Z actif. `finance_v1` n'explique aucune
   part de Zdev ; il ne permet pas, seul, de réduire Z (C5).
6. **Programmes** : Mélenchon (inflationniste) dette 2046 +13,1 → +10,2 pts, PIB 2031 −1,33 → −1,13 % (baisse du coût
   réel du capital) ; Le Pen et Philippe quasi inchangés (±0,35 pt de dette).

## 1. Équations

Notation : t ≥ 2027 (DEBUT) ; W en M€ courants ; RDB, pc, C (volume) de M8 ; « ref » = simulation de référence du même
régime (enregistrée par le crochet `fin_annee` de la référence, retrouvée en variante par `ex.u_reference[t]`).

**Patrimoine financier net** (actifs − passifs, S14_S15) :
- Wf_t = Wf_{t−1} + Eq_{t−1}·(g_t·V_t/V_{t−1} − 1) + CF_t, avec CF = RDB − pc·C − I_logement (capacité de financement,
  y compris les intérêts publics versés par C1) ;
- actions et fonds : Eq_t = Eq_{t−1}·g_t·V_t/V_{t−1} + s_eq·CF_t ; g_t = croissance du PIB nominal [H] ;
  V_t = exp(−η_eq·r^OAT_réel,t), r^OAT_réel = OAT − inflation (pc) de t − 1.

**Patrimoine immobilier** (logements + terrains) : Wi_t = Wi_{t−1}·(1 − δ_i)·Ph_t/Ph_{t−1} + I_logement,t,
Ph_t = RDB_t·exp(y_t), y_t = y_{t−1} + γ_i·(−η_i·(r^créd_réel,t − r^créd_réel,2026) − y_{t−1}) (+ choc de diagnostic).

**Consommation** (MCE de M8, rappel λ_C = `rc["ecart_1"]`) : la cible de long terme ln C = ln RDBr devient
ln C = ln RDBr + s, avec
s_t = [PMC_fin·(Wf/pc − Wf^ref/pc^ref)_t + PMC_immo·(Wi/pc − Wi^ref/pc^ref)_t] / C^ref_t − ψ_L/100·(r^créd_réel − r^ref)_t,
ajouté par Δln C_t += −λ_C·s_{t−1}. Le terme de court terme existant −PSI_TAUX/100·Δr_réel reçoit le taux des ménages
corrigé (transmission ré-estimée). **Pas de double compte** : PSI_TAUX (0,2) est l'effet d'impact d'une variation du
taux réel ; ψ_L (0,2) en est l'effet de long terme. Avec ψ_L = PSI_TAUX, un choc permanent produit −0,2 % l'année même,
que la cible de long terme maintient au lieu de le laisser se résorber (avant C4 : effet purement transitoire, Z2-06).

**Coût d'usage** (crochet `lcu`) : L_t = ln[(max(r^SNF_t − π^FBCF_t, −5)/100 + δ)·(p_I/p_PIB)_{t−1}/(1 − τ_t)], forme de
l'estimation de M7 (`m7_equations.serie_snf` : taux réel = taux − inflation réalisée du prix de la FBCF, prix relatif),
δ = 0,07 ; lcu = lcu^ref + L − L^ref (le reste de l'équation de M8 — élasticité ε = −0,18, vitesse — est inchangé).
r^SNF = 0,67·(r^crédits,ref + e^SNF) + 0,33·(OAT) (part obligataire).

**Transmission** : écarts de taux à la référence e^k_t = Σ_j R^k_i[j]·Δ(Δi)_{t−j} + R^k_OAT[j]·Δ(Δoat)_{t−j} (convolution
des échelons ; R = réponses annuelles moyennes à un échelon permanent, simulées sur la MCE mensuelle). r^k = r^k,ref + e^k
remplace l'écart de M24 dans les crochets `dC` et `lcu` (seulement : voir §6).

**Mode « niveau »** (`PARAMS["mode"] = "niveau"`, diagnostic) : mêmes équations en écart à 2026 (et coût d'usage réel en
niveau, écart à 2026) ; modifie la référence (§5).

## 2. Calibration et sources

| Paramètre | Valeur | Fourchette | Étiquette, source |
|---|---|---|---|
| Wf / RDB 2025 | 2,74 (5 344 Md€) | — | [D] Eurostat `nasa_10_f_bs`, S14_S15, NCO, F actifs − F passifs |
| Eq / RDB (actions, fonds F5) | 1,23 (2 403 Md€) | — | [D] idem |
| Wi / RDB (N111N + N211N) | 4,95 (9 646 Md€) | — | [D] Eurostat `nama_10_nfa_bs` (comptes de patrimoine Insee) |
| s_eq | 0,32 | — | [A] part de F5 dans les actifs financiers |
| δ_i | 0,0094 | 0,005-0,015 | [A] 2 %/an sur les logements (47 % de Wi), terrains non dépréciés |
| PMC_fin | 0,02 | 0,01-0,03 | [E] 0,027 (t = 2,7 ; 1996-2019, n = 24, MCE de M7 + Wf/C et Wi/C) ; [L] Chauvin-Damette (2011), Arrondel-Lamarche-Savignac (2015, BdF DT 552) [NV : valeurs exactes non revérifiées] |
| PMC_immo | 0 | 0-0,01 | [E] −0,007 (t = −2,8) ; seul, 1980-2019 : −0,014 (t = −2,6) ; [L] effet immobilier faible ou nul en France [NV] |
| ψ_L | 0,2 %/pt | 0-0,4 | [L] même source que PSI_TAUX (m23.STRUCTURELS : 0,1-0,4, Mésange, FR-BDF) ; estimation 1980-2019 : signe opposé (+0,006, tendance baissière des taux), non retenue |
| η_eq | 0,05 /pt | 0-0,15 | [L/H] Bernanke-Kuttner (2005) : ≈ −4 % pour +1 pt de surprise monétaire |
| η_i | 0,10 /pt | 0,10-0,16 | [E] Δln(Wi/RDB) sur r_réel : 0,096 (1996-2019, t = −1,4), 0,157 (1980-2019, t = −2,2) |
| γ_i | 0,11 /an | 0,05-0,11 | [E] même régression |
| Part obligataire SNF | 0,33 | 0,15-0,33 | [D] F3 passif S11 718 Md€ (Eurostat) ; crédits IFM aux SNF 1 474 Md€ (BCE BSI, sept. 2026) |
| R_SNF (Euribor ; OAT), ans 1-5 | 0,71 ; 0,07 → 0,09 | — | [E] MCE mensuelle MIR 2003-2025 (§2.1) |
| R_habitat (Euribor ; OAT), ans 1-5 | 0,20 → 0,33 ; 0,15 → 0,50 | — | [E] idem |
| ε_logement (crochet `dIm`, inactif) | 3 %/pt, γ_I = 0,5 | 1-5 | [L, NV] |

### 2.1 Transmission (c4_estimation.py ; détail : `labo/propositions/C4_taux.md`)

MCE mensuelle Δr = a + b_i Δi + b_o Δoat + γ r₋₁ + δ_i i₋₁ + δ_o oat₋₁, 275 obs., HAC(12). SNF (coût composite des
crédits) : γ = −0,26 (t = −5,4), θ_i = 0,71, θ_OAT = 0,09 ; habitat : γ = −0,066 (t = −4,2), θ_i = 0,34, θ_OAT = 0,51 ;
crédits à la consommation : θ_i = 0,20, θ_OAT = 0,65. Homogénéité (θ_i + θ_OAT = 1) rejetée (p < 0,02). **Conclusion :
le « 0,05 » de M24 pour l'OAT → crédit SNF est confirmé par les données** ; il ne faut pas le « corriger » mais compléter
le coût de financement des SNF par la dette obligataire (qui suit l'OAT). Transmission résultante au coût composite des
SNF : Euribor 0,48, OAT 0,39 (M24 : 0,73 / 0,05).

### 2.2 Patrimoine de la référence (pC4, R2 ; `resultats/c4_reference_patrimoine.md`)

Wf/RDB 2,74 (2026) → 3,18 (2046) ; Wi/RDB 4,95 → 6,12 (taux réel des crédits de la référence inférieur à celui de 2026,
investissement en logement supérieur à la dépréciation) ; capacité de financement 7,7 % → 6,1 % du RDB. Cette dérive
n'affecte pas la référence (mode « ecart ») ; elle n'est pas validée comme projection [H].

## 3. Multiplicateurs de taux (validation a)

`c4_chocs.py`, R2 centrale, effort budgétaire de la référence imposé ; « Z0 » = Zdev neutralisé (configurations locales
au script : pC1 ou pC4 + `fermeture_variantes = "aucune"`, sans modifier m23). Écart de PIB en % :

| Choc (2027, permanent) | Config. | 2028 | 2029 | 2030 | 2031 | 2036 | 2046 |
|---|---|---|---|---|---|---|---|
| Euribor +1 pt | pC1 | −0,064 | −0,069 | −0,066 | −0,058 | −0,014 | +0,082 |
| | **pC4** | −0,073 | −0,089 | −0,095 | −0,095 | −0,063 | +0,043 |
| | pC1 Z0 | −0,065 | −0,073 | −0,073 | −0,069 | −0,042 | +0,050 |
| | **pC4 Z0** | −0,074 | −0,093 | −0,103 | −0,108 | −0,105 | −0,024 |
| OAT +1 pt (Bund) | pC1 | −0,015 | −0,001 | +0,016 | +0,032 | +0,092 | +0,181 |
| | **pC4** | −0,062 | −0,075 | −0,077 | −0,073 | −0,022 | +0,109 |
| | pC4 Z0 | −0,063 | −0,078 | −0,083 | −0,084 | −0,052 | +0,081 |
| Repère Mésange / FR-BDF (E-B1) | | | −0,2 à −0,5 (2-4 ans) | | | | |

Composantes (pC4, 2031) : Euribor : consommation −0,127 % (pC1 −0,024), FBCF −0,611 % (pC1 −0,571) ; OAT : consommation
−0,130 % (pC1 +0,086), FBCF −0,369 % (pC1 +0,023). Écarts des taux corrigés (Euribor, 2031) : crédits aux ménages
+0,55 pt, coût composite des SNF +0,65 pt, patrimoine financier −2,7 % du RDB, immobilier −10 % du RDB.

**Sensibilité** (`c4_sensibilite.md`, PIB 2031, Euribor / OAT) : central −0,095 / −0,073 ; ψ_L = 0 : −0,072 / −0,053 ;
ψ_L = 0,4 : −0,117 / −0,093 ; η_eq = 0 : −0,079 / −0,035 ; η_eq = 0,15 : −0,130 / −0,154 ; PMC_fin 0,01 / 0,03 :
−0,087 / −0,103 (Euribor) ; PMC_immo 0,01 : −0,111 / −0,087 ; transmission de M24 (sans part obligataire) : −0,112 /
−0,022. **Aucune combinaison de la fourchette n'atteint −0,2 %.**

**Pourquoi la cible n'est pas atteinte (par ordre d'importance présumée)** : (1) investissement en logement insensible
aux taux (aucun crochet ; ≈ −0,1 pt de PIB manquant selon un calcul de bord, C4-02) ; (2) élasticité du coût d'usage
faible (ε = −0,18, estimée, non modifiée ici) ; (3) pas de change (les variantes monétaires de Mésange incluent
souvent l'appréciation de l'euro [NV]) ; (4) en pC1/pC4, la hausse des intérêts publics versée pour 17 % aux ménages
(C1) soutient le revenu : effet positif croissant (OAT +1 pt en pC1 : consommation +0,09 % en 2031, +0,83 % en 2046) ;
(5) la BCE réagit (poids 20 %) et le Bund répond à l'Euribor (0,39).

**Choc de prix immobiliers −10 %** (2027, transitoire, rappel γ_i) : nul en central (PMC_immo = 0 ; écarts ≤ 2e-8, bruit
du point fixe) ; PMC_immo = 0,01 : consommation −0,25 / −0,35 % en 2029 / 2031, PIB −0,09 / −0,11 %.

## 4. Autres chocs (`c_commun.CHOCS`) et part de Zdev

PIB en %, 2031 / 2036 / 2046 :

| Choc | pC1 | pC4 | pC1 Z0 | pC4 Z0 | Zdev pC4 2046 (% PIB) |
|---|---|---|---|---|---|
| Conso. publique +1 pt PIB | 0,80 / 0,24 / −0,05 | 0,83 / 0,23 / −0,08 | 1,31 / 1,13 / 1,01 | 1,34 / 1,15 / 1,01 | −2,155 (pC1 −2,155) |
| Productivité +1 % | 0,38 / 0,53 / 0,57 | 0,36 / 0,53 / 0,56 | 0,20 / 0,29 / 0,30 | 0,18 / 0,27 / 0,27 | +0,711 (+0,696) |
| Population active −1 % | −0,47 / −0,75 / −0,87 | −0,46 / −0,75 / −0,88 | −0,12 / −0,19 / −0,24 | −0,11 / −0,17 / −0,22 | −1,295 (−1,289) |
| Demande mondiale +1 % | 0,09 / 0,05 / −0,01 | 0,10 / 0,05 / −0,01 | 0,11 / 0,09 / 0,04 | 0,12 / 0,10 / 0,04 | −0,098 (−0,095) |

**Part de Zdev expliquée : nulle.** Avec Z actif, Zdev est inchangé à 1 % près pour tous les chocs. Z neutralisé, le choc
de demande publique s'éloigne un peu plus de l'équilibre (PIB 2036 +1,151 contre +1,127) : la baisse du taux réel
(inflation à taux nominal quasi fixe) relance l'investissement (FBCF 2031 +0,46 % contre +0,32 %) et la consommation ;
l'effet Pigou (érosion du patrimoine nominal net) est d'un ordre de grandeur plus faible. Les chocs d'offre
(productivité) sont légèrement amortis au début (baisse des prix → hausse du taux réel → FBCF 2028 +0,01 % contre
+0,10 %). Pour C5 : `finance_v1` corrige la transmission des taux mais **n'apporte pas le rappel nominal** attendu par
Z2 (§4 de Z2) ; ce rappel doit venir des prix et de la compétitivité (C3) ou du marché du travail (C2).

## 5. Effets sur la référence et les programmes (validation b : `c1_comptable.py pC1 pC4`)

Référence (R0 et R2) : **identique** à pC1 (écart relatif 0,0 ; `resultats/c4_chocs_reference.json`,
`labo/fiches/C/resultats/c1_pC1_pC4.md`). Mode « niveau » (diagnostic, `c4_sensibilite.md`) : référence R2 PIB +0,28 %
(2031), +0,50 % (2046), consommation +1,08 %, FBCF +1,51 %, chômage −0,49 pt, Z +0,35 % du PIB, dette −8,1 pts, résidu de
bouclage +0,37 pt en 2046 — le coût d'usage réel en niveau et la baisse du taux réel des crédits par rapport à 2026
élèvent l'investissement ; la calibration de pC1 n'en tient pas compte (il faudrait recalibrer : « mecanismes » n'entre
pas dans la clé du cache de `m8_reference`). Mode non retenu.

Programmes (R2 centrale, écart à la référence) :

| Programme | Config. | PIB 2031 | PIB 2046 | Dette 2046 (pts) | Prix 2036 | Zdev 2046 |
|---|---|---|---|---|---|---|
| Mélenchon | pC1 | −1,33 | −4,51 | +13,11 | +4,45 | −7,59 |
| | pC4 | −1,13 | −4,46 | +10,16 | +4,57 | −7,79 |
| Le Pen | pC1 | −2,06 | −3,19 | +16,80 | −0,76 | −0,43 |
| | pC4 | −2,09 | −3,18 | +17,15 | −0,77 | −0,41 |
| Philippe | pC1 | −0,89 | +1,31 | +12,99 | +0,14 | +1,04 |
| | pC4 | −0,86 | +1,30 | +12,97 | +0,15 | +1,04 |

Mélenchon : l'inflation du programme (+4 %) baisse le taux réel des crédits et le coût réel du capital (canal pro-cyclique
du §4) ; l'amélioration de la dette (−2,9 pts) vient de ce canal, pas d'un effet de richesse.

## 6. Interaction avec C1 (intérêts versés aux ménages)

- Cohérence comptable : les intérêts publics versés aux ménages (17 % de la variation, un an de retard) entrent dans le
  RDB, donc dans la capacité de financement CF qui accumule Wf : la part épargnée augmente le patrimoine et la
  consommation via la PMC (0,02) — pas de double compte (revenu courant, puis stock).
- Ordre de grandeur : OAT +1 pt, 2046 : la charge d'intérêts croît de plusieurs points de PIB ; C1 en reverse 17 % aux
  ménages ; en pC1 la consommation finit +0,83 % au-dessus de la référence, en pC4 +0,49 % (le canal du taux réel et la
  baisse des cours compensent en partie). L'effet de revenu de C1 explique pourquoi un choc de taux devient expansionniste
  à long terme dans les deux configurations (PIB 2046 +0,18 / +0,11 %) ; il ne concerne que les intérêts publics : les
  intérêts reçus et versés par les ménages sur leurs dépôts et leurs crédits (D41 indexé sur le PIB nominal dans M8) ne
  réagissent pas aux taux [limite].

## 7. Limites

1. Investissement en logement sans canal de taux (crochet `dIm` à ajouter : `labo/propositions/C4_crochets.md`).
2. Taux corrigés lus uniquement par les crochets `dC` et `lcu` ; le reste du modèle (journal monétaire, M21) garde les
   taux de M24 → intégration proposée dans M24 (`labo/propositions/C4_taux.md`). Les colonnes `mon_ecart_credit_*` des
   trajectoires restent celles de M24.
3. Mode « ecart » : la variante retrouve la référence par (année, chômage de la référence) dans le même processus ; sans
   référence simulée auparavant, les canaux C4 sont neutres (avertissement). En variante sans choc, écarts ≈ 1e-8
   (tolérance du point fixe).
4. PMC estimées sur 24 observations annuelles (rappel λ fragile : −0,72 avec patrimoine, −0,23 sans) ; PMC immobilière
   négative non retenue (fixée à 0) ; ψ_L non estimable sur données annuelles (signe opposé, tendance baissière des taux).
5. Valorisation des actions indexée sur le PIB nominal [H] ; prix immobiliers proportionnels au RDB hors effet des taux
   [H] ; pas d'effet de collatéral ni de contrainte de crédit ; pas de distribution du patrimoine (M14/M16).
6. Références de la littérature citées sans revérification des valeurs exactes dans ce chantier [NV] ; le repère
   « −0,2 à −0,5 % » est celui d'E-B1 (tests/test_E_coherence.py, Z2), dont la variante source n'est pas précisée.
7. Le test `tests/test_E_coherence.py::E-B1` (xfail strict, PIB 2031 < −0,1 %) n'est pas concerné (p5) ; en pC4 le PIB
   2031 du choc Euribor est −0,095 % : le seuil de −0,1 % n'est pas franchi.

## 8. Vérifications

- `python3 labo/reference/non_regression.py comparer v40_lot0 p5` : écart relatif maximal 0,0 (n = 384).
- `python3 -m pytest -q tests/test_C4_finance.py -p no:cacheprovider` : 9 tests passent (unitaires : transmission,
  cible de consommation, signes, Pigou ; intégration : référence pC4 = pC1, signes du choc Euribor, choc immobilier
  neutre à PMC nulle).
- `python3 labo/fiches/C/c1_comptable.py pC1 pC4` → `labo/fiches/C/resultats/c1_pC1_pC4.md|csv`.
- `python3 labo/fiches/C4/c4_chocs.py pC1 pC4 pZb1 pZ0` (≈ 10 min), `c4_sensibilite.py` (≈ 15 min),
  `c4_estimation.py`, `c4_reference_patrimoine.py`.

## 9. Fichiers créés ou modifiés

- Modifié : `src/m42_finance.py` (squelette → mécanisme complet).
- Créés : `labo/fiches/C4/RAPPORT.md`, `c4_donnees.py`, `c4_estimation.py`, `c4_chocs.py`, `c4_sensibilite.py`,
  `c4_reference_patrimoine.py` ; `labo/fiches/C4/resultats/` : `c4_estimation.json`, `c4_chocs.csv|md`,
  `c4_chocs_reference.json`, `c4_chocs_log.txt`, `c4_sensibilite.csv|md`, `c4_sensibilite_log.txt`,
  `c4_reference_patrimoine.md`, `c1_pC1_pC4_log.txt`, `pytest_C4_log.txt` ; `tests/test_C4_finance.py` ;
  `labo/propositions/C4_crochets.md`, `labo/propositions/C4_taux.md`, `labo/propositions/registre_C4.yaml`.
- Produits par un script commun (commande de la mission) : `labo/fiches/C/resultats/c1_pC1_pC4.md|csv`.
- Données téléchargées (`src/telechargement.py`, registre `data/raw/_registre.json` mis à jour) :
  `eurostat_nasa_10_f_bs_S14S15_FR.json`, `eurostat_nama_10_nfa_bs_S14S15_FR.json`,
  `eurostat_nasa_10_nf_tr_S14S15_FR.json`, `eurostat_prc_hpi_a_FR.json`, `ecb_fm_euribor3m_mensuel.csv`,
  `ecb_irs_fr_oat10_mensuel.csv`, `ecb_mir_fr_menages_conso.csv`, `ecb_bsi_fr_credits_snf_encours.csv`.
- Non modifiés : `src/m8_modele.py`, `src/m23_regimes.py`, `src/m24_monetaire.py` (configurations Z0 définies localement
  dans `c4_chocs.py`, dans le processus seulement).
