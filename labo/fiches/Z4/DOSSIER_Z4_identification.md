# Dossier de travail Z4 — identification de Z et de u* (14 déc. 2026)

Document de travail (matière du rapport ultérieur, pas le rapport). Branche `z4-identification`. Architecture C1 (pAC1). Aucun changement du central.
Scripts : z401 (formulations de Z), z402 (u* → Z), z403 (tableaux). Résultats : `resultats/`.

## 1. Z : définition historique et variantes

**Historique (code `m8_modele.py`)**
- Référence : Z_t = Z_{t−1} − ρ·g_{t−1} (g : écart de production), demande ajoutée (Z_t + θ·Δpot_{t−1}) × PIB de base ; ρ = 0,20, θ = 0,75, amortissement 0. Correcteur intégral : Z ≈ ρ × somme des écarts passés ; sans borne.
- Programmes : Zdev_t = Zdev_{t−1} + ρ·(OKUN/100)·[(u − u*) − (u − u*)_réf + φ·100·ΔN_pub/PA]_{t−1}, OKUN = 1,5, φ = 0,25.
- Affectation : volume 60 % consommation / 40 % FBCF (codé en dur) ; comptes : 100 % consommation des ménages, sans revenu, soumise à la TVA.

**Formulations comparées (z401, pAC1, même effort et même base)**

| Code | Formulation | Origine |
|---|---|---|
| F0 | Z historique | refonte v2 |
| F1 | Z figé (pas de fermeture propre aux programmes) | AUD, phase 2 |
| F2 | Z vecteur cohérent (100 % consommation en volume) | AUD-11 (pH1) |
| F3 / F4 | ρ = 0,10 / 0,35 | sensibilités p5 |
| F5 | Z + réaction salariale estimée (γ −0,66, β fixé) | Z1 |
| F6 | sans Z | Z1/Z2 (B) |
| F7 | sans Z + γ −0,66 + dérive de la norme salariale ν = 0,005 | Z2 |

## 2. Résultats (2046 ; programmes en écart à la référence de la même formulation)

| | Z réf. (% PIB) | dette réf. | épargne réf. | chômage réf. (u − u*) | M dette | LP dette | P dette | M Zdev | M épargne (pt) | M chômage | M prix |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F0 | 4,06 | 202,8 | 8,9 | 9,8 (2,8) | +33,5 | +34,8 | −14,6 | −6,0 | +9,0 | +1,8 | +2,2 % |
| F1 | 4,06 | 202,8 | 8,9 | 9,8 (2,8) | −51,0 | +17,9 | +14,2 | 0 | +1,7 | −0,2 | +5,5 % |
| F2 | 4,19 | 200,3 | 8,6 | 9,6 (2,6) | +34,5 | +35,1 | −14,8 | −6,0 | +9,0 | +1,8 | +2,3 % |
| F3 ρ 0,10 | 2,34 | 222,3 | 11,9 | 10,7 (3,7) | +3,6 | +28,9 | −4,5 | −4,6 | +7,6 | +1,5 | +3,2 % |
| F4 ρ 0,35 | 5,29 | 185,8 | 6,8 | 9,1 (2,1) | +54,0 | +40,1 | −21,8 | −6,5 | +9,1 | +1,7 | +1,5 % |
| F5 | 3,48 | 218,3 | 9,8 | 9,1 (2,1) | +9,0 | +33,4 | −7,5 | −4,7 | +6,6 | +1,8 | +3,3 % |
| F6 | 0 | 241,1 | 16,0 | 11,8 (4,8) | −55,4 | +19,6 | +15,1 | 0 | +1,6 | −0,2 | +5,5 % |
| F7 | 0 | 289,2 | 15,8 | 9,0 (2,0) | −123,8 | +9,2 | +46,8 | 0 | +0,1 | +3,2 | +13,6 % |
PIB réel des programmes (F0 → F6) : Mélenchon −3,7 → −1,5 % ; Le Pen −4,6 → −3,4 % ; Philippe +2,4 → +1,5 %. Effets directs sur la dette (taux de prélèvement, dépenses directes) stables entre formulations (Mélenchon +9 à +17 ; Le Pen −8 à −10 ; Philippe −5 à −7) ; ce sont les effets induits qui changent de signe (Mélenchon +16 en F0, −67 en F6).
Valeurs complètes (2036 et 2046, consommation, emploi, salaires, recettes, dépenses, solde) : `z403_references.csv`, `z403_programmes.csv`.

**Constats**
1. F1 ≈ F6 pour les programmes : le **niveau** de Z de référence importe peu aux écarts ; c'est la fermeture propre aux programmes (Zdev) qui les détermine.
2. Les écarts de dette des programmes sont quasi proportionnels à ρ (Mélenchon +3,6 / +33,5 / +54,0 pour ρ 0,10 / 0,20 / 0,35). ρ n'est pas identifié empiriquement.
3. Zdev est imputé à la consommation des ménages sans contrepartie de revenu : chez Mélenchon, −6 % du PIB de demande « retirée » apparaît comme +9 points de taux d'épargne (miroir de l'artefact de la référence, 17 → 9 %).
4. F2 (vecteur cohérent) change peu (±1 point) : correction de cohérence à faible enjeu.
5. Sans fermeture (F1, F6, F7), la hausse de u* de Mélenchon devient inflation au lieu de chômage ; les résultats de dette sont alors dominés par le niveau des prix (cf. Z3).

