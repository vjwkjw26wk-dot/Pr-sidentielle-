# D8 — Audit approfondi de la cohérence économique (13 déc. 2026)

Mandat de Jean (13 déc., 10 h 10) : retrouver l'écart Mélenchon mesure par mesure et le corriger à la source ;
fiabiliser les comptes extérieurs (revenus de la PEN) ; auditer la référence sous règle d'or (désépargne des ménages) ;
réexaminer l'allocation de Z ; vérification croisée par plusieurs agents ; aucune validation sans identités comptables,
cohérence économique et robustesse simultanées. p13, pC5 et les configurations pE précédentes sont conservées.

Organisation : deux agents d'audit en lecture seule (sans simulation, pour ne pas corrompre les caches, L2-E4) —
A1 traçabilité des mesures Mélenchon (`agents/A1_tracabilite_melenchon.md`), A2 comptes extérieurs et PEN
(`agents/A2_comptes_exterieurs.md`) ; intégration, corrections du code, simulations et cohérence d'ensemble faites ici.
Non-régression p5 : 0,0 après chaque modification.

## 1. Écart comptable du programme Mélenchon

### Causes (audit A1 et vérification)

L'écart de ≈ +2,9 points de PIB (pE6, 2036-2046) est la somme de flux à un seul côté, positifs et négatifs :

| Flux | Mécanisme fautif | Effet sur le résidu (pts PIB) |
|---|---|---|
| Investissement hors APU (L33, 100 Md€/an, additionnalité 0,5) | ajouté aux « autres investissements » (demande) sans investisseur ni financement | +1,7 à +1,9 |
| Recettes ciblées « patrimoine », « finance », « fraude » ; droits de succession | ajoutées aux recettes des APU par le calage, sans payeur | +0,8 (2027) puis +1,0 |
| Coût public de la hausse du SMIC (9,9 Md€) | retiré des recettes des APU sans bénéficiaire (employeurs : allègements ; agents publics : salaires) | −0,33 |
| Retour à 62 ans (L34) : seniors sortis de l'emploi | salaires retirés au revenu des ménages sans baisse du coût salarial des entreprises | −0,25 à −0,64 |
| Dividendes | ménages et reste du monde reçoivent 0,945 de la variation, S11 n'en paie que 0,389 | −0,15 à −0,25 |
| Consommation de fermeture valorisée au prix d'acquisition | impôts sur les produits non perçus par les APU | ≈ +0,13 × Z |
| Divers (impôts de production, IR) | | < 0,1 |

Somme identifiée : 2,5 (2036-2046) pour 2,9 observés (A1) ; reste ±0,3.

Le même défaut de seniors touche tous les programmes qui changent l'âge de départ (Le Pen, Philippe), et les
recettes sans payeur toute mesure traduite par le calage des recettes.

### Corrections à la source (option `routage_flux`, configuration pE7 puis pE8)

1. **Investissement hors APU** porté par les sociétés emprunteuses : il entre dans la FBCF de S11, donc dans leur besoin
   de financement et leur dette (financement par le pôle public bancaire : actif de S12, passif de S11). Volume indexé
   sur la croissance de référence des autres investissements (A1 : le routage à volume constant laissait 0,2-0,5 point).
2. **Prélèvements sur le patrimoine** (recettes ciblées patrimoine, finance, fraude ; successions) payés par l'épargne
   des ménages : ils réduisent leur capacité de financement et leur patrimoine financier (m42), sans effet direct sur la
   consommation (hypothèse inchangée : très hauts patrimoines), donc avec un effet de richesse.
3. **SMIC** : 400 M€ par point aux employeurs (allègements, profits de S11), 260 M€ aux agents publics (revenu des
   ménages, donc consommation) ; source : coût public de 660 M€ par point déjà utilisé par la traduction.
4. **Seniors** (tous programmes) : le salaire des seniors maintenus ou sortis est payé par les entreprises (EBE),
   exactement à hauteur de la rémunération attribuée aux ménages. Leur valeur ajoutée (facteur va_seniors) reste sans
   contrepartie en demande (limite V2-04) et n'entre pas dans l'EBE.
