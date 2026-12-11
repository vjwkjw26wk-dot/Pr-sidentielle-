# Consolidation C — synthèse de la configuration candidate pC5 (11 décembre 2026)

pC5 = p13 + C1 (comptes) + travail_v1 (C2) + commerce_v1 (C3) + finance_v1 (C4) + calage de référence sans les
exportations. p13 reste la référence ; pC1 à pC5x restent disponibles (traçabilité). Rapports détaillés :
`labo/fiches/C2|C3|C4/RAPPORT.md`, résultats : `labo/fiches/C/resultats/c5_reference.md`, `c5_variantes.csv|md`,
`c5x.log`. Tous les chiffres : prime souveraine centrale, R2 sauf mention, effort de la référence imposé aux variantes.

## 1. Historique des corrections et des choix de calibration

| Étape | Correction / mécanisme | Statut | Paramètres |
|---|---|---|---|
| C1 | Variation de la charge d'intérêts APU versée aux détenteurs : 50 % non-résidents, 17 % ménages (un an de retard) | [A] | parts BdF/AFT, assurance-vie |
| C1 | Borne du facteur commun des parts importées φ : 3 → 6, signalement `phi_en_butee` | correction | — |
| C1 | Clé du cache de la référence : options C et empreinte du code des mécanismes (pC1-pC4 réutilisaient le calage de p13) | correction | — |
| C2 | u* symétrique (l'asymétrie doublait l'effet des baisses de coin : −2,93 pt contre −1,51 Mésange) | correction | β = 0,018 [L] |
| C2 | Pression salariale sur u − u* endogène ; asymétrie réservée aux baisses de salaire nominal | **interprétation, à arbitrer** | γ, λ, ASYM inchangés ; γ non identifié sur 1997-2024 |
| C3 | Exportations à correction d'erreur : élasticités demande 1, prix −0,73 | [L] Mésange ; λ = −0,25 [H] | |
| C3 | Importations : κ = 1, élasticité-prix −0,35, tendance de pénétration amortie (demi-vie 10 ans) | [L] / [H] | estimation −0,27 (0,14) |
| C4 | Patrimoine des ménages, effet de richesse financière 0,02 (estimé 0,027), immobilier 0 (estimé négatif) | [E/L] | |
| C4 | Taux réel en niveau dans la consommation, coût d'usage réel, transmission des taux ré-estimée (BCE 2003-2025), logement sensible au taux (crochet dIm) | [E] / [L, NV] | ε logement 3 %/pt |
| C5 | Référence : l'écart de croissance à la cible n'est plus comblé par les exportations, seulement par la FBCF (coef. 2,4) | choix (principe de Jean) | [H] |
| C5 | Z conservé (ρ = 0,10) : les critères de réduction ne sont pas remplis (§4) | décision provisoire | |

## 2. Référence p13 / pC5

| | p13 R0 2046 | pC5 R0 2046 | p13 R2 2036 / 2046 | pC5 R2 2036 / 2046 |
|---|---|---|---|---|
| Dette (% PIB) | 261 | 265 | 152 / 201 | 157 / 219 |
| Intérêts (% PIB) | 13,8 | 14,3 | 5,7 / 8,8 | 5,9 / 10,1 |
| Chômage (%) | 7,0 | 6,8 | 9,2 / 9,7 | 9,0 / 9,3 |
| Importations / PIB (vol.) | 0,66 | 0,45 | 0,48 / 0,67 | 0,42 / 0,46 |
| Exportations / PIB | 0,63 | 0,37 | 0,47 / 0,65 | 0,36 / 0,38 |
| FBCF / PIB | 0,24 | 0,29 | 0,24 / 0,24 | 0,28 / 0,29 |
| Solde extérieur (% PIB) | −5,3 | −15,8 | −1,1 / −5,8 | −8,8 / −14,5 |
| Z de référence (% PIB) | +0,3 | +0,1 | +1,7 / +4,4 | +1,8 / +4,5 |
| Résidu de bouclage des secteurs (pts PIB) | −10,7 | −5,3 | −1,9 / −1,5 | +0,3 / +0,4 |

Règle d'or D (référence, 2046) : p13 dette 154 %, effort 15,2 pts, chômage 13,8 % ; pC5 174 %, 15,2 pts, 13,4 %.
Avec l'ancien calage (pC5x) : solde extérieur R2 2036 / 2046 −4,9 / −10,7 %, FBCF/PIB 0,25 / 0,26 ; les écarts des
programmes changent de moins de 1 pt de dette (Mélenchon +5,5 contre +4,8) : le choix du calage touche la
référence, pas les comparaisons.

## 3. Programmes et chocs, 2046 (écarts à la référence de la même configuration)

| Variante | PIB % p13 → pC5 | Emploi (k) p13 → pC5 | Dette (pts) p13 → pC5 | Zdev (% PIB) p13 → pC5 |
|---|---|---|---|---|
| Mélenchon | −4,19 → −4,17 | −1 078 → −1 192 | +10,8 → +4,8 | −7,6 → −5,1 |
| Le Pen | −3,22 → −3,36 | −1 073 → −1 104 | +17,0 → +17,5 | −0,4 → −0,4 |
| Philippe | +1,33 → +2,98 | −213 → +229 | +13,3 → +5,4 | +1,1 → +2,3 |
| Productivité +1 % | +0,58 → +0,69 | −64 → −18 | +1,1 → 0,0 | +0,7 → +0,5 |
| Population active −1 % | −0,90 → −1,15 | −216 → −306 | −2,0 → −0,2 | −1,3 → −1,0 |
| Demande mondiale +1 % | +0,24 → +0,02 | +53 → +13 | −2,4 → −3,1 | −0,1 → −0,2 |
| Consommation publique +1 pt de PIB | −0,23 → −0,52 | +130 → +19 | +14,4 → +15,1 | −2,1 → −1,8 |