**Jugement critique**
| | Cohérence économique | Identification | Stabilité | Double compte | Verdict provisoire |
|---|---|---|---|---|---|
| F0 | convergence vers le potentiel et vers u* assurée, mais par une demande fictive des ménages | ρ et θ non identifiés ; sensibilité forte | stable | non | outil opérationnel faute de mieux ; à lire comme hypothèse de convergence |
| F2 | meilleure cohérence comptable du vecteur | idem F0 | stable | non | à intégrer à F0 à terme |
| F1 / F6 | pas de convergence vers u* : contraire à la définition de u* | — | stable mais dérive nominale | non | non interprétables pour la dette |
| F5 | réaction salariale mieux fondée ; Z garde la fermeture | γ fourchette −0,40/−0,66 | stable | partiel (deux forces de rappel) | sensibilité utile |
| F7 | convergence par les prix seuls | ν non identifié | oscillations nominales | — | non crédible en l'état |
Conclusion provisoire : **Z n'est pas un résidu statistique** (il n'est estimé sur aucune donnée) : c'est une **fermeture de demande** qui tient lieu de **mécanisme de convergence** absent (vers le potentiel dans la référence, vers u* dans les programmes), avec une **imputation comptable incorrecte** (consommation des ménages). Sa formulation actuelle masque des mécanismes manquants : ajustement nominal (Z1), convergence vers u* (Z2), et sa taille dépend d'un ρ arbitraire. La formulation la plus utile à court terme reste F0 (+F2), à condition de publier ρ en sensibilité et de corriger l'imputation comptable.

## 3. u* : formules et contributions actuelles

u*_t = u_b,t + Σ_t/β, Σ = SIGMA_W·Δcoin + SMIC_ws, SIGMA_W = 1 (Mésange, imposé), β = γ/λ = 0,0183 ; forme symétrique (mécanisme travail_v1). u_b = chômage structurel exogène + effets directs des traductions.

| Programme | Mesure | Canal | Contribution 2046 (pt) |
|---|---|---|---|
| Mélenchon | SMIC +15 % | composition (coût relatif, élasticité 0,6) | +1,01 |
| | SMIC +15 % | cible WS (part permanente 0,012) | +0,65 |
| | cotisations employeurs +11 Md€ | coin 0,0097 / β | +0,53 |
| | assurance chômage +7,5 % | u_b (0,063 × 0,75) | +0,05 |
| | **total** | | **+2,24** |
| Philippe | H11 : −50 Md€ d'aides aux entreprises dont, par hypothèse [H], 25 Md€ d'allègements supprimés (cotisations +25 Md€) | coin 0,0220 / β | +1,20 |
| | RSA : −30 % d'effectifs | u_b | −0,28 |
| | **total** | | **+0,92** |
| Le Pen | immigration réduite | composition de la population active (m29) | −0,11 (progressif) |
Mesures sans effet sur u* dans le modèle : retraites (participation), 37 h (heures), emploi public (conjoncturel, via φ), point d'indice, éducation, investissement, TVA (le coin du modèle exclut les impôts sur la consommation).

## 4. Contributions à u* : réexamen

Référence empirique pour le coin : Bassanini et Duval (OCDE, 2006), 21 pays 1982-2003 : −10 pts de coin fiscal → −2,8 pts de chômage (0,28 pt par point) ; −10 pts de taux de remplacement → −1,2 pt. Le modèle (β = 0,0183) donne environ le double pour le coin ; β = 0,044 est cohérent avec cette estimation.