5. **Bug** : m42 gardait une part de 0,6 de la fermeture en consommation alors que pE6 en attribue 1,0 ; aligné sur m8.

Non traités : dividendes (fuite générique, −0,15 à −0,25 pt, à router vers S12) ; valorisation de la consommation de
fermeture au prix de base ; niveau de recettes « net_centrale » des successions lu en dur ; L20 (point d'indice
appliqué à toute la rémunération publique, ≈ 37 Md€ simulés contre 17 Md€ annoncés, ×2,2 : écart de traduction, pas de
comptabilité, à vérifier contre le texte du programme).
6. **TVA sur la consommation de fermeture** (audit A1, « positif générique ») : quand Z est attribué à la consommation
   des ménages, ceux-ci la paient au prix d'acquisition, mais l'assiette des impôts sur les produits ne la comprenait
   pas. Elle y est désormais (option `routage_flux`). Conséquence : Z a désormais un contenu fiscal, ce qui accroît la
   sensibilité des programmes à Z (voir § 5).

### Résultat (résidu de la variante moins celui de la référence, points de PIB, R2)

| | 2027 | 2030 | 2036 | 2046 |
|---|---|---|---|---|
| Mélenchon, pE6 (avant) | +0,09 | +2,21 | +2,86 | +2,89 |
| Mélenchon, **pE8** (après) | −0,14 | +0,09 | +0,25 | 0,00 |
| Le Pen, pE8 | +0,19 | +0,35 | +0,49 | +0,63 |
| Philippe, pE8 | −0,53 | −1,30 | −1,33 | −1,27 |
| Chocs standards, pE8 | < 0,1 | | | |

