# Mandat Z — étape 1 : ajustement des prix et des salaires (14 déc. 2026)

Aucun changement du modèle central (non-régression p5 : écart 0,0 ; référence R2 reproduite à l'identique). Variantes par surcharges d'exécution (κ, γ, asymétrie) dans `variante_env` : aucune entrée de cache de la référence n'est modifiée.
Scripts : `z101_estimations.py` (estimations), `z102_configurations.py` (simulations), résultats dans `resultats/` (z101, z102_toutes, z103_absorption).

## 1. Audit des équations actuelles (pG2)

**Salaires (marchand, par tête)** — `m8_modele.py` l. 1213-1240 et crochet `m41_travail.dlw` :
Δln w = c + 0,528·Δln p_c + 0,004·Δln prod + γ·(u₋₁ − u*) + λ_w·[ln w − ln p_c − ln prod − Σ]₋₁ (+ SMIC)
- γ = −0,0025 par point de chômage, **calibré** (estimation libre : +0,0013, signe faux, biais de composition) ; λ_w ≈ −0,137 (cible en prix à la consommation, `cible_conso`) ; estimation 1997-2019.
- rigidité « nominale » (m41) : seule une baisse du salaire nominal est divisée par 2. **Elle ne joue jamais dans R0, R2, RD** (salaires nominaux toujours en hausse) : la variante sans asymétrie (W1) donne des résultats identiques.
- **Couplage** : le même γ fixe la réaction conjoncturelle des salaires et, via β = γ/λ_w = 0,018, le déplacement de u* des programmes (Σ/β). Modifier γ au central modifierait aussi la traduction des programmes.

**Prix de la VA (25 branches)** — l. 1270-1291 :
Δln p_va = c_b + 0,670·Δln CSU + 0,109·Δln q + λ_p·[ln p_va − θ_b ln CSU − (1−θ_b) coût du capital − marge]₋₁ + κ·écart₋₁ (hors industrie)
- κ = 0,10 (KAPPA_PRIX), par point d'écart, **branches non industrielles seulement** ; tension sur les capacités industrielles désactivée en pG2 (coefficient estimé 0,0015 ± 0,0010 par point de TUC, non significatif).
- le terme 0,109·Δln q porte sur la croissance, pas sur le niveau de l'écart : effet transitoire.

**Prix à la consommation** : prix de VA, prix d'importation (transmission 0,18 + 0,19 l'année suivante), **impôts sur les produits**.

**Pourquoi si peu de désinflation sous consolidation** (R2 contre R0, 2046 : prix +1,2 %) [D] :
1. R2 relève les impôts sur les produits de 1,3 pt de PIB : hausse directe de p_c ;
2. les salaires sont indexés à 0,53 sur p_c, impôts compris : effet de second tour haussier ;
3. la réaction des salaires au chômage (γ = −0,25 pt par point) est faible par rapport aux estimations (§2) ;
4. la pente des prix sur l'écart (κ = 0,10) ne porte que sur une partie des branches.

**Recouvrement** : pas de recouvrement mécanique (la courbe de salaire agit par le coût salarial unitaire, κ par les marges), mais les deux mesurent la même tension ; les estimations doivent être conjointes. Simulation : interaction κ × γ = −0,07 pt d'écart (quasi additif).

## 2. Synthèse bibliographique quantitative