| Mesure | Effet structurel (u*) | Conjoncturel | Participation | Fourchette proposée (pt) | Confiance |
|---|---|---|---|---|---|
| SMIC +15 %, composition | oui : coût relatif du travail peu qualifié, persistant si le SMIC lie | oui (transition) | possible | +0,5 à +1,7 (élasticité 0,3 à 1,0 ; 0,6 central) | moyenne ; élasticités françaises à sourcer [NV] |
| SMIC +15 %, cible WS | **double compte probable** avec la composition pour la part directe (0,012 = coût direct des smicards) ; seule la diffusion au-dessus du SMIC serait additionnelle, et elle est transitoire dans le modèle | — | — | 0 à +0,65 ; recommandé : 0 | faible |
| Cotisations employeurs (Mélenchon +11 Md€) | oui (coin), incidence partiellement reportée sur les salaires à long terme | oui | — | +0,2 à +0,5 (Bassanini-Duval → β 0,044) | moyenne |
| H11 Philippe (aides −50 Md€) | dépend de la composition des aides, **non publiée** : 0 si subventions ou dépenses fiscales ; +0,5 à +1,2 si allègements (25 Md€) ; davantage si les 50 Md€ sont des allègements ciblés près du SMIC | oui | — | 0 à +1,2 (central ≈ +0,5) | faible ; asymétrie : la baisse des impôts de production n'a aucun effet sur u* |
| Assurance chômage | oui (incitations), faible | — | oui | +0,0 à +0,1 | moyenne |
| RSA −30 % d'effectifs (Philippe) | partiel (recherche d'emploi) ; une partie est de la sortie d'activité | — | **oui** | −0,3 à 0 | faible |
| Immigration (Le Pen) | non : composition statistique | — | **oui** | −0,1 (composition, à présenter séparément) | moyenne |
| TVA (Le Pen) | possible si le coin inclut les impôts sur la consommation (Layard-Nickell) ; exclu du modèle | — | — | 0 à −0,2 [NV] | faible |
Fourchettes de u* (2046) : Mélenchon **+0,8 à +2,3** (central révisé ≈ +1,3 sans le double compte SMIC et avec β cohérent avec l'OCDE) ; Philippe **−0,3 à +1,2** (central ≈ +0,3) ; Le Pen **−0,3 à 0**.

## 5. Doubles comptes et incohérences
- SMIC : composition + cible WS comptent deux fois le coût direct des salariés au SMIC (AUD-13).
- β unique pour coin et SMIC_ws, calé sur la pente de court terme (γ/λ) ; l'OCDE suggère un effet du coin moitié moindre.
- H11 : hausse des cotisations convertie en u*, baisse symétrique des impôts de production sans effet sur u*.
- Coin restreint aux cotisations et à la CSG ; TVA exclue : traitement asymétrique entre programmes.
- Effets de participation (RSA, immigration) inscrits dans u*.

## 6. Articulation u* / Z (z402, pAC1, F0)

| Mélenchon | u* | Zdev (% PIB) | dette | | Philippe | u* | Zdev | dette |
|---|---|---|---|---|---|---|---|---|
| actuel | +2,24 | −6,0 | +33,5 | | actuel | +0,92 | +2,2 | −14,6 |
| sans part WS | +1,06 | −4,3 | +7,7 | | sans part WS | −0,28 | +4,0 | −36,8 |
| sans u_b | +1,19 | −4,5 | +11,9 | | sans u_b | +1,20 | +1,8 | −9,2 |
| sans déplacement de u* | 0 | −2,8 | −13,0 | | sans déplacement | 0 | +3,6 | −31,8 |
Le Pen : +34,8 → +35,6 sans u*.
- Environ la moitié de la fermeture de Mélenchon (−3,2 sur −6,0 points de PIB) et la totalité de l'écart de dette positif sont déclenchées par ses déplacements de u* ; sans eux, Mélenchon réduirait la dette (−13). Ordre de grandeur : 19 à 21 points de dette par point de u*.
- Les effets ne sont pas additifs (somme des parts 47,5 contre 46,5 pour Mélenchon) : pas de décomposition additive de Z.
- Une meilleure identification de u* modifie donc directement le résidu Z des programmes : avec les fourchettes ci-dessus, et par approximation linéaire à vérifier par simulation, Mélenchon passerait d'environ +2 à +33 (central ≈ +14) et Philippe d'environ −38 à −9 (central ≈ −26).
- Mécanismes à identifier avant d'interpréter Z : (1) u* par mesure ; (2) vitesse de convergence vers u* (ρ, ou mécanisme Z2) ; (3) ajustement nominal (Z1) ; (4) imputation comptable neutre de la fermeture.

## 7. Recommandations provisoires
- **u*** : retirer la cible WS du SMIC (double compte) ou la limiter à la diffusion ; ramener l'effet du coin à l'ordre de grandeur OCDE (β ≈ 0,044 pour ce canal) ; mettre H11 en fourchette explicite (0 à +1,2) ; sortir les effets de participation (RSA, immigration) de u* vers la population active ; examiner l'inclusion des impôts sur la consommation dans le coin.
- **Z** : conserver F0 comme outil opérationnel, avec F2 ; publier ρ en sensibilité systématique ; corriger l'imputation de la fermeture (pas de consommation des ménages sans revenu).
- Ne pas supprimer Z avant que u* et la vitesse de convergence soient identifiés.

## 8. Prochaines étapes (ordre logique)
1. Réviser u* mesure par mesure (fourchettes ci-dessus) et simuler les bornes en F0.
2. Imputation comptable neutre de la fermeture (taux d'épargne).
3. Identifier la vitesse de convergence (ρ) sur données (dynamique du chômage après chocs de coût du travail) ; comparer à Z2.
4. Reprendre l'ajustement nominal (Z1) dans l'architecture retenue.
5. Seulement ensuite : décider d'une suppression ou d'un remplacement de Z ; flexion de la participation, puis hystérésis.