**Mélenchon : critère ±0,3 point atteint.** Le Pen et Philippe gardent des écarts propres, identiques avec ou sans Z
(donc liés à leurs mesures, pas à la fermeture) : à tracer au prochain cycle (même méthode que A1 ; pistes : moindre
contribution à l'UE sans contrepartie extérieure chez Le Pen, traduction H11 et impôts de production chez Philippe).

Effets des corrections sur Mélenchon (R2, 2046, pE6 → pE8, ρ = 0,20) : dette +19,7 → +34,7 ; PIB −3,6 → −3,5 % ; dette
des sociétés +12 → +31 points de PIB (prêts du pôle public bancaire) ; patrimoine financier des ménages réduit par les
prélèvements sur le patrimoine. L'essentiel de la hausse de la dette publique vient de la TVA sur Z (la demande que Z
retire au programme Mélenchon ne paie plus d'impôts sur les produits), pas des corrections de traçabilité.

## 2. Comptes extérieurs (audit A2, option `comptes_exterieurs = "v3"`)

- Données 2015-2025 [D] : PEN −29,6 % du PIB fin 2025 (−20,7 % en valeur de marché) ; hors APU, position créditrice
  d'environ +23 % du PIB ; investissements directs +17,8 %, titres de dette −29,8 %. Rendements apparents 2023-2025 :
  actifs 3,64 %, passifs privés 3,44 % (écart favorable de 0,20 point, porté par les investissements directs). Part des
  intérêts publics versée à l'étranger : 47,7 / 55,4 / 58,7 % en 2023-2025.
- Spécification retenue (comptabilité seulement) : PEN suivie dans le moteur ; revenus primaires = niveau observé +
  revenus nets de la position hors APU (PEN + dette publique détenue à l'étranger, 49 %) au taux des passifs privés
  (3,44 %) − 55 % de la hausse des intérêts publics ; revenus secondaires −1,73 % du PIB ; contrepartie résidente des
  revenus de la position privée : secteur financier (convention [A]).
- Trajectoire (pE8, R2) : PEN −36 % (2030), −65 % (2036), −124 % (2046). Décomposition de l'audit A2 (sur pE6) : solde
  commercial −52 points, hausse des intérêts publics versés −35, position initiale −18, correction de base −5 ; les
  revenus de la position privée ajoutent −10 points. **La dégradation vient des flux du modèle, d'abord du déficit
  commercial de la référence (≈ −4 % du PIB en 2036-2040, contre −2,5 % au pire en 2015-2025).** Ce déficit est le
  point à auditer (commerce, D6).
- Écart solde courant cumulé / variation de la PEN 2016-2025 : −475 Md€ de PEN pour 109 Md€ de solde ; valorisation
  change et prix ≈ 0, autres changements de volume −306 Md€ (dont ≈ 150 de reclassement en 2025), erreurs et omissions
  −67. Valorisation nulle en projection (centrale).
- Ces flux n'entrent dans aucune équation de comportement : effet nul sur les programmes.

## 3. Référence sous règle d'or : désépargne des ménages

| 2046 (pE8) | R0 | R2 | RD |
|---|---|---|---|
| Effort budgétaire (% PIB) | 0 | 6,5 | 15,2 |
| Z (% PIB) | 0,2 | 4,1 | 8,8 |
| Taux d'épargne des ménages (%) | 15,8 | 8,9 | −0,7 |
| Capacité de financement des ménages (% PIB) | +3,8 | −0,4 | −6,0 |
| Patrimoine financier des ménages (% PIB) | 193 | 172 | 151 |
| Capacité de financement S11 (% PIB) | +4,7 | +4,4 | +4,2 |

Origine : la désépargne n'est pas un comportement modélisé des ménages ; c'est la demande de fermeture Z, attribuée à
leur consommation. Sous RD, Z compense environ 60 % de l'effet récessif d'un effort de 15 points de PIB. Le revenu,
la consommation explicite et les transferts des ménages sont cohérents (identités vérifiées) ; le patrimoine financier
suit le besoin de financement (m42).

Hypothèses testées (Z attribué autrement, sans imposer d'épargne) :

| Allocation de Z | Configuration | Épargne ménages RD 2046 | Z RD 2046 | Verdict |
|---|---|---|---|---|
| 100 % consommation (désépargne « ricardienne » ou de confiance) | pE8 | −0,7 % | 8,8 % | cohérente ; épargne implausible |
| 60 % consommation, 40 % FBCF des sociétés, sans capital productif | pE8_zf | 5,9 % | 8,8 % | désépargne partagée ; FBCF sans capital = incohérence assumée |
| 60 / 40 avec capital productif | pE8_zk | 0,4 % | 13,6 % | **écartée** : boucle Z → capital → potentiel → Z |

**Ce qui explique le résultat** : l'ampleur de l'effort exigé par la règle (la référence sans règle est insoutenable,
dette 253 % en 2046) et l'absence de canaux explicites de compensation (taux, change, confiance) autres que la prime
souveraine ; Z en tient lieu. Les sociétés (S11) restent en forte capacité de financement (+4 % du PIB), autre point à
expliquer (L2-D8c).

## 4. Allocation de Z : conséquences

Dette 2046, écart à la référence (points de PIB, ρ = 0,20) :

| | pE6 (conso., sans TVA) | **pE8** (conso., avec TVA) | pE8_zf (60/40, TVA sur 60 %) |
|---|---|---|---|
| Mélenchon R2 / RD | +19,7 / +20,1 | **+34,7 / +35,4** | +28,1 / +28,7 |
| Le Pen R2 / RD | +25,0 / +24,5 | **+23,1 / +22,6** | +22,1 / +21,6 |
| Philippe R2 / RD | −0,7 / −0,5 | **−5,3 / −5,2** | −2,9 / −2,8 |
| Philippe alternative R2 | −17,6 | **−24,3** | −21,0 |
| Conso. publique +1 pt | +15,1 | **+18,2** | +17,1 |
| Productivité +1 % | −2,2 | **−4,4** | −3,6 |
| Population active −1 % | +4,7 | **+8,9** | +7,4 |

Effets en PIB réel identiques à ±0,2 point. L'allocation change le contenu fiscal de Z (TVA), donc la dette.

## 5. Les trois vitesses de rappel (pE8)

| Dette 2046 (R2) | ρ 0,10 | **ρ 0,20** | ρ 0,35 | Z gelé |
|---|---|---|---|---|
| Mélenchon | +7,8 | **+34,7** | +54,3 | −42,0 |
| Le Pen | +17,7 | **+23,1** | +28,1 | +9,7 |
| Philippe | +5,5 | **−5,3** | −13,6 | +25,3 |
| Philippe alternative | −10,8 | **−24,3** | −34,2 | +14,4 |
| Conso. publique +1 pt | +12,9 | **+18,2** | +21,6 | +2,9 |
| Demande mondiale +1 % | −3,0 | **−1,8** | −0,8 | −5,1 |
| Productivité +1 % | −1,3 | **−4,4** | −6,6 | +4,6 |
| Population active −1 % | +2,2 | **+8,9** | +13,0 | −11,3 |

RD : Mélenchon +8,8 / +35,4 / +54,8 / −39,9 ; Le Pen +17,5 / +22,6 / +27,2 / +10,1 ; Philippe +5,3 / −5,2 / −13,2 /
+24,0. PIB réel (ρ 0,20) : Mélenchon −3,5 %, Le Pen −4,5 %, Philippe +2,7 % ; peu sensible à ρ.

Lecture : la TVA sur Z amplifie la sensibilité à ρ (Mélenchon : écart ρ 0,10-0,35 de 46 points contre 34 dans pE6).
Le classement Le Pen / Mélenchon / Philippe en dette 2046 dépend de ρ : à ρ = 0,10, Le Pen est le plus coûteux et
Philippe proche de Mélenchon ; à ρ ≥ 0,20, Mélenchon est le plus coûteux et Philippe réduit la dette. Sans Z, l'ordre
s'inverse entièrement.

## 6. Tests et statut

| Test | pE8 |
|---|---|
| Non-régression p5 | 0,0 ✔ |
| Identité de la dette publique | ✔ (écart 0,0) |
| Bouclage de la référence (R0, R2, RD) | ✔ résidu < 1,1 point, stable |
| Bouclage Mélenchon, chocs standards | ✔ < 0,3 point |
| Bouclage Le Pen, Philippe | ✘ +0,6 et −1,3 point |
| PEN dans le moteur, cohérence courant / stock | ✔ (sans valorisation) |
| Revenus de la PEN hors dette publique | ✔ (comptabilité seulement) |
| Plausibilité de l'épargne des ménages sous RD | ✘ (−0,7 %) |
| Robustesse à ρ et à l'allocation de Z | ✘ conclusions sensibles |

**Aucune configuration n'est validée.** pE8 est la meilleure candidate comptable à ce stade (convention provisoire :
Z en consommation des ménages, TVA comprise, ρ = 0,20).

## 7. Points à arbitrer

1. **Allocation de Z** (recommandation : pE8, Z en consommation avec TVA, cohérent sans exception comptable ; pE8_zf
   en sensibilité). Conséquence : Mélenchon +34,7 contre +28,1 ; Philippe −5,3 contre −2,9.
2. **ρ** (déjà arbitré à 0,20 provisoire) : avec la TVA sur Z, l'enjeu est plus grand qu'au 11 décembre.

## 8. Suite (prochain cycle)

1. Écarts comptables Le Pen (+0,6) et Philippe (−1,3) : traçabilité mesure par mesure.
2. Dividendes : fuite générique (−0,15 à −0,25 point), à router vers S12.
3. Déficit commercial de la référence et capacité de financement persistante des sociétés (+4 % du PIB).
4. Réduire le rôle de Z par des canaux explicites de compensation de l'effort budgétaire (taux, change, confiance),
   seule voie pour rendre les résultats moins dépendants de ρ et de l'allocation de Z.
5. L20 (point d'indice ×2,2 par rapport à l'annonce) : vérifier la traduction.
