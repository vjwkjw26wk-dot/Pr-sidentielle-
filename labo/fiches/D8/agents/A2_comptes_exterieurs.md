# A2 — Revenus de la position extérieure nette (PEN) : données, spécification fondée sur les stocks, trajectoire R2

Agent Veille, 13 décembre 2026, branche `lot0`. **Aucune simulation lancée.** Les calculs ci-dessous lisent soit des données
brutes (Eurostat, téléchargées par `src/telechargement.py` et enregistrées dans `data/raw/_registre.json`), soit les
résultats déjà produits par D7 (`labo/fiches/D7/resultats/d7_comptes_pE6.csv`, `d7_references.pkl` lu sans importer le
moteur). Niveaux de preuve : **[D]** donnée, **[L]** littérature, **[H]** hypothèse.

Scripts (reproductibles, sans simulation) :
- `labo/fiches/D8/agents/A2_donnees_exterieures.py` → `A2_donnees_2015_2025.csv` (tableaux 1 à 5) ;
- `labo/fiches/D8/agents/A2_projection_pen.py` → `A2_decomposition_pen_2046.csv`, `A2_variantes_pen.csv` (§3).

Fichiers téléchargés (nouveaux, `data/raw/`) :

| Fichier | Contenu | URL (API Eurostat, JSON-stat) |
|---|---|---|
| `eurostat_bop_iip6_A_FR_S1_2012.json` | PEN annuelle, actifs/passifs, change (K7A), prix (K7B), autres volumes (KA), par fonction | `.../data/bop_iip6_q?geo=FR&freq=A&sector10=S1&sectpart=S1&partner=WRL_REST&currency=MIO_EUR` |
| `eurostat_bop_iip6_A_FR_S13_2012.json` | passifs et actifs extérieurs des APU (titres de dette, autres investissements) | idem, `sector10=S13` |
| `eurostat_bop_c6_A_FR_S1_2012.json` | balance des paiements : solde courant, biens et services, revenus primaires (D1, D4 par fonction), revenus secondaires, compte de capital, compte financier, erreurs et omissions | `.../data/bop_c6_a?geo=FR&sector10=S1&sectpart=S1&partner=WRL_REST` |
| `eurostat_bop_c6_A_FR_S13_2012.json` | revenus d'investissement versés par les APU aux non-résidents | idem, `sector10=S13` |
| `eurostat_gov_10dd_edpt1_GD_D41_FR_2012.json` | dette de Maastricht et intérêts (D41) des APU | `.../data/gov_10dd_edpt1?geo=FR&unit=MIO_EUR&sector=S13&na_item=GD&na_item=D41PAY` |
| `eurostat_nama_10_gdp_B1GQ_FR_2012.json` | PIB nominal | `.../data/nama_10_gdp?geo=FR&unit=CP_MEUR&na_item=B1GQ` |

URL complètes (avec tous les filtres) : `data/raw/_registre.json`. Couverture : 2012-2025 (2013-2025 pour les variations).
Contrôle : PEN Eurostat 2025 = −885,4 Md€ = −29,6 % du PIB, identique à la Banque de France [D].

---

## 1. Données 2015-2025

### 1.1 PEN totale et ventilée (% du PIB, fin d'année, valeur « mixte » : ID non cotés en valeur comptable) [D, Eurostat bop_iip6_q]

| | 2015 | 2017 | 2019 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|
| **PEN** | −18,7 | −25,6 | −28,2 | −33,5 | −27,4 | −32,1 | −24,0 | **−29,6** |
| Investissements directs | +23,7 | +21,3 | +23,8 | +21,8 | +20,4 | +19,3 | +19,3 | +17,8 |
| Portefeuille, actions et parts de fonds | −9,2 | −10,9 | −11,8 | −11,5 | −13,0 | −12,9 | −5,0 | −7,7 |
| Portefeuille, titres de dette | −29,3 | −26,5 | −31,8 | −32,3 | −27,4 | −32,6 | −32,0 | −29,8 |
| Dérivés | −1,5 | −3,0 | −2,9 | −4,5 | −3,7 | −4,8 | −4,6 | −5,4 |
| Autres investissements | −8,1 | −12,1 | −12,4 | −15,6 | −12,3 | −8,7 | −10,9 | −16,5 |
| Avoirs de réserve (résidu) | +5,8 | +5,7 | +6,9 | +8,6 | +8,6 | +7,7 | +9,3 | +12,1 |
| Actifs bruts | 304,9 | 296,4 | 318,6 | 368,0 | 362,3 | 351,2 | 367,9 | 381,3 |
| Passifs bruts | 323,6 | 322,0 | 346,8 | 401,6 | 389,7 | 383,2 | 391,9 | 410,9 |
| Actifs bruts hors dérivés | 268,2 | 269,7 | 287,8 | 315,5 | 298,3 | 296,9 | 308,8 | **324,0** |
| Passifs bruts hors dérivés | 285,3 | 292,3 | 313,1 | 344,5 | 322,0 | 324,1 | 328,2 | 348,2 |

