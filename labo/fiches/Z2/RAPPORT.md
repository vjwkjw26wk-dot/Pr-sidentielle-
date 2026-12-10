# Chantier Z2 — Canaux de transmission et cohérence sectorielle (préparer le remplacement de la fermeture Z)

10 décembre 2026, branche `lot0`. Agent Contradicteur. Aucun fichier de `src/` modifié. Configuration :
`G.Environnement.charger("p13", "part_constante")`, `G.regime_central("R2", "centrale")`, règle budgétaire figée
(effort de la référence imposé aux variantes, comme `m23.evaluer`). Étiquettes : [D] donnée, [E] estimé, [L] littérature,
[H] hypothèse, [C] calibré, [NV] non vérifié dans ce chantier.

## 0. Résumé

1. **Sans Z, l'économie du modèle ne revient pas à l'équilibre** (Z2-01). Z gelé à la référence, un choc de demande
   publique de +1 pt de PIB laisse 94 % de l'écart de chômage au chômage structurel en place après 20 ans (rappel
   ≈ 0,4 %/an) ; Mésange 2017 le résorbe à ≈ 18 %/an (demi-vie ≈ 4 ans). Les canaux explicites ne retirent que
   0,16 pt de PIB sur 1,08 en 20 ans ; la courbe de Phillips, seule, **amplifie** l'écart (hausse du salaire réel).
2. **La référence R2 elle-même est soutenue par Z** (Z2-02) : la fermeture de la référence injecte +5,2 % du PIB de
   demande non attribuée en 2046 (R0 : +0,3 %) pour un effort budgétaire de 6,5 pts : 75 % de l'effort est restitué.
3. **E-A5 est expliqué** (Z2-03) : le résidu du bouclage des capacités de financement varie exactement de
   −Δ(intérêts publics) (choc Bund : −4,18 pour +4,14 pts) et de Zdev. Les intérêts de la dette publique ne sont reçus
   par personne.
4. **Rupture de cohérence sectorielle dans la référence** (Z2-04, Z2-05) : les importations passent de 34 % à 67 % du PIB
   en volume entre 2025 et 2046 ; 14 produits sont entièrement importés pour la demande intérieure en 2046 ; le facteur
   commun φ bute sur la borne de la dichotomie (3,0) dès 2043 (importations de Leontief < cible de 1,3 % du PIB).
5. **Canal des taux quasi nul** (Z2-06) : le crédit aux SNF suit l'Euribor (transmission de l'OAT 0,05), l'effet du taux
   réel sur la consommation est transitoire, le coût d'usage simulé est nominal alors que l'élasticité est estimée en
   réel. Choc Euribor +1 pt permanent : PIB −0,10 % à 4 ans ; choc Bund : −0,02 %.
6. **La composition sectorielle des programmes est dictée par Zdev** (Z2-10) : Mélenchon, construction −4,0 % (Z actif)
   contre +6,7 % (Z gelé) ; Zdev explique en moyenne 100 % de la variation de VA des branches (Philippe 69 %, Le Pen 27 %).
