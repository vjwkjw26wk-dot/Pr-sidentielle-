# 34 — Point d'étape global du projet (29 novembre 2026, fin de séquence)

Code : branche `refonte-v2` (9 commits depuis `labo` / 0d98bf3). Référence publiée : v1.2 (configuration `p4`,
reproduite à l'identique). Configuration de travail : `p5`. Variantes obligatoires : `p5x` (fermeture explicite),
`p5abs` (sans maintien des seniors en emploi), `p5_beta044` (pente v1.2 de la courbe de salaire).
Tests : 37 réussis, 1 échec attendu documenté (MAC-03). Détail des écarts : `labo/banc/rapports/refonte_v2.md`.

Statuts employés : **terminé** = intégré, testé et économiquement cohérent ; **partiel** = code présent mais
validation ou intégration incomplète ; **non commencé**.

## A. État d'avancement

### Terminé
| Bloc | Contenu | Validation |
|---|---|---|
| Données et comptes (M3) | 121 fichiers ouverts, empreintes, cadre comptable 2019-2025 | identités à 1e-6 |
| Démographie (M1) | cohortes par âge et sexe | réplique les 29 scénarios Insee 2026 (écart < 0,1 %) |
| Production (M5) et comportements (M7, M18, M19, M21) | Leontief A64, équations estimées 1996-2019, prix, salaires, sociétés | rétrosimulation et tests hors échantillon (M22) |
| Finances publiques (M8, M17) | recettes et dépenses par poste, dette par cohortes, composantes publiées | identité dette-solde ; décomposition V2-02 |
| Marché du travail v2 (M8, M31) | chômage structurel endogène (coin, SMIC), β = 0,018 | banc Mésange : cotisations à 10 ans 1,30 contre 1,29 |
| Population active (M30) | point d'entrée unique ; M9, M15, M29 branchés | variante Insee : +1,2 M d'actifs en 2040 ; contrôle des composantes |
| Retraites, effet emploi (V2-02) | maintien dans l'emploi des seniors (k = 0,89 estimé) | test ; décomposition complète |
| Régimes (M23) et programmes (M25) | 10 régimes, transfert d'écarts | non-régression v1.2 exacte |
| Progressivité de l'IR | élasticité 1,8 en écart à la référence | test de signe ; effet faible sur le banc |
| Microsimulation statique (M4, M10, M13, M28) | IR et prestations OpenFisca, hauts revenus, cas types | validations M4 |

### Partiel ou fragile
| Bloc | Ce qui manque |
|---|---|
| Fermeture macroéconomique (V2-01) | Z reste le canal principal du rééquilibrage de long terme. La fermeture explicite p5x repose sur des élasticités du commerce non estimées. |
| Maintien des seniors (V2-04) | Valeur ajoutée des seniors maintenus non comptée. k estimé sur un relèvement, appliqué aussi aux abaissements. |
| Migrations (M29) | Mécanique complète et branchée sur M30. L'absorption des chocs progressifs reste partielle (≈ 40 % à 19 ans, V2-07). |
| Distribution (M14, M16) | M16 existe mais n'est pas utilisé dans les campagnes (distribution statique reprise de la v0.8). Population de microsimulation figée. |
| Dépenses par usager (IMM-03) | Seulement pour les variantes démographiques (éducation, santé). Pas dans la référence, ni pour les prestations. |
| Pensions (M9) | Pension moyenne par génération, coefficient marginal calibré (0,55). Économies dans le bas des chiffrages publiés. |
| Monnaie (M11, M24) | Opérationnel en variante. Taux exogènes au central : la dette en points de PIB baisse avec l'inflation (A-05). |
| Incertitude (M12) | Monte-Carlo de la v0.x, non mis à jour pour p5. |
| Couche de traduction | Cotisations, CSG et SMIC en paramètres du modèle. IS, impôts de production, TVA, formation et R&D restent forfaitaires (`labo/registre_traduction_v2.md`). |

### Non commencé
- Couplage macro-micro bidirectionnel (repondération démographique, revalorisation, boucle aux années jalons).
- Indicateurs par génération (cohorte de naissance).
- Carrières hétérogènes (RET-01). Les données individuelles (EIC, EIR) ne sont pas ouvertes ; une piste open data reste
  à concevoir.
- Patrimoine dans la consommation : testé, effet non identifiable sur données annuelles (V2-06). Non retenu.
- Ré-estimation du commerce extérieur avec capacités.
- Logement, énergie en volume, chaînage des prix : écartés (impact jugé marginal sur le corpus).

## B. État de robustesse

**Mécanismes suffisamment fiables :**
- comptabilité nationale et publique ;
- démographie ;
- dynamique de court terme (1-3 ans) de la demande, des prix et des salaires (équations estimées) ;
- effets statiques des mesures fiscales sur les ménages (OpenFisca) ;
- chômage structurel endogène : mécanisme cohérent, mais sa pente est incertaine (voir ci-dessous).

**Hypothèses encore structurantes ou peu validées :**
1. **β (pente de la courbe de salaire).** 0,018 (Mésange) contre 0,044 (v1.2) : facteur 3 sur l'effet de long terme des
   mesures de coût du travail.
2. **Z et ρ (fermeture).** Z est calibré sur Mésange, ce n'est pas une validation empirique. Il représente ≈ 0,7 point
   de PIB du rééquilibrage pour −1 % d'actifs.
3. **k et sa symétrie (retraites).** Hypothèse décisive pour les programmes : 30 points de dette d'écart pour Le Pen
   selon p5 ou p5abs.
4. **Convention « politique inchangée ».** R2 figé, dépenses à part constante du PIB potentiel. Les dépenses « autres »
   suivent le PIB nominal du scénario, ce qui amortit les gains budgétaires de la croissance.
5. **Élasticités-prix du commerce** (0,16 pour les importations) : faibles par rapport à la littérature.

**Biais, angles morts, doubles comptes :**
- revenus sans production pour les seniors maintenus (V2-04) ;
- effet de dénominateur de l'inflation sur la dette (publier aussi en euros) ;
- dette de référence très élevée (≈ 216 % du PIB en 2046), qui amplifie tout écart de solde par effet boule de neige ;
- les chocs démographiques progressifs ne sont absorbés qu'à moitié, ce qui avantage les scénarios de baisse de
  population active ;
- **aucun double compte détecté** dans les finances publiques après décomposition.
- **Correctif de cette séquence :** une fuite d'interrupteur entre configurations chargées dans le même processus
  (`marche_travail`) a été corrigée et testée. Elle n'affectait aucun résultat publié.

**Écarts persistants avec les références (PIB normalisé, 1 / 5 / 10 / 19 ans) :**
| Choc | p5 | Mésange 2017 | Explication |
|---|---|---|---|
| Cotisations | 0,71 / 1,22 / 1,30 / 1,21 | 0,20 / 0,97 / 1,29 / 1,73 LT | 1 an : baisse de coût répercutée tout de suite ; LT : au-delà de 20 ans |
| Population active | 0,00 / 0,46 / 0,74 / 0,89 | 0,04 / 0,23 / — / 0,88 LT | trop rapide à 5 ans |
| TVA | −0,45 / −0,55 / −0,33 / +0,06 | −0,32 / −0,81 / −0,78 / −0,70 | pas d'effet durable de la TVA sur le chômage structurel (cible salariale en prix de VA) |
| Investissement public | 0,66 / 0,65 / 0,74 / 1,44 | 1,31 / 0,93 / 0,57 / 0,22 | effet d'offre du capital public absent de Mésange |

**Rappel :** ces rapprochements avec Mésange sont des comparaisons de modèles, pas des validations empiriques. Seuls
la rétrosimulation (M22), l'évaluation ex post du CICE et la réplique Insee de M1 sont des confrontations aux données.

## C. État du moteur économique

- **Court terme (1-3 ans) :** crédible (équations estimées ; réponse à 1 an proche de Mésange sauf pour les mesures de
  coût).
- **Moyen terme (5-10 ans) :** acceptable pour les chocs de coût et de demande ; trop rapide pour les chocs d'offre de
  travail.
- **Long terme (15-20 ans) :** dépend de mécanismes calibrés (β, ρ, Z) ou d'hypothèses (k). À présenter en fourchettes.
- **Cohérence entre blocs :**
  - offre et demande : reliées par Z ;
  - emploi, salaires et prix : cohérents (courbe WS, règle de prix) ;
  - finances publiques : comptables et décomposées ;
  - démographie : reliée à la population active (M30), mais pas encore à la consommation publique de référence.
- **Couplage macro-micro :** à sens unique. La micro alimente le macro (montants, propensions, progressivité agrégée) ;
  le retour du macro vers les ménages (M16) existe mais n'est pas intégré aux campagnes.
- **Résultats distributifs :**
  - par décile : disponibles en statique (incidence immédiate) ; la version dynamique (M16) existe mais n'est pas
    utilisée ;
  - par âge de la personne de référence : disponibles ;
  - par génération : non disponibles.

## D. Capacité à comparer les programmes

**Comparable sérieusement aujourd'hui :**
- effets budgétaires statiques des mesures fiscales et sociales ;
- effets de court terme (≤ 3 ans) sur l'activité ;
- signe des effets des mesures de coût du travail et de dépense publique ;
- **dette à 5, 10 et 20 ans :** seule la position de Mélenchon (dette la plus basse) est identique dans toutes les
  configurations. L'ordre entre Le Pen et Philippe change selon l'horizon et la configuration.

**Trop fragile pour être interprété :**

| Programme | Dette 2046, p5 | Dette 2046, p5abs | Dette 2046, p5x | PIB 2046, p5 |
|---|---|---|---|---|
| Mélenchon | −15,8 | −44,1 | −16,3 | −1,40 % |
| Le Pen | +22,3 | −7,6 | +31,2 | −0,52 % |
| Philippe | +2,7 | +18,3 | +6,6 | +1,76 % |

À ce stade, cela concerne :
- les résultats à 20 ans sur le PIB et la dette ;
- tout résultat dominé par les mesures d'âge de départ ;
- les effets des politiques migratoires sur le PIB par habitant et le solde (V2-07) ;
- la distribution dynamique.

Écarts v1.2 → p5 à 20 ans : dette Le Pen −3,3 → +22,3 ; Mélenchon −57,1 → −15,8. Ces mouvements découlent du
traitement des retraites (V2-04), pas d'un ajustement sur les résultats. **Aucun classement politique ne doit être
publié** avant résolution de V2-04 et V2-01.

**Modules politiques manquants ou incomplets :**
- **retraites :** carrières, décote et surcote, minimum contributif, coût exact d'une année d'âge, abaissement de l'âge
  non estimé ;
- **immigration :** absorption, dépenses par usager dans la référence, effets de long terme au-delà de 2047 ;
- **fiscalité des entreprises :** l'IS passe par une incidence salariale forfaitaire au lieu du coût du capital.

## E. Feuille de route restante

**Indispensable avant une v2.0 crédible :**
1. **V2-04 :** compter la valeur ajoutée des seniors maintenus (contrepartie en emplois et en production) et estimer k
   sur un abaissement (carrières longues 2012).
2. **V2-01 :** ré-estimer les équations du commerce extérieur (prix en niveau, capacités). Retenir p5x au central si
   l'estimation le confirme, sinon publier systématiquement p5 et p5x.
3. **V2-05 :** relancer la microsimulation et intégrer M16 aux campagnes, avec repondération démographique et contrôle
   du résidu micro-macro.
4. IS et impôts de production via le coût du capital ; TVA via les prix de demande.
5. Mettre à jour M12 pour p5 (fourchettes intégrant β, ρ, k et la fermeture).

**Peut attendre :**
- dépenses par usager dans la référence ;
- carrières hétérogènes (données) ;
- patrimoine immobilier ;
- productivité endogène ;
- trimestrialisation ;
- logement et énergie.

**Critères objectifs de robustesse du socle :**
1. Signes et classements identiques entre p5 et p5x pour les chocs du banc et les programmes, sur la dette et le PIB à
   10 ans.
2. Absorption ≥ 80 % à 15 ans d'un choc d'actifs, ou écart à Mésange < 50 % aux horizons 5 et 10 ans, avec des
   élasticités du commerce estimées.
3. Âge légal +1 an : effet sur le solde à 10 ans dans la fourchette publiée (COR, étude d'impact), sans dépendre de
   l'hypothèse de symétrie.
4. Résidu M16 < 1 % du revenu disponible pour chaque programme.
5. Bandes M12 publiées pour toutes les grandeurs à 10 et 20 ans.

## Appréciation de maturité

Le modèle est solide en comptabilité, en démographie et à court terme. Il est désormais cohérent dans sa logique de
marché du travail. Il n'est **pas encore** un outil de comparaison de programmes à 10-20 ans :
- le long terme repose sur trois paramètres calibrés ou supposés (β, la fermeture et k) qui changent l'ordre des
  candidats ;
- la dimension distributive dynamique et générationnelle n'est pas opérationnelle.

Niveau estimé : **prototype avancé de modèle macro-structurel, validé à court terme, exploratoire au-delà de 5 ans.**

## Trois prochaines priorités

1. **Retraites (V2-04) :** valeur ajoutée des seniors maintenus et estimation de k sur un abaissement de l'âge.
2. **Commerce extérieur (V2-01) :** ré-estimation pour décider entre p5 et p5x et réduire le rôle de Z.
3. **Distribution (V2-05) :** microsimulation relancée et M16 intégré aux campagnes, avec contrôle du résidu
   micro-macro.