| Relation | Source | Estimation | Période, champ | Limites |
|---|---|---|---|---|
| Salaires / chômage | Insee DT2024-20 (équation de salaire agrégée, MCO) | −0,246 pt de croissance **trimestrielle** du salaire par EQTP par point de chômage (≈ −1 pt en rythme annuel si l'écart persiste) ; −0,26 avant 1992, ≈ −0,21 après ; indexation de court terme sur l'IPC 0,56, non significative après 1994 | 1975-2018, France | pas de correction d'erreur ; pente en baisse sur fenêtres glissantes |
| Salaires / chômage | Estimation locale (z101), salaire par tête marchand, Phillips en salaire réel | −0,66 pt par point d'écart au NAWRU (t = −2,2) | 1997-2025, annuel | spécifications à correction d'erreur : γ non identifié (±0,4-0,6) ; biais de composition du salaire moyen (Δu : +1,1, t = 3,5) |
| Prix / écart de production | Banque de France (Bulletin 251/4, États-Unis) | +0,18 pt d'inflation annuelle par point d'écart | avec Covid | États-Unis |
| Prix / chômage (zone euro) | BCE, Research Bulletin 140 (2026), 168 régions | pente −0,19 (effets fixes région et temps) ; −0,10 à contrôles comparables ; −0,01 sur données nationales (Eser et al., 2020) | 1999-2023 | identification par variations régionales |
| Prix de VA / écart | Estimation locale (z101), panel 25 branches | −0,44 à +0,18 selon la période, jamais significatif (e.-t. 0,22-0,29) | 1997-2025 | pente non identifiée sur données annuelles de branches |
| Déflateur de la consommation / écart | Estimation locale | 0,13 (t = 1,7) en 1997-2019 ; 0,10 (n.s.) en 1997-2025 ; Phillips hybride 0,50 en 1997-2019 mais inertie de signe négatif | annuel | instable, 2020-2023 |
| Consolidation | Guajardo, Leigh, Pescatori (2010, FMI) | 1 % de PIB : PIB −0,43 %, chômage +0,28 pt à 2 ans ; amortis par taux, change, exportations | OCDE 1980-2009 | court terme |

Conclusions [E] : (a) la pente des prix sur l'écart se situe autour de **0,1-0,2** ; les valeurs 0,3-0,5 du test exploratoire précédent ne sont **pas** soutenues ; (b) la réaction des salaires au chômage est **2,5 à 4 fois** plus forte que dans le modèle (−0,66 à −1,0 contre −0,25 pt par point).

## 3. Données exploitables
Disponibles localement : panel 25 branches (VA, emploi, rémunérations, prix de VA, CSU, 1995-2025, Insee) ; agrégats (déflateurs consommation, PIB, importations, chômage, 1980-2025) ; écart de production et NAWRU AMECO ; TUC Insee (industrie) ; EU-KLEMS 2025. **Manquent** : salaire mensuel de base à structure constante (Dares, Acemo) pour corriger le biais de composition, inflation sous-jacente, données trimestrielles. Leur absence empêche d'identifier proprement γ dans une forme à correction d'erreur.

## 4. Spécifications testées (surcharges, références pG2)

| Code | κ prix | γ salaires | Fondement |
|---|---|---|---|
| C0 | 0,10 | −0,0025 | central actuel |
| P1 | 0,20 | −0,0025 | haut de la fourchette de la littérature des prix |
| W1 | 0,10 | −0,0025, sans asymétrie | test de la rigidité nominale |
| W2 | 0,10 | −0,0066 | estimation locale |
| W3 | 0,10 | −0,0100 | Insee DT2024-20 annualisé |
| PW | 0,20 | −0,0066 | combinaison |
| X | 0,50 | −0,0025 | test exploratoire précédent (comparaison seulement) |

## 5. Résultats (2046, écarts à la référence centrale de la même trajectoire budgétaire)

**R2, sans Z (ρ = 0)** — Z fermait 1,79 pt d'écart de production :

| Spéc. | écart de prod. | part absorbée | PIB réel | PIB nominal | prix conso | salaire réel | emploi | chômage | solde ext. | dette |
|---|---|---|---|---|---|---|---|---|---|---|
| C0 | −3,39 | 0 % | −2,8 % | −5,4 % | −1,6 % | −1,8 % | −694 k | 11,8 | −6,8 | 241 |
| P1 | −2,84 | 31 % | −2,1 % | −6,9 % | −3,0 % | −0,8 % | −711 k | 11,9 | −7,3 | 245 |
| W2 | −2,48 | 51 % | −1,8 % | −9,8 % | −4,9 % | −7,7 % | −243 k | 10,5 | −8,4 | 261 |
| W3 | −1,96 | 80 % | −1,2 % | −11,8 % | −6,5 % | −10,6 % | +39 k | 9,7 | −9,2 | 272 |
| PW | −2,00 | 78 % | −1,2 % | −11,0 % | −6,1 % | −7,0 % | −250 k | 10,5 | −8,8 | 265 |
| X | −1,73 | 93 % | −0,7 % | −9,4 % | −5,5 % | +1,0 % | −733 k | 12,0 | −8,2 | 253 |
Référence publiée (avec Z) : écart −1,60, chômage 9,8, solde extérieur −7,6, dette 203, épargne 8,9 % (15,8-15,9 % dans toutes les variantes sans Z).

**R2, avec Z (ρ = 0,2)** : Z 2046 = 4,06 (C0) ; 3,71 (P1) ; 3,48 (W2) ; 3,11 (W3) ; 3,15 (PW) % du PIB. L'intégrale continue d'accumuler tant que l'écart résiduel reste négatif : la fermeture garde l'essentiel de son niveau.

**Autres trajectoires** (part absorbée de l'écart fermé par Z, 2046) : RD — P1 29 %, W2 48 %, W3 78 %, PW 73 % ; R0 — écart quasi nul dans toutes les spécifications, dette 259-261 (neutralité sans consolidation vérifiée).

**Inflation** (R2, 2036, sans Z) : 1,55 % (C0) ; 1,32 % (W2) ; 1,18 % (W3) contre 1,64 % dans la référence ; pente implicite ≈ 0,15-0,25 pt par point d'écart, dans la fourchette de la littérature.

## 6. Lecture

1. **Le canal manquant est surtout salarial.** À pente des prix réaliste (0,1-0,2), le canal prix seul absorbe environ 30 % de l'écart ; une réaction des salaires au chômage conforme aux estimations en absorbe 50 à 80 %. La combinaison P1 + W2 est quasi additive (78 %).
2. **Cohérence économique** : W2/PW rapprochent emploi et chômage de la référence (chômage 10,5 contre 11,8 sans Z) par une baisse du salaire réel de 7 à 8 % en 2046 et une dévaluation interne (prix −5 à −6 %). C'est un mécanisme crédible en union monétaire, mais coûteux pour les salariés.
3. **Dette** : toute spécification qui remplace Z par de l'ajustement nominal **augmente** la dette (241 → 261-272 sans Z ; et même 207-228 avec Z, contre 203) : la désinflation réduit le PIB nominal et l'assiette. La dette de référence publiée (203 %) repose sur l'absence de désinflation en consolidation [D].
4. **Résidu** : avec les spécifications estimées, 20 à 50 % de l'écart fermé par Z en 2046 reste sans mécanisme (0,4 à 0,9 pt d'écart de production en R2). Non réinjecté.
5. **Limites** : γ et κ ne sont pas identifiés avec précision sur données annuelles ; l'Insee observe un aplatissement de la pente des salaires ; le biais de composition du salaire moyen n'est pas corrigé ; reproduction historique évaluée sur les équations seulement (pas de rétro-simulation dynamique) ; aucune variante n'est appliquée aux programmes.

## 7. Recommandation et arbitrages

- **κ (prix)** : conserver 0,10 ou passer à 0,20 (borne haute de la littérature). Écarter 0,3-0,5.
- **γ (salaires)** : la littérature et l'estimation locale plaident pour une réaction conjoncturelle de −0,0066 à −0,010 au lieu de −0,0025. Spécification recommandée pour la suite : **PW (κ 0,20 ; γ −0,0066)**, avec W3 en sensibilité haute.
- **Asymétrie nominale** : sans effet dans les trajectoires étudiées ; pas de changement.
- **Arbitrage A1 (à vous)** : γ sert aussi à la traduction de u* des programmes (β = γ/λ_w). γ = −0,0066 donne β ≈ 0,048, proche de la sensibilité β = 0,044 déjà publiée. Faut-il (i) découpler la réaction conjoncturelle de β (deux paramètres) ou (ii) les faire évoluer ensemble, ce qui change fortement les résultats des programmes (dette de Mélenchon notamment) ?
- **Arbitrage A2** : la dette de référence dépend de l'ajustement nominal. Une référence recalculée avec PW sans Z passerait de 203 à ≈ 265 % du PIB en 2046 à effort identique. Faut-il accepter de revoir le niveau de la référence quand la fermeture sera remplacée ?
- Aucune modification du central avant votre décision.