7. **Pas de double compte démontré entre Z et les canaux du chantier A** (Z2-12) : substitution (l'intégrateur Z absorbe),
   sans dépassement. Le déplacement de u* par le coin socio-fiscal est en revanche doublé pour les chocs favorables
   (Z2-09 : −2,76 pts contre −1,51 dans Mésange pour −1 pt de PIB de cotisations).

Conclusion pour la transition : réduire ρ maintenant changerait le signe de résultats publiés (dette de Mélenchon :
+10,8 pts avec Z, −39,3 sans) sans que le modèle sache revenir à l'équilibre. Il faut d'abord corriger les erreurs
comptables (Z2-03, Z2-04), la dérive des importations (Z2-05), puis construire les canaux de rappel (prix-compétitivité,
richesse réelle, taux réels) et ne réduire Z qu'une fois les profils de Mésange approchés (§4).

## 1. Canaux : équations exécutées, estimations, élasticités de long terme

Relevé automatique des équations effectivement lues par `M8.simuler` en p13 : `z201_equations.py` →
`resultats/z201_equations.md|json`. Estimation 1997-2019 (M7, annuel), erreurs HAC ou groupées par année.

| Canal | Équation implémentée (forme) | Coefficients [E] (e.-t.) | Long terme implicite | Référence |
|---|---|---|---|---|
| Salaires (W4) | Δln w = c + 0,19 Δln pc + 0,20 Δln prod + γ (u − u_base)·a + λ (ln w − ln pc − ln prod − Σ_WS)₋₁ | λ = −0,137 (0,057) ; dlpc 0,19 (0,20) ; γ = −0,0025 [C] ; a = 0,5 si u > u_base | β = γ/λ = 0,018 ; homogénéité nominale imposée | Mésange 2017 β = 0,018 [L] |
| Prix de VA (frontière) | Δln pva = 0,72 Δln CSU + 0,14 Δln q + λ (ln pva − θ_b ln CSU − (1−θ_b) ln coût K)₋₁ + κ·écart (hors ind.) | λ = −0,104 (0,030) ; κ = 0,10 [H] ; TUC : 0 (p13) | homogène | Mésange : effet du TUC [NV] |
| Consommation | Δln C = c + 0,85 Δln RDBr + λ (ln C − ln RDBr − θ_C ĝ)₋₁ − ψ_u Δu − ψ_r Δr_réel | λ = −0,218 (0,211, t = −1,0) ; ψ_u = 0,3 [H], ψ_r = 0,2 [L] | élasticité unitaire au revenu ; **aucun effet de niveau du taux réel ni de la richesse** | Mésange / FR-BDF : richesse, revenu anticipé [NV] |
| Investissement des branches | Δln I = … + 0,67 Δln q + λ ln(I/m_cu)₋₁ + 0,19 ln K₋₁ + 0,11 (ln q + θ_K ĝ)₋₁ | λ = −0,285 (0,109) | élasticité à q 0,40, au capital 0,67 → K/q élasticité 1,2 | accélérateur |
| Coût d'usage (SNF agrégé) | m_cu → exp(ε · Δln[(r + δ)/(1 − τ)]) à la vitesse λ | ε = −0,184 (lcu_1 −0,073 ± 0,024 / λ −0,395) | estimé sur r **réel** et prix relatif ; simulé avec r **nominal**, sans prix relatif (Z2-06) | Mésange : coût du capital [NV] |
| Crédit (M24) | Δr = a + βc i + βl oat − μ r₋₁ (2004-2025) | SNF : βc 0,68, βl 0,044, μ 0,93 ; ménages 0,22 / 0,17 / 0,43 | OAT → SNF 0,05, ménages 0,39 ; Euribor → 0,73 / 0,50 | — |
| BCE (M24) | i = 0,73 i₋₁ + 0,39 π_ZE + 0,30 écart_ZE, France = 20 % | [E] 1999-2019 | — | — |
| Exportations | Δln X = 0,0018 + 0,71 Δln DM − 0,59 Δln(px/pw) | 0,71 (0,09) ; −0,59 (0,17) ; ECM λ = −0,25 (t = −1,6), non retenue | effet de niveau permanent, **pas de rappel des parts de marché** | Mésange 0,73 (LT, agrégé) [L, m23] |
| Importations | ECM : Δln M = 1,46 Δln D − 0,11 Δln(pm/p) − 0,66 [ln M − 1,37 ln D + 0,16 ln(pm/p)]₋₁ + 0,0039 t | λ = −0,66 (0,15) ; prix LT −0,16 (t = −1,5) | élasticité à la demande **1,37** + tendance **+0,6 %/an** | Mésange −0,35 (prix, LT) [L] ; ThreeME : Armington par produit [NV] |
| Transmission pm → prix | ajustement partiel θ = 0,49 | [E] 1998-2024 | complète | — |
| Fermeture des variantes | Zdev_t = Zdev_{t−1} + ρ·OKUN·g_{t−1}, g = (u − u*) − (u − u*)_réf | ρ = 0,10 [C sur Mésange], OKUN 1,5 | intégrateur : écart nul à long terme par construction | — |

Écarts documentation / code relevés : (i) coût d'usage nominal en simulation, réel à l'estimation (Z2-06) ; (ii) le
dictionnaire `lr` des équations de salaire et de prix de VA publie les valeurs de la v0.9 (indexation 0,53, λ = −0,10 ;
transmission 0,67, λ = −0,12) et non celles des équations exécutées (W4 : 0,19, −0,137 ; frontière : 0,72, −0,104) ;
(iii) l'anticipation θ (THETA_ANTICIPATION) n'agit que dans la référence, jamais dans les variantes (Z_dem écrasé).

### 1.1 Vitesse de retour par canal (chocs simples)

Méthode (`z202_canaux_chocs.py`) : « Z gelé » = `Exogenes.gel["Z"]` fixé au Z de la référence (option v0.9 existante ;
le test `test_z_gele_equivaut_a_pZ0` montre l'identité à 1e-9 avec la configuration pZ0 du chantier Z1). Canaux coupés
par paramètres alternatifs dès 2027, **dans la référence et dans la variante** : commerce (élasticités-prix X et M = 0),
Phillips (γ ≈ 0, κ = 0), taux (ψ_r = 0, lcu = 0). Indicateur g = (u − u*) − (u − u*)_réf, la grandeur intégrée par Z.

| Choc (2027, permanent) | Lecture | pic g (année) | g_2046 / pic | PIB 2028 | 2031 | 2036 | 2046 | prix 2036 | Zdev 2046 (% PIB) |
|---|---|---|---|---|---|---|---|---|---|
| G +1 pt PIB | Z actif | −1,19 (2029) | 0,30 (demi-vie 11 ans) | +1,22 | +0,75 | +0,20 | −0,21 | +0,66 | −2,27 |
| | Z gelé, tous canaux | −1,34 (2032) | 0,94 | +1,33 | +1,23 | +1,04 | +0,92 | +0,81 | 0 |
| | aucun canal | −1,37 (2035) | 0,95 | +1,35 | +1,29 | +1,21 | +1,08 | −0,02 | 0 |
| | commerce seul / Phillips seul / taux seul | — | 0,95 / 0,99 / 0,91 | | | | +1,07 / +1,35 / +1,02 | | 0 |
| | Mésange 2017 (dépense générique) [E, B] ; 2028 = 2 ans, 2031 = 5 ans, 2036 = 10 ans | −0,67 (3 ans) | ≈ 0,3 à 10 ans | +1,06 | +0,86 | +0,53 | +0,16 (LT) | +1,88 (10 ans) | — |
| Cotisations employeurs −1 pt PIB | Z actif | +2,76 (2027) | 0,30 | +1,14 | +2,31 | +2,63 | +2,78 | −1,43 | +3,60 |
| | Z gelé, tous canaux | +2,76 (2027) | 0,72 | +0,85 | +1,39 | +1,51 | +1,37 | −1,75 | 0 |
| | Mésange 2017 [E, B] | u* −1,51 (LT) | — | +0,55 | +0,97 | +1,29 | +1,73 (LT) | −1,32 (10 ans) | — |
| Bund +1 pt | Z actif / gelé | +0,01 / +0,02 | — | −0,02 | −0,02 | −0,01 / −0,02 | −0,01 / −0,02 | −0,01 | +0,03 |
| Euribor +1 pt | Z actif | +0,10 (2047) | croissant | −0,08 | −0,10 | −0,08 | −0,07 | −0,05 | +0,20 |
| | Z gelé (taux seul) | +0,18 (+0,25) | croissant | −0,08 | −0,11 (−0,12) | −0,12 | −0,17 (−0,22) | −0,06 | 0 |
| | repère E-B1 (Mésange, FR-BDF) | | | | −0,2 à −0,5 (3-5 ans) | | | | |
| Demande mondiale +1 % | Z actif / gelé | −0,16 / −0,23 (2047) | croissant | +0,11 / +0,12 | +0,09 / +0,11 | +0,05 / +0,10 | +0,24 / +0,32 | +0,04 | −0,16 |

Comparabilité : les variantes de Mésange sont à taux réels et change constants ; ici la BCE (poids 20 %) et la prime réagissent, ce qui devrait accélérer le retour, pas le ralentir.

Lecture : aucun canal explicite ne produit de demi-retour avant 2046 ; Z actif ne le produit qu'en 5-11 ans et
sur-corrige (choc G : PIB −0,21 % en 2046, sous Mésange). La vitesse du « Z gelé, tous canaux » (≈ 0,4 %/an pour G,
1,7 %/an pour les cotisations) est 10 à 50 fois plus faible que celle de Mésange (≈ 18 %/an pour G). Mécanismes :

- **Prix** : +0,81 % en 10 ans pour un écart de chômage de −1,3 pt (Mésange +1,88 % à +2,25 % à 10 ans). La cible
  salariale W4 (salaire réel de consommation) fait monter le salaire réel (+0,74 % en 2046), ce qui soutient la
  consommation (+0,79 %) : la courbe de Phillips seule augmente le PIB de 2046 de +0,27 pt.
- **Compétitivité** : l'élasticité-prix des exportations (−0,59) n'agit que sur les variations de prix (pas de rappel),
  celle des importations est de −0,16 ; exportations −0,50 % en 2036. Le canal ne compte qu'en interaction avec les
  prix (−0,36 pt de PIB en 2046).
- **Taux** : choc Bund : crédit SNF +0,05 pt, ménages +0,39 → PIB −0,02 % ; choc Euribor : crédit SNF +0,75 pt, FBCF
  −0,6 % à 4 ans, −1,45 % en 2046, consommation −0,15 % (transitoire par construction).
- **Effets budgétaires (règle figée)** : Bund +1 pt → dette +32 pts en 2046 ; Euribor +1 pt → +24 pts ; cotisations
  −1 pt → +24 pts (Z gelé) contre +4,8 (Z actif) ; G +1 pt → −0,6 pt (Z gelé) contre +13,5 (Z actif). **Le signe de
  l'effet sur la dette d'une dépense non financée dépend de Z.**

## 2. Doubles comptes et incohérences comptables

### 2.1 Bouclage des capacités de financement (E-A5) — `z203_bouclage.py`

Résidu = CF ménages + CF SNF + solde APU − solde extérieur (% du PIB), qui devrait égaler −(CF S12 + ISBLSM), stable.

| Référence | 2024 | 2026 | 2031 | 2036 | 2041 | 2046 |
|---|---|---|---|---|---|---|
| R0 : résidu | −1,98 | −1,01 | −2,22 | −3,99 | −7,06 | −10,66 |
| R0 : intérêts APU | 1,96 | 2,59 | 4,53 | 6,44 | 9,20 | 13,79 |
| R2 : résidu | −1,98 | −1,01 | −1,76 | −1,85 | −2,32 | −1,53 |
| R2 : intérêts APU / Z (% PIB) | 1,96 / −0,25 | 2,59 / −0,37 | 4,37 / 0,58 | 5,68 / 1,90 | 7,00 / 3,50 | 8,82 / 5,16 |

R0, 2024-2046 : résidu = 1,70 − 0,98 × intérêts + 1,72 × Z (R² = 0,98). En R2 le résidu paraît stable parce que
la hausse des intérêts (−6,2 pts) est compensée par la hausse de Z (+5,5 pts) : **deux erreurs qui se compensent**.

Preuves par variantes (écart à la référence R2, 2046) : Bund +1 pt : Δrésidu −4,18 pour Δintérêts +4,14 (Zdev 0) ;
G +1 pt, Z gelé : −0,21 pour +0,19 ; G +1 pt, Z actif : −2,72 = −0,95 (intérêts) − 1,77 (Zdev −2,27 % du PIB de base).
Sources du résidu : (1) intérêts publics versés à aucun secteur (≈ 100 %, démontré) ; (2) Z (demande sans dépense
d'agent ; ≈ 0,8 pt par point de Zdev en valeur) ; (3) S12 et ISBLSM non modélisés (niveau constant ≈ −1 à −2 pts) ;
(4) écart φ (Z2-04, ≈ 1,3 pt en 2046). Sociétés financières : M21 reçoit des intérêts sur un taux apparent propre, non
reliés aux intérêts publics.

### 2.2 Doubles comptes recherchés

| Hypothèse de double compte | Test | Résultat |
|---|---|---|
| Fermeture Z + anticipation θ + revenu permanent (chantier A) | `z207_doubles_comptes.py` : productivité +1 %, options A on/off × Z actif/gelé | **Non démontré.** θ n'agit pas dans les variantes. Avec Z actif, A remplace 15 % de Zdev (0,80 contre 0,94 en 2046) sans dépassement (g reste > 0) : substitution. Le niveau de long terme ne dépend pas des canaux A tant que l'intégrateur est actif. En Z gelé, A ne réduit l'écart que de 0,58 à 0,45 pt. |
| Population active + canal A | même script | Choc `outils_e` sans `pa_base` : canal A **inactif** (offre exogène nulle) ; les programmes (m25/m30) posent pa_base. Limite des outils de test. |
| Prime souveraine + taux privés | lecture de M24 | Pas de double compte : la prime passe au crédit par l'OAT (0,05 SNF, 0,39 ménages à long terme) ; le terme de solde de la prime (−13,7 pb/pt) et la pente dette sont appariés (même estimation). |
| Productivité π + capital humain M36 | cartographie, M8 | M36 non branché au cœur : non testable. Risque futur si π (choc d'efficience) et la composition du travail (EU KLEMS, déjà nette dans la PGF) sont tous deux ajoutés. |
| Cotisations : choc_salaire + coin WS | lecture | Pas de double compte : choc_salaire est l'effet de court terme, coin_socio_fiscal la cible ; mais u* déplacé de Σ/(β·0,5) (Z2-09). |

## 3. Cohérence sectorielle (programmes et référence) — `z204`, `z205`, `z206`

### 3.1 Référence p13 R2 (2025 → 2046)

- Importations / PIB en volume : 0,34 → 0,40 (2031) → 0,48 (2036) → 0,67 (2046) ; observé 0,24 (2000) → 0,34 (2019).
- φ : 0,97 → 1,68 (2036) → 3,00 (borne) de 2043 à 2047 ; 14 produits à part importée de 100 % en consommation et en
  consommations intermédiaires en 2046 (A03, C13-15, C20, C21, C22, C24, C26, C27, C28, C29, C30, C31-32, H50, H51).
- Emploi par branche : −64 % (chimie C20), −67 % (bois-papier C16-C18), −54 % (C22-C23), −50 % (agriculture), +58 %
  (machines C28), +57 % (eau-déchets E).
- TUC implicite (M8._tuc) : C28 90 → 131 %, C31-C33 85 → 108 %, C29-C30 87 → 102 %, C19 70 → 17 %, C16-C18 76 → 38 % ;
  sans effet sur les prix (tension_prix = "aucune"), les importations (MU_IMPORT = 0) ou l'investissement.
- Capital/production : +56 % (énergie D), +50 % (finance K), −56 % (industries extractives B), −41 % (C20) ; I/K < δ
  (désinvestissement net) en 2046 pour A, B, C10-C12, C16-C18, C22-C23, H, J.

### 3.2 Programmes (écart à la référence, 2046)

| Programme | Lecture | PIB % | chômage pt | prix % | dette pt | Zdev % PIB | capital % | VA industrie % | énergie % |
|---|---|---|---|---|---|---|---|---|---|
| Mélenchon | Z actif | −4,19 | +1,46 | +3,10 | +10,8 | −8,85 | −4,20 | −2,21 | −3,61 |
| | Z gelé | −0,25 | −1,69 | +4,75 | −39,3 | 0 | −3,57 | −1,76 | −0,95 |
| Le Pen | Z actif | −3,22 | −0,77 | −0,57 | +17,0 | −0,48 | +0,14 | −0,13 | −0,76 |
| | Z gelé | −2,97 | −0,90 | −0,58 | +17,1 | 0 | +0,23 | −0,04 | −0,57 |
| Philippe | Z actif | +1,33 | +2,34 | −0,04 | +13,3 | +1,22 | +0,28 | +0,25 | +0,43 |
| | Z gelé | +0,80 | +2,74 | −0,20 | +18,4 | 0 | +0,12 | +0,16 | +0,07 |

Branches (détail : `resultats/z204_branches.md`) : aucune branche en dépassement de capacité imputable à un programme
(|ΔTUC| ≤ 5 % sauf C13-C15 Mélenchon 2031), aucune variation > 15 %. Mais : (i) chez Mélenchon, Zdev explique 100 %
(moyenne pondérée) de la variation de VA : construction −4,0 % (Z actif) contre +6,7 % (Z gelé), hébergement-restauration
−8,5 contre +0,5 ; (ii) cinq branches manufacturières varient **exactement** comme les exportations (−1,6732 %) parce
que leur production ne sert plus la demande intérieure (Z2-05) ; (iii) Mélenchon : prix de VA +3 à +7 % et capital −3 à
−7 % dans toutes les branches avec Z actif ; (iv) consommations intermédiaires : cohérentes par construction (Leontief
aux coefficients techniques de 2022 fixes, sans substitution énergie / prix relatifs), M38-M39 non branchés au cœur
(énergie calculée ici a posteriori avec les intensités 2022 [D]).

## 4. Plan de transition chiffré

Principe : ne réduire ρ que lorsque, Z gelé, les chocs standards reproduisent les profils de Mésange dans une tolérance
donnée et que Z est publié avec chaque résultat. Ordre (chaque étape = option désactivée par défaut, nouvelle
configuration, non-régression p5 et p13) :

| Étape | Mécanisme | Données ouvertes / estimation | Critère de validation | Effet attendu |
|---|---|---|---|---|
| 0a | Intérêts publics versés aux détenteurs (ménages, S12, reste du monde) | Banque de France / Agence France Trésor : part des non-résidents [NV : vérifier l'accès réseau] ; Eurostat `nasa_10_f_bs` (détention par secteur) | Résidu E-A5 stable (±1 pt) en R0 et variantes ; `test_Z2_A2` passe | revenus des ménages et solde extérieur corrigés de 2 à 14 pts de PIB d'ici 2046 |
| 0b | Borne de φ : dichotomie élargie ou alerte ; Z publié (niveau, part du PIB) dans toutes les sorties | — | `test_Z2_B1` passe ; φ jamais saturé | identité PIB = emplois |
| 1 | Importations : demande décomposée par emploi final (contenus TES), tendance de pénétration ramenée à une convergence (part importée plafonnée par produit), élasticité-prix −0,35 [L Mésange] avec variante 0,16 [E] | Eurostat `naio_10_cp1700` (TES 2010-2022), comptes trimestriels Insee | M/PIB 2046 dans la tendance 2000-2019 prolongée (≤ 0,45) ; aucun produit saturé ; backtest 2000-2019 (M22, conditionnel) non dégradé | relève la demande intérieure servie, réduit le besoin de Z dans la référence |
| 2 | Exportations à correction d'erreur (parts de marché, élasticité-prix LT ≈ 0,6-0,7 en niveau) ; par produit à terme (Armington, ThreeME [NV]) | Eurostat `nama_10_exi`, demande mondiale FMI WEO (M22) | Mésange : ΔX/Δpx ≈ −0,7 à long terme ; choc G : prix +1,5 à +2,5 % à 10 ans | rappel par la compétitivité |
| 3 | Consommation : effet de richesse réelle (patrimoine financier net des ménages, érodé par l'inflation) et taux réel en niveau ; ré-estimation de λ (actuellement t = −1,0) | Insee comptes de patrimoine (open data), Eurostat `nasa_10_f_bs` | PIB du choc G : +0,5 à +0,6 % à 10 ans (Mésange 0,53-0,57) Z gelé ; demi-vie de g 3-6 ans | rappel nominal (Pigou) indispensable en union monétaire |
| 4 | Taux : coût d'usage en réel et prix relatif (comme l'estimation) ; crédit SNF avec spread OAT / Euribor ré-estimé (contrainte de transmission LT ≥ 0,5) ; choc de politique monétaire standard (Euribor + courbe) | BCE MIR (data.ecb.europa.eu) [NV accès] ; Insee | Euribor +1 pt : PIB −0,2 à −0,5 % à 3-5 ans (E-B1) ; `test_Z2_C1` passe | rend la règle de la BCE et la prime actives |
| 5 | Salaires : cohérence de l'asymétrie dans u* (pente symétrique pour les chocs favorables) ; prix : TUC dans les prix de l'industrie et goulots sur les importations (MU_IMPORT) | Insee enquête TUC (M7.tension_capacites) | cotisations −1 pt : u* −1,4 à −1,6 pt (Mésange) ; TUC ∈ [60 ; 100] % | supprime la surestimation des chocs de coin |
| 6 | Réduction de ρ : 0,10 → 0,05 → 0 (Z « résiduel mesuré ») ; puis Z de la référence remplacé par un ancrage explicite (règle de la BCE, solde extérieur) | — | Aux étapes 1-5 validées : écart aux profils de Mésange < 30 % aux horizons 3, 5, 10 ans pour G, cotisations, TVA, population active ; |Zdev| < 0,5 % du PIB à 10 ans pour les chocs standards ; backtest 2000-2019 avec ρ = 0 : erreur de niveau du PIB à 5 ans ≤ celle avec Z | Z ne porte plus de résultat |

Estimations à mener (données ouvertes, 1997-2019 puis 2023-2024 hors échantillon) : équation d'exportations en niveau
avec demande FMI (M22) ; importations par composante de demande ; consommation avec patrimoine net ; crédit SNF en spread.
Chaque nouvelle élasticité est confrontée à Mésange [L] et reste [E] avec son erreur-type ; aucune n'est calée sur un
résultat de programme.

## 5. Non quantifiable avec les données disponibles

- Effet de compétitivité hors prix et de spécialisation (qualité, gamme) : non identifié sur données annuelles agrégées ;
  traité en scénario (tendance de parts de marché, constante de l'équation d'exportations).
- Comportement de la BCE face à un choc spécifiquement français au-delà de la règle estimée (poids 20 %) : convention.
- Élasticités d'Armington par produit (ThreeME) : non vérifiées dans ce chantier [NV] ; borne seulement.
- Détention de la dette publique par secteur en projection : hypothèse de parts constantes à documenter.
- Capacités de production hors industrie (pas d'enquête TUC) : non mesurables ; seule la cohérence K/Q est contrôlable.

## 6. Limites de ce chantier

- Coupure des canaux par paramètres alternatifs : la référence est simulée avec les mêmes coupures (écarts propres), mais
  l'ancrage des termes de rappel (`Exogenes.ancrage`) crée une rupture de niveau commune en 2027 ; les écarts restent
  valides au premier ordre (non-linéarités non mesurées).
- La coupure de Phillips utilise γ = −1e-7 (β = γ/λ divise le déplacement de u*) : les chocs de coin socio-fiscal ne
  sont pas simulés sans Phillips.
- Backtest 2000-2019 sans Z non exécuté (M22, phase31/backtest.py) : à faire à l'étape 6.
- Le code de M8 était modifié en parallèle par le chantier Z1 (option `fermeture_variantes`) ; les résultats ont été
  obtenus avec les options Z1 à leur défaut (« z »), vérifié par l'identité Z gelé = pZ0 à 1e-9.

## 7. Tests

`tests/test_Z2_canaux.py` (≈ 50 s) : 2 tests passent (Z gelé : Zdev nul et aucun effet avant 2027 ; équivalence avec
pZ0), 5 anomalies en `xfail(strict=True)` : Z2-A1 (pas de retour sans Z), Z2-A2 (intérêts publics), Z2-B1 (φ borné),
Z2-B2 (pénétration des importations), Z2-C1 (transmission OAT → crédit SNF).

## 8. Fichiers créés (aucun fichier existant modifié)

- `labo/fiches/Z2/RAPPORT.md`
- `labo/fiches/Z2/z201_equations.py` → `resultats/z201_equations.md`, `z201_equations.json`
- `labo/fiches/Z2/z202_canaux_chocs.py` → `resultats/z202_canaux.md`, `z202_canaux.json`, `z202_log.txt`
- `labo/fiches/Z2/z203_bouclage.py` → `resultats/z203_bouclage.md`, `z203_bouclage.json`
- `labo/fiches/Z2/z204_branches_programmes.py` → `resultats/z204_branches.md`, `z204_branches.csv`, `z204_branches.json`
- `labo/fiches/Z2/z205_reference_branches.py` → `resultats/z205_reference_branches.md`, `z205_reference_branches.json`
- `labo/fiches/Z2/z206_phi_borne.py` → `resultats/z206_phi_borne.json`
- `labo/fiches/Z2/z207_doubles_comptes.py` → `resultats/z207_doubles_comptes.md`, `z207_doubles_comptes.json`
- `tests/test_Z2_canaux.py`
- `labo/propositions/registre_Z2.yaml` (entrées Z2-01 à Z2-12)
