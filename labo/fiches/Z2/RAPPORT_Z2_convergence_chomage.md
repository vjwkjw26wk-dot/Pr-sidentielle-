# Mandat Z2 — convergence du chômage effectif vers u* (14 déc. 2026)

Aucun changement du central publié : non-régression p5 = 0,0 ; pG2 reproduit (référence 202,77, Mélenchon +22,24). Nouveau mécanisme en option, désactivé par défaut (`SPEC["convergence_nu"] = 0`, `m41_travail.dlw`).
Toutes les simulations : R2 à effort central imposé, γ = −0,66, κ = 0,10, β fixé à 0,01829 (déplacements de u* des programmes inchangés, **qui restent à justifier indépendamment**). Scripts z201-z204, résultats `resultats/`.

## 1. Diagnostic du mécanisme existant

- **Chômage** : u = 1 − N/PA, N issu de la demande de travail (production = demande ; CES en heures, élasticité au coût relatif), PA exogène (sauf participation induite par l'emploi public). Aucune flexion conjoncturelle de la participation.
- **u*** : u*_t = u_b,t + Σ_t/β (m41) ; il n'intervient que dans la courbe de salaire, γ(u₋₁ − u*_t), et, dans les variantes, dans la fermeture en écart.
- **Salaires** : rappel vers la cible ln p_c + ln prod + Σ (λ_w = −0,137). Un écart u − u* persistant ne produit donc qu'un **déplacement borné** du salaire réel (γ/λ_w ≈ −4,8 % par point avec γ = −0,66), pas une pression continue : u* n'a pas la propriété de NAIRU. Vérifié en B : chez les programmes, l'écart d'inflation revient vers zéro en 2042-2046 alors que l'écart de chômage n'est fermé qu'à moitié.
- **Ce que Z impose** : dans la référence, Z ∝ Σ écarts de production (retour au potentiel) ; dans les programmes, Zdev ∝ Σ [(u − u*) − (u − u*)_réf] : un correcteur intégral de **demande** qui retire (Mélenchon) ou injecte (Philippe) de la demande jusqu'à ce que le chômage rejoigne u*. C'est lui qui transforme une hausse de u* en hausse du chômage effectif.
- **Sans Z** : une hausse de u* (Mélenchon) laisse le chômage effectif sous u* ; les salaires et les prix montent (+8 % de prix en 2046), le PIB nominal gonfle, la dette baisse fortement ; l'inverse chez Philippe. Signes et unités vérifiés : u en points, γ et ν par point et par an, effets en log.

## 2. Mécanisme proposé

**Dérive de la norme salariale** (propriété NAIRU, forme de Mésange WS-PS) :
D_t = D_{t−1} − ν·(u_{t−1} − u*_t), à partir de 2027 ; Δln w_t = [équation actuelle] − λ_w·D_t.
Tant que le chômage reste au-dessus (au-dessous) de u*, la norme salariale de long terme baisse (monte) ; la convergence passe par le coût du travail (demande de travail), les prix, la compétitivité et le revenu réel. Le mécanisme ne crée ni emploi ni demande par construction, et il respecte l'identité emploi + chômeurs = population active (vérifiée, écart nul).
Mécanismes examinés et non retenus : convergence autorégressive directe du chômage (créerait de l'emploi sans demande, ce qui viole l'identité production = demande) ; flux d'entrées et de sorties (leur vitesse propre est trimestrielle : ils fixent le chômage de flux, pas sa convergence vers u*) ; flexion de la participation (documentée par l'Insee, qui la définit comme l'arrivée de nouveaux actifs quand l'emploi s'améliore ; elle répartit l'écart entre chômage et inactivité sans ramener l'emploi vers son niveau structurel ; coefficient non extrait [NV] ; à traiter séparément) ; mobilité géographique (hors champ).

## 3. Calibration

**Vitesse empirique** (z201, AR(1) de u − u*) :

| Proxy de u* | Période | ρ | Demi-vie (ans) | IC 95 % |
|---|---|---|---|---|
| NAWRU AMECO, annuel | 1985-2019 / 1999-2019 / 1985-2025 | 0,80 / 0,81 / 0,81 | 3,2 / 3,3 / 3,2 | 1,1 à > 30 |
| Filtre HP, annuel | idem | 0,65 / 0,63 / 0,65 | 1,6 / 1,5 / 1,6 | 0,5 à 33 |
| Moyenne mobile 11 ans | idem | 0,65 / 0,62 / 0,65 | 1,6 / 1,5 / 1,6 | 0,6 à 12 |
| NAWRU interpolé, trimestriel | 1985-2019 / 1999-2019 | 0,97 / 0,96 | 6,3 / 3,8 | 1,3 à > 100 |
| HP, trimestriel | idem | 0,90 / 0,87 | 1,6 / 1,2 | 0,6 à 10 |

Lecture : 1,5 à 3 ans en central, jusqu'à 6 ans, avec des bornes hautes non identifiées. Ces vitesses sont **observées en forme réduite** : elles incluent tous les stabilisateurs (politique monétaire nationale avant 1999, BCE ensuite, stabilisateurs budgétaires, participation, migrations) et sont **biaisées vers la rapidité**, car les proxys de u* suivent eux-mêmes le chômage (filtres, hystérésis du NAWRU).

**Vitesse dans le modèle** (z202 ; choc pur de u* de +1 point en 2027, architecture B) :

| ν | 0 | 0,002 | 0,005 | 0,01 | 0,02 | 0,04 |
|---|---|---|---|---|---|---|
| Demi-vie (ans) | 9 | 8 | 8 | 7 | 6 | 5 |
| Écart restant en 2036 / 2046 (pt) | −0,47 / −0,27 | −0,41 / −0,05 | −0,32 / +0,27 | −0,16 / +0,76 | +0,14 / +1,36 | +0,75 / +1,00 |
| Prix 2040 (%) | +1,7 | +2,2 | +2,9 | +4,0 | +5,5 | +6,7 |

- Sans dérive, la boucle salaires-prix-compétitivité existante referme déjà la moitié de l'écart en 9 ans environ.
- La dérive accélère peu (lags de la compétitivité) et provoque des **dépassements** dès ν ≥ 0,005 et des oscillations au-delà de 0,02. Les demi-vies empiriques (1,5-3 ans) sont **inaccessibles par ce seul canal** sans oscillations nominales fortes.
- Fourchette retenue : **ν = 0 (lent, 9 ans) ; 0,002 ; 0,005 (central, 8 ans) ; 0,01 (rapide, 7 ans, avec dépassement)**. ν n'est pas identifié empiriquement : c'est une hypothèse encadrée par la stabilité.

## 4. Résultats (2046)

**Références** (niveaux) :

| Architecture | ν | u − u* | dette | inflation moy. 2027-46 | salaire réel / central | PIB réel / central | PIB nominal / central |
|---|---|---|---|---|---|---|---|
| A | 0 | 2,1 | 218 | 1,76 | −3,8 % | +0,3 % | −3,3 % |
| A | 0,005 | 1,2 | 241 | 1,59 | −10,0 % | +0,7 % | −8,4 % |
| A | 0,01 | 0,4 | 261 | 1,46 | −14,6 % | +1,0 % | −12,1 % |
| B | 0 | 3,5 | 261 | 1,62 | −7,7 % | −1,8 % | −9,8 % |
| B | 0,005 | 2,0 | 289 | 1,41 | −15,9 % | −0,7 % | −15,8 % |
| B | 0,01 | 0,7 | 312 | 1,25 | −21,8 % | +0,3 % | −20,1 % |

Sous consolidation, ramener le chômage vers u* par les seuls salaires et prix exige une dévaluation interne prolongée (salaire réel −16 à −22 %) qui alourdit la dette.

**Programmes** (écarts à la référence de la même configuration) :

| Arch. | ν | Programme | dette | chômage | Δu* | u − u* relatif | emploi | salaire nominal | salaire réel | prix | PIB réel | PIB nominal |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 0 | Mélenchon | −1,6 | +1,8 | +2,24 | −0,4 | −1 074 k | +7,0 % | +3,7 % | +3,3 % | −3,2 % | +2,9 % |
| A | 0 | Le Pen | +20,6 | −0,4 | −0,11 | −0,3 | −1 403 k | +0,7 % | +0,9 % | −0,2 % | −4,6 % | −4,5 % |
| A | 0 | Philippe | −2,7 | +0,9 | +0,92 | 0,0 | +144 k | +0,9 % | +1,8 % | −0,9 % | +2,3 % | +0,4 % |
| A | 0,005 | Mélenchon | −37,7 | +2,6 | | +0,3 | −1 304 k | +16,6 % | +9,7 % | +6,9 % | −2,9 % | +9,0 % |
| A | 0,005 | Le Pen | +18,8 | −0,3 | | −0,2 | −1 439 k | +2,0 % | +1,8 % | +0,2 % | −4,6 % | −3,7 % |
| A | 0,005 | Philippe | +8,9 | +0,7 | | −0,3 | +243 k | −2,8 % | −0,6 % | −2,3 % | +2,3 % | −1,9 % |
| B | 0 | Mélenchon | −82,0 | +1,1 | | −1,1 | −810 k | +16,9 % | +9,0 % | +7,9 % | −2,2 % | +11,3 % |
| B | 0 | Le Pen | +3,4 | −1,0 | | −0,9 | −1 170 k | +3,3 % | +2,5 % | +0,8 % | −3,6 % | −1,7 % |
| B | 0 | Philippe | +28,5 | +1,3 | | +0,4 | 0 | −2,9 % | −0,3 % | −2,7 % | +1,8 % | −3,0 % |
| B | 0,005 | Mélenchon | −126,2 | +3,2 | | +1,0 | −1 488 k | +32,7 % | +19,1 % | +13,6 % | −3,4 % | +19,5 % |
| B | 0,005 | Le Pen | −2,5 | −0,8 | | −0,7 | −1 240 k | +6,0 % | +4,3 % | +1,7 % | −3,7 % | −0,2 % |
| B | 0,005 | Philippe | +48,8 | +0,7 | | −0,3 | +224 k | −9,0 % | −4,3 % | −4,7 % | +2,2 % | −6,1 % |
Valeurs complètes (ν = 0,002 et 0,01, années 2036 et 2046) : `z204_programmes.csv`. Avec ν = 0,01, le classement du PIB réel s'inverse entre Mélenchon (−4,8 %) et Le Pen (−3,8 %) en B.

**Décomposition de la dette (Mélenchon, 2046)** : A ν = 0 : recettes induites −46, taux de prélèvement −28, indexation +44, dépenses directes +38, dénominateur −6. B ν = 0 : recettes induites −103, indexation +68, dépenses directes +46, taux −36, intérêts −30, dénominateur −28. Le résultat est dominé par le **niveau des prix** : recettes et dénominateur suivent le PIB nominal, la dette héritée ne suit pas.

## 5. Contrôles

- Pas de création artificielle d'emploi ou de demande : le mécanisme n'agit que par l'équation de salaire ; identité emploi + chômeurs = population active exacte ; résidu S12 en écart ≤ 0,4 pt.
- Pas de neutralisation des effets sur u* : Δu se rapproche de Δu* (Mélenchon : 1,1 → 3,2 selon ν pour Δu* = 2,24), avec dépassement pour ν ≥ 0,005.
- **Double compte en A** : Zdev et la dérive sont deux intégrateurs du même écart. En A avec ν > 0, la convergence est sur-assurée (référence u − u* → 0,4 ; dépassements chez Mélenchon et Philippe). A + ν n'est pas une configuration cohérente.
- Effets directs et indirects : l'effet direct des programmes (dépenses, taux de prélèvement) est stable entre configurations ; ce sont les effets indirects nominaux (recettes induites, indexation, dénominateur) qui changent de signe.

## 6. Interprétation et recommandation

- **B devient interprétable pour les grandeurs réelles** (emploi, chômage, PIB réel, écart u − u*) avec ν entre 0 et 0,005. Classements robustes en B : PIB réel Philippe > Mélenchon > Le Pen (sauf ν = 0,01), emploi Philippe > Mélenchon > Le Pen.
- **B n'est pas interprétable pour la dette** : les écarts (Mélenchon −82 à −160 ; Philippe +28 à +68) sont produits par 8 à 17 % de niveau de prix, avec une dette nominale fixe et des taux français qui ne répondent à l'inflation française que par la BCE (poids 0,2) et la prime liée à la dette. Il faudrait, avant usage : (i) vérifier la réaction des taux longs et de la prime de risque à un écart d'inflation persistant ; (ii) publier la dette aussi en termes réels ou en solde primaire structurel ; (iii) encadrer empiriquement les écarts d'inflation durables entre pays de la zone euro.
- **A reste la seule architecture produisant des écarts de dette modérés**, mais elle repose sur une fermeture de demande non fondée, et l'ajout de ν y crée un double compte.
- Conserver : la dérive de la norme salariale comme option expérimentale (B, ν ∈ [0 ; 0,005]) ; γ −0,66 et β découplé.
- Approfondir, dans cet ordre : (1) ancrage nominal de la dette (taux, primes, indexations) en cas d'écart d'inflation persistant ; (2) flexion de la participation ; (3) hystérésis, plus tard.
- Rappel : les déplacements de u* des programmes (Mélenchon +2,24 ; Philippe +0,92) restent la donnée la plus influente et ne sont pas justifiés indépendamment.