Compléments Banque de France (rapport annuel 2025 de la balance des paiements,
https://www.banque-france.fr/system/files/2026-07/BDP2025_web.pdf, tableaux T10-T12) [D] :
- PEN en **valeur de marché** fin 2025 : −618,2 Md€, soit −20,7 % du PIB (ID évalués en valeur de marché : +800 Md€ au
  lieu de +532,8 Md€ en valeur comptable). La PEN « mixte » de référence (−29,6 %) sous-estime donc la position nette
  d'environ 9 points ; la BdF juge le chiffre en valeur comptable « sous-évalué au regard de la valeur de marché ».
- Par secteur fin 2025 : APU −1 561 Md€ (−52,2 % du PIB), Banque de France +234, banques −530, autres secteurs +972.
  **La position hors APU est créditrice d'environ +22,6 % du PIB.**

### 1.2 Dette publique détenue par les non-résidents [D]

| | 2015 | 2017 | 2019 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|
| Passifs extérieurs des APU (titres + prêts, valeur de marché), % PIB | 60,0 | 56,3 | 56,2 | 58,6 | 49,6 | 53,6 | 55,0 | 56,9 |
| Dette de Maastricht, % PIB | 97,0 | 98,8 | 98,2 | 112,8 | 111,4 | 109,5 | 112,6 | 115,7 |
| Rapport passifs extérieurs / dette Maastricht (%) | 61,9 | 57,1 | 57,3 | 51,9 | 44,5 | 48,9 | 48,8 | **49,2** |
| Intérêts versés aux non-résidents par les APU (Md€, BdP) | 24,4 | 18,7 | 15,3 | 12,7 | 20,4 | 25,5 | 33,3 | 38,6 |
| D41 des APU (Md€, EDP) | 44,7 | 41,0 | 36,9 | 34,8 | 50,9 | 53,4 | 60,1 | 65,7 |
| **Part des intérêts versée aux non-résidents (%)** | 54,7 | 45,5 | 41,4 | 36,4 | 40,0 | 47,7 | 55,4 | **58,7** |

Sources : Eurostat bop_iip6_q (S13, passifs), bop_c6_a (S13, D4 débit), gov_10dd_edpt1. Moyennes de la part des
intérêts : 46,6 % (2015-2025), 53,9 % (2023-2025).

Autres mesures publiées, à ne pas confondre (définitions différentes) :
- part des non-résidents dans la **dette négociable de l'État** (valeur de marché, BdF citée par l'AFT, bulletin mensuel
  n° 434, juillet 2026, https://www.aft.gouv.fr/files/medias-aft/7_Publications/7.2_BM/434_Bulletin%20mensuel%20juillet%202026.pdf) :
  49,8 % (12/2022), 53,6 % (12/2023), 54,6 % (12/2024), **56,1 % (12/2025)**, 57,5 % (03/2026) [D] ;
- part de la **dette publique** détenue par les non-résidents selon la BdF (rapport 2025, « Repères ») : 57,2 % fin
  2025, 55,8 % fin 2024 [D].
- L'écart avec le rapport Eurostat (49,2 %) vient surtout de l'évaluation : passifs en valeur de marché (titres à faible
  coupon émis en 2020-2021 cotés sous le pair) contre dette de Maastricht en valeur nominale [H, explication non publiée
  par la source]. **La convention C1 du modèle (50 % de la hausse des intérêts) est un peu basse par rapport aux
  années récentes (54-59 %).**

### 1.3 Revenus d'investissement et rendements apparents [D, Eurostat bop_c6_a / bop_iip6_q]

Rendement apparent = revenus de l'année / encours moyen (début + fin d'année) / 2, en %.

