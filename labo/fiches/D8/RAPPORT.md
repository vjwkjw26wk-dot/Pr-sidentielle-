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