Repères Mésange (10 ans) : productivité PIB +0,61 % ; population active −1 % : PIB −0,88 % à 19 ans.

## 4. Z : évolution et part expliquée

- Ampleur de Zdev en 2046, pC5 / p13 : Mélenchon 66 %, productivité 70 %, population active 74 %, consommation
  publique 85 % ; Philippe 217 % (le u* plus bas de C2 crée un écart à combler) ; Le Pen inchangé.
- Part de l'effet sur le PIB due à Z (comparaison avec Z = 0 pour les variantes) : Mélenchon 94 % (p13) → 61 % (pC5) ;
  productivité 55 % → 33 % ; population active 57 % → 55 %.
- Réduction testée (pC5, 2046) — dette Mélenchon / Philippe / productivité : ρ = 0,10 : +4,8 / +5,4 / 0,0 ; ρ/2 :
  −15,1 / +13,6 / +1,9 ; borne 0,5 % : −37,2 / +18,5 / 0,0 ; Z = 0 : −44,5 / +25,5 / +4,7. Sans Z, l'écart au
  chômage structurel subsiste (population active −1 % : −0,55 pt en 2046 ; consommation publique : −1,06 pt).
- Critères de réduction (Z2 §4) : |Zdev| < 0,5 % du PIB à 10 ans → rempli pour la productivité seulement ; profils
  Mésange à moins de 30 % → rempli pour la productivité, pas pour la population active (PIB −1,15 contre −0,88) ni la
  demande mondiale (PIB +0,02 contre ≈ +0,2). **Décision : ρ maintenu à 0,10 dans pC5** ; Z est publié avec chaque
  résultat (colonne Zdev).

## 5. Décisions qui reviennent à Jean (effets politiques importants)
1. **Asymétrie salariale (C2)** : réservée aux baisses de salaire nominal (pC5) ou appliquée dès que u > u_b (p13).
   Repères 2046 (dette, pts) : sans C2, Mélenchon +29 (pC3) et +10 (pC4) ; avec C2 seul −5 (pC2) ; ensemble +4,8
   (pC5). Philippe : +13 sans C2, +5,4 en pC5. Une variante pC5 sans l'interprétation C2 reste à chiffrer.
2. **Réduction de Z** : à ρ/2, Mélenchon passe à −15 pts de dette et Philippe à +14 ; tant que les canaux explicites
   ne referment pas l'écart, la fermeture choisie fixe le signe de certains résultats.

## 6. Anomalies restantes, par importance
1. **La référence repose sur des fermetures** : Z de référence +4,5 % du PIB (R2) et +10,4 % (règle D) en 2046 ;
   chômage de référence 9,3 % (R2) et 13,4 % (D) contre u* 7 % ; la consolidation budgétaire n'est pas absorbée.
2. **Solde extérieur de référence invraisemblable** : −14,5 % du PIB en 2046 (pC5, R2), dont ≈ 5 pts d'intérêts versés
   à l'étranger (dette > 200 %) et le reste en commerce (exportations sans gain de parts de marché, importations qui
   montent). À traiter avec la demande mondiale et la compétitivité hors prix de la référence.
3. **Canaux de retour à l'équilibre encore trop faibles** : demande mondiale (PIB 10 fois plus faible que Mésange),
   taux (multiplicateur ≈ −0,1 contre −0,2/−0,5), éviction de la dépense publique au-delà de 100 % avec Z.
4. **Z vise le chômage total** (emplois publics compris) : éviction excessive de la dépense publique (L2-03c).
5. **13 produits importés à 100 %** (Leontief, P2 de C3) ; `phi_impose` court-circuite commerce_v1 en
   réindustrialisation.
6. **Bouclage des secteurs** : intérêts versés aux sociétés financières non modélisées ; résidu −5 pts de PIB en R0 2046.
7. **Paramètres non identifiés sur données françaises** : pente de Phillips, retour des parts de marché, effet du taux
   sur le logement [NV] ; repose sur Mésange.
8. **Traduction du programme Philippe** : hausse de coin socio-fiscal de 2,2 % à vérifier (Z1).

## 7. Tests et validations réalisés
- Non-régression v4.0 (p5) : écart 0,0 après chaque étape ; `test_lot0`, `test_non_regression_programmes`,
  `test_C2_travail` (10), `test_C3_commerce` (10 + 1 xfail), `test_C4_finance` (9), `test_Z1_fermeture`, `test_P_pensions`.
- Rétrosimulation 2000-2019 du commerce (C3) ; estimations françaises : Phillips (non identifiée), transmission des taux
  (BCE 2003-2025), effet de richesse (Eurostat 2000-2024), élasticités du commerce.
- Chocs comparés à Mésange 2017 : cotisations, population active (C2), dépréciation, demande mondiale, efficience (C3),
  taux (C4).