| | 2015 | 2017 | 2019 | 2021 | 2022 | 2023 | 2024 | 2025 | moy. 15-25 | moy. 23-25 |
|---|---|---|---|---|---|---|---|---|---|---|
| Actifs (hors dérivés) | 2,32 | 2,23 | 2,60 | 2,23 | 2,76 | 3,79 | 3,78 | 3,36 | 2,67 | 3,64 |
| Passifs (hors dérivés) | 1,84 | 1,75 | 1,76 | 1,42 | 1,96 | 3,18 | 3,43 | 3,06 | 2,11 | 3,22 |
| Passifs privés (hors APU) | 1,84 | 1,83 | 1,90 | 1,54 | 2,05 | 3,44 | 3,69 | 3,21 | 2,24 | **3,44** |
| **Écart actifs − passifs** | 0,48 | 0,48 | 0,84 | 0,81 | 0,80 | 0,61 | 0,36 | 0,30 | 0,56 | 0,42 |
| **Écart actifs − passifs privés (δ)** | 0,49 | 0,40 | 0,70 | 0,69 | 0,71 | 0,35 | 0,10 | 0,16 | 0,44 | **0,20** |
| ID actifs / passifs | 4,7 / 3,0 | 4,7 / 3,5 | 5,9 / 3,0 | 6,0 / 3,8 | 7,2 / 4,6 | 8,0 / 5,3 | 7,5 / 4,9 | 6,8 / 4,1 | 5,8 / 3,8 | 7,4 / 4,8 |
| Portefeuille actions actifs / passifs | 2,1 / 2,8 | 1,8 / 2,4 | 2,0 / 2,9 | 1,6 / 2,1 | 1,8 / 2,4 | 1,9 / 2,8 | 1,8 / 3,0 | 1,6 / 3,1 | 1,8 / 2,6 | 1,8 / 3,0 |
| Portefeuille dette actifs / passifs | 2,5 / 2,2 | 2,0 / 1,8 | 1,9 / 1,6 | 1,5 / 1,2 | 1,7 / 1,8 | 2,4 / 2,3 | 2,6 / 2,5 | 2,7 / 2,7 | 2,1 / 1,9 | 2,6 / 2,5 |
| Autres investissements actifs / passifs | 0,6 / 0,6 | 0,8 / 0,6 | 1,1 / 1,0 | 0,7 / 0,3 | 1,0 / 0,9 | 2,8 / 3,2 | 3,2 / 3,8 | 2,7 / 3,0 | 1,4 / 1,4 | 2,9 / 3,3 |
| Taux apparent, dette extérieure des APU | 1,8 | 1,4 | 1,2 | 0,9 | 1,5 | 1,8 | 2,1 | 2,3 | | |

Lecture : le différentiel favorable tient **entièrement aux investissements directs** (actifs en valeur comptable
rémunérés ~2,5 points au-dessus des passifs) ; il est inverse sur les actions de portefeuille (dividendes élevés versés
aux non-résidents actionnaires des grandes sociétés françaises) et nul ou négatif sur la dette et les autres
investissements. Une partie de l'écart sur ID est un artefact d'évaluation (ID sortants en valeur comptable, sous-évalués
selon la BdF) [H]. Le différentiel s'est resserré en 2022-2024 avec la hausse des taux (la BdF note un écart
« fortement resserré entre 2022 et 2024 », puis une correction partielle en 2025) [D, BdF 2025 §1.5].

### 1.4 Compte courant (% du PIB) [D, Eurostat bop_c6_a]

| | 2015 | 2017 | 2019 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|
| Solde courant | −0,33 | −0,55 | +0,60 | +0,28 | −1,42 | −0,93 | −0,32 | −0,39 |
| Biens et services | −0,38 | −0,79 | −0,56 | −1,01 | −2,52 | −1,38 | −0,36 | −0,42 |
| Revenus primaires | 2,14 | 2,07 | 3,03 | 3,19 | 3,00 | 2,18 | 1,67 | 1,71 |
| dont rémunérations (D1, frontaliers) | 0,94 | 0,94 | 0,97 | 1,02 | 1,09 | 1,13 | 1,20 | 1,23 |
| dont revenus d'investissement | 0,97 | 0,94 | 1,91 | 2,07 | 1,90 | 0,97 | 0,28 | 0,29 |
| — ID | 1,78 | 1,58 | 2,74 | 2,32 | 2,81 | 2,90 | 2,67 | 2,53 |
| — portefeuille | −0,87 | −0,75 | −0,84 | −0,59 | −1,00 | −1,24 | −1,44 | −1,65 |
| — autres investissements | 0,04 | 0,09 | −0,04 | 0,30 | 0,02 | −0,78 | −1,04 | −0,67 |
| — réserves | 0,02 | 0,03 | 0,05 | 0,04 | 0,07 | 0,09 | 0,09 | 0,08 |
| dont autres (impôts/subventions UE, loyers) | 0,24 | 0,18 | 0,15 | 0,11 | 0,02 | 0,07 | 0,19 | 0,19 |
| **Revenus secondaires** | −2,09 | −1,83 | −1,87 | −1,90 | −1,91 | −1,73 | −1,62 | **−1,67** |
| Compte de capital | 0,07 | 0,04 | 0,07 | 0,37 | 0,38 | 0,24 | 0,17 | 0,19 |
| Erreurs et omissions | −0,21 | −0,67 | −0,65 | −0,59 | −0,53 | −0,52 | −0,14 | +0,49 |

En 2025 (BdF, T8) les revenus secondaires (−50,0 Md€) se composent pour −30,8 Md€ des APU (dont ressources propres
de l'UE −24,0) et −19,2 Md€ des autres secteurs (dont envois de fonds des travailleurs −17,6) [D]. Le paramètre v2
(−1,73 % du PIB, comptes nationaux 2023-2025) est cohérent avec la balance des paiements (−1,67 %).

### 1.5 Réconciliation flux-stocks : variation de la PEN et solde courant cumulé [D, Eurostat bop_iip6_q]

Identité vérifiée à 0 près : ΔPEN = compte financier + change (K7A) + prix (K7B) + autres changements de volume (KA).

| Md€ | 2015 | 2017 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | **cumul 2016-2025** |
|---|---|---|---|---|---|---|---|---|---|---|
| ΔPEN | −9 | −161 | −136 | −63 | −92 | +113 | −180 | +204 | −181 | **−475** |
| Solde courant + compte de capital | −6 | −12 | +16 | −46 | +16 | −28 | −19 | −4 | −6 | **−109** |
| Compte financier | −10 | −27 | 0 | −61 | +1 | −42 | −34 | −8 | +9 | −176 (dont erreurs et omissions −67) |
| Change (K7A) | +37 | −57 | +17 | −40 | +28 | −16 | −36 | +17 | −95 | **−172** |
| Prix (K7B) | −41 | −43 | −103 | +44 | −119 | +211 | −98 | +202 | +89 | **+179** |
| Autres changements de volume (KA) | +5 | −34 | −51 | −6 | −3 | −40 | −13 | −6 | −184 | **−306** |
| **ΔPEN − (solde courant + capital)** | −3 | −150 | −153 | −17 | −108 | +141 | −161 | +208 | −176 | **−366** |

Constats [D] :
1. Sur 2016-2025, la PEN s'est dégradée de 475 Md€ pour seulement 109 Md€ de besoins de financement cumulés : **77 % de
   la dégradation ne vient pas du solde courant**.
2. Les **effets de valorisation de marché** (change + prix) se compensent presque : **+7 Md€ cumulés**, mais avec une
   volatilité annuelle de ±7 points de PIB (2022 : +7,9 % ; 2023 : −3,5 % ; 2024 : +6,9 %).
3. L'essentiel de l'écart vient des **autres changements de volume (−306 Md€)** et des **erreurs et omissions
   (−67 Md€)**, c'est-à-dire de révisions statistiques et de reclassements. En 2025, −184 Md€ dont, selon la BdF, une
   réévaluation de 150,2 Md€ des passifs en actions et parts de fonds (mise en qualité des déclarations des actions au
   nominatif pur) [D, BdF 2025 §3]. Hors cette opération : −223 Md€ sur dix ans, soit ≈ −0,9 point de PIB par an.
4. En ratio : PEN −18,7 % (2015) → −29,6 % (2025), soit −10,9 points = −4,3 (solde courant + capital cumulé) + ≈ +6,5
   (croissance nominale, effet dénominateur sur une position débitrice, estimation [H] à 3 %/an × 25 % de PIB moyen)
   − ≈ 13 (autres variations).

---

## 2. Spécification proposée des revenus fondée sur les stocks

### 2.1 Principe

Remplacer « ratio de base × PIB − dividendes − 50 % de la hausse des intérêts publics + constantes v2 » par une
comptabilité en **trois blocs**, chacun ancré sur un stock observable, avec la PEN suivie **dans le moteur** (et non plus
en post-traitement). Option désactivable, défaut = référence (protocole REGLES §4) ; suggestion :
`SPEC["comptes_exterieurs"] = "v3"`. Toujours **comptabilité seulement** dans un premier temps (aucune équation de
comportement ne lit ces flux) ; un éventuel canal de rétroaction (prime de risque ou consommation via le RNB) relève
d'un lot distinct.

### 2.2 Équations (M€ courants, t = année, Y = PIB nominal)

Stocks (fin d'année) :

```
N_t  = N_{t-1} + CA_t + V_t                            PEN (valeur mixte), N_2025 = −0,296 · Y_2025      [D]
CA_t = XB_t + RP_t + RS_t − e_ext · Y_t                solde courant (+ capital, absorbé par e_ext)       [modèle + D7]
G_t  = g_t · D_t                                        dette publique détenue par les non-résidents      [D]
P_t  = N_t + G_t                                        position nette hors APU (P_2025 ≈ +27 % du PIB)   [D]
A_t  = a · Y_t                                          actifs extérieurs bruts hors dérivés              [H : ratio constant]
V_t  = 0 (centrale) ; variante V_t = v · Y_t            valorisation et autres changements                [D/H]
```

Flux :

```
RP_t = c_0 · Y_t                                        rémunérations des frontaliers + impôts/subv. UE + constante de calage
     + r_P,t · P_{t-1}                                  revenus nets de la position privée (taux des passifs privés)
     + δ_t · A_{t-1}                                    prime de rendement (actifs mieux rémunérés que les passifs)
     − s_i · INT_t                                      intérêts publics versés aux non-résidents (en niveau)
     − DIV_t                                            écart de dividendes versés aux non-résidents (m21, inchangé)
RS_t = rs · Y_t                                         revenus secondaires
r_P,t = r_P + θ · (i_t − i_2025)                        i = taux long exogène du modèle (ex.taux_long)
```

Identité utile : `r_P,t · P_{t-1} + δ_t · A_{t-1} = r_A · A_{t-1} − r_P,t · (A_{t-1} − P_{t-1})` (revenus reçus sur les
actifs moins revenus versés sur les passifs privés). `c_0` est calé pour que `RP` égale les revenus primaires observés
en 2023-2025 (comme la correction v2), ce qui garantit la non-régression du niveau de départ.

### 2.3 Paramètres

| Paramètre | Centrale | Fourchette | Preuve | Source / calcul |
|---|---|---|---|---|
| `g` (part de la dette publique détenue à l'étranger, stock) | 0,49 (2025) | 0,49 → 0,57 si convergence vers la valeur nominale | [D] / [H] | §1.2 : Eurostat 49,2 % (valeur de marché) ; BdF 57,2 % ; AFT 56,1 % |
| `s_i` (part des intérêts APU versée à l'étranger) | **0,55** | 0,45-0,60 | [D] | §1.2 : 47,7 / 55,4 / 58,7 % en 2023-2025 ; 46,6 % en moyenne 2015-2025 |
| `r_P` (taux apparent des passifs extérieurs privés) | **3,44 %** | 2,24-3,69 % | [D] | §1.3, moyenne 2023-2025 (2015-2025 : 2,24 %) |
| `δ` (prime de rendement actifs − passifs privés) | **0,20 point** | 0 à 0,44 | [D] + [L] | §1.3 : 0,20 (2023-2025), 0,44 (2015-2025) ; littérature §4 |
| `a` (actifs bruts / PIB) | 3,24 | 3,0-3,8 | [D] / [H] | §1.1 : 268 % (2015) → 324 % (2025) ; tendance non projetée |
| `θ` (transmission du taux long au taux des passifs privés) | 0,5 | 0-1 | [H] | ≈ part des instruments de dette dans les passifs privés ; non estimé |
| `c_0` (rémunérations D1 + autres) | 1,42 % du PIB | 1,3-1,5 | [D] | §1.4 : D1 1,23 % + autres 0,19 % en 2025 |
| `rs` (revenus secondaires) | −1,70 % du PIB | −1,6 à −2,1 | [D] | §1.4 : −1,67 % (BdP 2025), −1,73 % (nasa 2023-2025), −1,92 % (moyenne 2015-2025) |
| `V` (valorisation + autres variations) | 0 | 0 à −0,9 point de PIB/an | [D] / [H] | §1.5 : change + prix ≈ 0 cumulé ; KA + erreurs ≈ −0,9 pt/an hors 2025 |

Contrôle de calage 2025 (hors constante) : `r_P·P_2024 + δ·A_2024 − s_i·INT_2025` ≈ 1,04 + 0,61 − 1,21 = **+0,44 % du
PIB**, pour des revenus d'investissement observés de **+0,29 %** [D] ; l'écart (0,15 point) est absorbé par `c_0`.

### 2.4 Ce que devient le différentiel de rendement favorable

- Il est **déjà dans le niveau de base** du modèle : la correction v2 cale les revenus primaires sur 2023-2025, période
  où il vaut ≈ 0,2 point sur 324 % du PIB d'actifs, soit ≈ +0,65 point de PIB par an. Tant que δ et `a` sont constants,
  il ne change pas la trajectoire ; il ne compte que s'il **varie**.
- Il est **fragile** : resserré de 0,7 point (2019-2022) à 0,1-0,2 point (2024-2025) avec la hausse des taux (les passifs
  sont plus « dette », les actifs plus « ID ») [D]. Dans un scénario où les taux restent hauts (taux long du modèle 4,17 %
  à partir de 2030), il n'y a pas de raison de projeter son retour à 0,44.
- Il est **en partie un artefact d'évaluation** (ID sortants en valeur comptable) [H] : en valeur de marché, la PEN est
  de −20,7 % et le rendement des ID sortants serait plus faible.
- Proposition : δ = 0,20 constant en centrale, variantes 0 (disparition d'ici 2035) et 0,44 (retour à la moyenne
  2015-2025).

---

## 3. La trajectoire vers −112 % du PIB (R2, pE6)

### 3.1 Contrôle

La récurrence `PEN_t = PEN_{t-1} · Y_{t-1}/Y_t + ext_t − 0,293` sur les séries du CSV redonne −111,53 % en 2046 (CSV :
−111,55). Le PIB nominal et les intérêts des APU viennent de `d7_references.pkl` (pE3, même trajectoire réelle que pE6 ;
intérêts remis à l'échelle de la dette pE6 : 211,6 % contre 208,5 %) [H : approximation, écart < 0,1 point de PIB].

### 3.2 Décomposition de la PEN 2046 (points de PIB 2046 ; chaque flux est actualisé par la croissance nominale)

| Composante | Contribution |
|---|---|
| Position initiale −29,6 % (érodée par la croissance nominale) | −18,2 |
| **Solde des biens et services** (−0,3 % en 2025 → −2,1 % en 2030, −4,2 % en 2036, −2,2 % en 2046) | **−52,0** |
| Revenus primaires + secondaires au niveau 2025 | +1,0 |
| **Hausse des intérêts publics versés à l'étranger** (50 % ; intérêts APU 2,1 % → 9,5 % du PIB) | **−35,2** |
| Autres variations des revenus (dividendes, écart d'échelle) | −2,1 |
| Correction d'écart de base (−0,293 point par an) | −5,0 |
| **Total** | **−111,5** |

Contrefactuels simples : solde des biens et services maintenu à son niveau 2025 → PEN 2046 ≈ **−65 %** ; en plus,
intérêts publics stables en part du PIB → ≈ **−30 %** (stabilisation).

### 3.3 Part « justifiée » par les hypothèses, part liée aux omissions

1. **Toute la dégradation calculée vient des flux du modèle** : par construction, la PEN de D7 n'a ni valorisation ni
   revenus de la position privée. Elle est la conséquence comptable de deux résultats de la référence R2 :
   - le **déficit commercial** (−52 points, ≈ 56 % des flux cumulés de −93 points) : −4 % du PIB en 2036-2040, alors que le pire observé
     depuis 2015 est −2,5 % (2022, crise énergétique) et la moyenne 2015-2025 ≈ −1,0 % [D]. **C'est le point à
     auditer en priorité** (parts de marché, pénétration, fermeture Z attribuée à la consommation) — hors du périmètre
     de cette note ;
   - la **boule de neige de la dette publique** (−35 points, ≈ 38 %) : intérêts des APU à 9,5 % du PIB en 2046, dette 212 %. Le
     miroir est exact : la PEN hors dette publique reste proche de zéro (+28 % → −6 %).
2. **Les omissions aggravent la trajectoire au lieu de l'expliquer** (spécification §2, calcul hors modèle,
   `A2_variantes_pen.csv`) :

| Variante (% du PIB) | PEN 2030 | PEN 2036 | **PEN 2046** | PEN hors APU 2046 | revenus prim.+sec. 2046 | solde ext. 2046 |
|---|---|---|---|---|---|---|
| M0 modèle actuel (CSV) | −35,9 | −62,9 | **−111,5** | −7,4 | −3,8 | −5,9 |
| revenus de la position privée seuls (s_i 0,50) | −35,8 | −63,7 | −121,4 | −17,3 | −5,2 | |
| s_i 0,55 seul (intérêts publics en niveau) | −36,2 | −64,0 | −115,0 | −11,0 | −4,1 | |
| **S1 centrale** (s_i 0,55 ; r_P 3,44 % ; δ 0,20 ; V = 0) | −36,1 | −65,0 | **−125,8** | −21,7 | −5,7 | −7,9 |
| S1a s_i 0,45 | −35,4 | −62,4 | −117,0 | −12,9 | −4,7 | −6,9 |
| S1b s_i 0,60 | −36,4 | −66,3 | −130,3 | −26,2 | −6,2 | −8,4 |
| S2 r_P suit le taux long (θ 0,5) | −35,4 | −63,8 | −124,5 | −20,4 | −5,7 | −7,9 |
| S3 prime δ nulle dès 2035 | −37,1 | −69,3 | −137,4 | −33,3 | −6,7 | −8,9 |
| S4 prime δ 0,44 | −32,2 | −56,2 | −107,9 | −3,8 | −4,4 | −6,6 |
| S5 g → 0,57 (valeur nominale) | −35,9 | −64,1 | −121,2 | −1,4 | −5,1 | −7,3 |
| S6 dérive statistique −0,9 pt/an | −40,7 | −75,5 | −147,1 | −43,0 | −6,4 | −8,6 |
| S7 dérive −0,4 pt/an | −38,1 | −69,7 | −135,3 | −31,2 | −6,0 | −8,2 |
| Enveloppe optimiste (s_i 0,45, δ 0,44) | −31,6 | −53,6 | −99,0 | +5,1 | −3,4 | |
| Enveloppe pessimiste (s_i 0,60, δ → 0, dérive −0,4) | −39,4 | −75,3 | −151,3 | −47,2 | −7,5 | |

   - **Revenus de la position privée** (omission principale) : la position hors APU passe de +27 % à −17/−22 % du PIB ;
     à 3,44 % elle coûte ≈ −1,4 point de PIB de revenus en 2046 et **−10 points de PEN** (boule de neige comprise). C'est
     l'ordre de grandeur annoncé par D7 (≈ −1 point de revenus).
   - **Part étrangère des intérêts publics** : passer de 50 % à 55 % coûte −3,5 points de PEN 2046.
   - **Valorisation** : neutre en espérance pour le change et les prix (cumul 2016-2025 ≈ 0) [D] ; la dérive
     statistique (autres volumes, erreurs et omissions) n'est pas un comportement et ne doit pas entrer en centrale,
     mais elle signale que la PEN observée se dégrade historiquement plus vite que le solde courant (≈ −0,9 point/an).
3. **Conclusion** : −112 % est un **minorant** de la dégradation dans R2 (centrale proposée −126 %, enveloppe −99 à
   −151 %). Le chiffre n'est pas faux par omission de valorisation ; il est extrême parce que R2 combine un déficit
   commercial sans précédent et une dette publique à 212 % du PIB dont plus de la moitié est détenue à l'étranger. Avec
   le bouclage complet, le **solde courant 2046 serait d'environ −8 % du PIB** (−5,9 % dans le CSV), niveau qu'aucune
   économie avancée n'a soutenu durablement [H : jugement, pas de seuil publié vérifié ici].
4. **Effet sur les programmes** : nul tant que les flux extérieurs n'entrent dans aucune équation (comptabilité
   seule). Une rétroaction (prime de risque liée à la PEN, RNB dans la consommation) changerait les conclusions et
   relèverait d'un lot à part, avec cible externe.

---

## 4. Ce que dit la littérature (paragraphe pour la fiche)

**Consensus.** Les rendements apparents des actifs extérieurs des pays avancés dépassent ceux de leurs passifs, surtout
grâce aux investissements directs ; l'écart de revenus (« yield ») est mesurable dans les balances des paiements. Sur
1981-2008, Habib (ECB WP 1158, 2010, résumé VoxEU) estime pour les États-Unis un excès de rendement de 127 points de
base par an ; pour la zone euro, l'écart de revenus est négatif dans les années 1980 et disparaît presque après 1999 [L,
B]. Nievas et Sodano (World Inequality Lab WP 2024/14, révisé septembre 2025) trouvent que l'excès de rendement s'est
étendu aux 20 % de pays les plus riches depuis 2000, qu'il provient surtout du faible coût des passifs, et que la France
en a bénéficié sur la plus grande partie de la période, sauf dans les années 1980 et après la Grande Récession [L, B].
La Banque de France documente pour la France un écart « traditionnellement favorable » qui maintient des revenus
d'investissement positifs (+8,6 Md€ en 2025) malgré une PEN de −29,6 % du PIB, mais qui s'est fortement resserré en
2022-2024 [D, B]. **Désaccords / incertitudes.** Le différentiel en *rendement total* (plus-values comprises) est nul
ou défavorable pour la zone euro selon Habib, alors que Nievas et Sodano trouvent un privilège croissant pour les pays
riches : la conclusion dépend de la mesure (revenus seuls ou plus-values) et de la période. Pour la France, la valeur
comptable des ID sortants gonfle l'écart apparent (PEN en valeur de marché −20,7 % contre −29,6 %). **Absence de
preuve.** Aucune estimation trouvée d'une élasticité du différentiel de rendement français aux taux d'intérêt ni d'un
lien causal PEN → prime de risque propre à la France ; aucune estimation trouvée de la part prévisible des « autres
changements de volume ».

Modèles de référence (non relus dans cette mission, à vérifier avant citation) : QUEST III (Commission européenne)
rémunère les actifs extérieurs nets au taux mondial augmenté d'une prime croissante avec l'endettement extérieur ; NiGEM
(NIESR) suit actifs et passifs extérieurs bruts avec des rendements par type d'actif. **Aucune information vérifiée
trouvée** sur le traitement des revenus de la PEN dans Mésange (Insee-DG Trésor) ou Opale (DG Trésor).

---

## 5. Entrées proposées pour `labo/sources.yaml` (à verser par l'intégrateur ; non écrites ici, périmètre d'écriture limité)

```yaml
eurostat_bop_iip6_fr:
  titre: "Position extérieure (BPM6), France, annuel 2012-2025, par fonction, avec variations de change, de prix et de volume"
  producteur: Eurostat (source BdF)
  url: [data/raw/eurostat_bop_iip6_A_FR_S1_2012.json, data/raw/eurostat_bop_iip6_A_FR_S13_2012.json]
  fiabilite: A
  etiquette: F
  valeurs: "PEN 2025 −885 Md€ (−29,6 % PIB) ; ID +17,8 ; portefeuille dette −29,8 ; actifs bruts hors dérivés 324 % PIB ; passifs APU 56,9 % PIB ; cumul 2016-2025 : change −172, prix +179, autres volumes −306 Md€"
  calibre: [PEN initiale, ventilation, A/Y, g (part étrangère de la dette publique), V (valorisation)]
  limites: "valeur mixte (ID non cotés en valeur comptable) ; avoirs de réserve non publiés pour S1 (calculés en résidu) ; révisions statistiques fortes (2025 : −150 Md€ nominatif pur)"
eurostat_bop_c6_fr:
  titre: "Balance des paiements (BPM6), France, annuel 2012-2025, revenus primaires par fonction et secteur S13"
  producteur: Eurostat (source BdF)
  url: [data/raw/eurostat_bop_c6_A_FR_S1_2012.json, data/raw/eurostat_bop_c6_A_FR_S13_2012.json]
  fiabilite: A
  etiquette: F
  valeurs: "revenus d'investissement 2025 +0,29 % PIB (ID +2,53, portefeuille −1,65, autres −0,67) ; D1 +1,23 ; revenus secondaires −1,67 ; intérêts APU versés à l'étranger 38,6 Md€ (58,7 % du D41)"
  calibre: [s_i, r_P, δ, c_0, rs]
  limites: "rendements apparents = revenus / encours moyen en valeur mixte"
bdf_bdp_2025:
  titre: "La balance des paiements et la position extérieure de la France 2025 (rapport annuel)"
  producteur: Banque de France
  url: [https://www.banque-france.fr/system/files/2026-07/BDP2025_web.pdf]
  fiabilite: B
  etiquette: F
  valeurs: "PEN −29,6 % (mixte), −20,7 % (marché) ; APU −1 561 Md€ ; dette publique détenue par non-résidents 57,2 % ; revenus d'investissement +8,6 Md€ ; revenus secondaires −50,0 Md€"
  calibre: [contrôle de la PEN, P_2025, s_i (contrôle)]
  limites: "pas de série de rendements apparents publiée dans le rapport"
aft_bm_434:
  titre: "AFT, bulletin mensuel n° 434 (juillet 2026) : part des non-résidents dans la dette négociable de l'État"
  producteur: Agence France Trésor (données BdF)
  url: [https://www.aft.gouv.fr/files/medias-aft/7_Publications/7.2_BM/434_Bulletin%20mensuel%20juillet%202026.pdf]
  fiabilite: B
  etiquette: F
  valeurs: "49,8 % (12/2022) ; 53,6 (12/2023) ; 54,6 (12/2024) ; 56,1 (12/2025) ; 57,5 (03/2026), valeur de marché"
  calibre: [g (borne haute), s_i (contrôle)]
  limites: "État seulement (hors ASSO, APUL, CADES)"
habib_2010:
  titre: "Habib (2010), Excess returns on net foreign assets: the exorbitant privilege from a global perspective, ECB WP 1158"
  producteur: BCE (document de travail)
  url: [https://econpapers.repec.org/RePEc:ecb:ecbwps:20101158, https://cepr.org/voxeu/columns/exorbitant-privilege-global-perspective]
  fiabilite: B
  etiquette: E
  valeurs: "États-Unis +127 pb/an d'excès de revenus (1981-2008) ; zone euro ≈ −120 pb, écart quasi nul après 1999"
  calibre: [δ (borne)]
  limites: "zone euro agrégée, données jusqu'en 2008 ; France non isolée dans le résumé consulté"
nievas_sodano_2024:
  titre: "Nievas et Sodano (2024, rév. 2025), Has the US exorbitant privilege become a rich world privilege? WIL WP 2024/14"
  producteur: World Inequality Lab (PSE)
  url: [https://wid.world/document/has-the-us-exorbitant-privilege-become-a-rich-world-privilege-rates-of-return-and-foreign-assets-from-a-global-perspective-1970-2022-world-inequality-lab-working-paper-2024-14]
  fiabilite: B
  etiquette: E
  valeurs: "excès de rendement des 20 % de pays les plus riches en hausse depuis 2000 ; ≈ 1 % du PIB pour la zone euro ; France bénéficiaire sur la plupart de la période"
  calibre: [δ (signe, borne)]
  limites: "document de travail ; chiffres France annuels non relevés (page consultée partiellement)"
```

---

## 6. Non quantifiable avec les données disponibles

| Mécanisme | Raison | Traitement proposé |
|---|---|---|
| Effets de valorisation futurs (change, prix des actions) | non prévisibles ; espérance ≈ 0 sur 2016-2025 mais volatilité ±7 pts/an | V = 0 en centrale ; bande d'incertitude ±7 pts par an non cumulée |
| Révisions statistiques et autres volumes | pas de modèle ; −0,9 pt/an observé hors 2025 | variante S6/S7, jamais en centrale |
| Réaction du différentiel de rendement aux taux | aucune estimation trouvée pour la France | δ constant ; variantes 0 et 0,44 |
| Rétroaction PEN → prime de risque / taux souverain | aucune estimation trouvée propre à la France | hors périmètre ; lot distinct avec cible externe |
| Composition future des passifs (dette vs actions) | non modélisée | θ [H] = 0,5, variante 0 et 1 |

## 7. Questions restées sans réponse

1. Pourquoi le solde des biens et services de R2 tombe-t-il à −4 % du PIB en 2036-2040 (sans précédent) ? Quelle part
   vient de la fermeture Z attribuée à la consommation, des parts de marché, de la pénétration des importations ?
2. Rendements apparents en **valeur de marché** (ID sortants) : la BdF ne publie pas de série ; le différentiel δ
   serait plus faible. Aucune série ouverte trouvée.
3. Série longue (2015-2021) de la part des non-résidents dans la dette négociable de l'État (AFT/BdF) : non récupérée ;
   seules 2022-2026 sont relevées.
4. Écart entre la part BdF de la dette publique détenue à l'étranger (57,2 %) et le rapport Eurostat passifs APU /
   Maastricht (49,2 %) : explication par l'évaluation non confirmée par une source.
5. Traitement des revenus de la PEN dans Mésange, Opale et e-mod.fr : non vérifié ; QUEST et NiGEM cités de mémoire,
   documentation non relue.
6. Seuil de soutenabilité du solde courant ou de la PEN pour la France (FMI, External Sector Report / EBA ; seuil
   −35 % de la procédure MIP) : non vérifié dans cette mission.
7. Chiffres annuels France de Nievas et Sodano (excès de rendement en % du PIB) : page consultée partiellement.
