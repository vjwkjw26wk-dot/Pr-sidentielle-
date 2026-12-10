# Chantier P — pensions de droit direct de M9 face au COR (lacune L1-09)

10 décembre 2026, branche `lot0`, sans commit. Étiquettes : [D] donnée, [E] estimé, [L] littérature, [H] hypothèse,
[A] approximation, [NV] non vérifié.

## 1. Sources vérifiées

| Grandeur | Valeur | Source |
|---|---|---|
| Croissance annuelle en euros constants, 2025-2030 : dépenses / retraités / pension moyenne / PIB | 0,9 / 0,5 / 0,5 / 1,1 % [D] | [COR, rapport annuel juin 2026, partie 2 chap. 1, tableau 2.1](https://www.cor-retraites.fr/sites/default/files/2026-06/RA_Part2_Chap1.pdf) |
| idem 2030-2045 | 0,9 / 0,8 / 0,1 / 0,9 % [D] | idem |
| idem 2002-2025 | 1,9 / 1,5 / 0,4 / 1,2 % [D] | idem |
| Pensions de droit direct 2025 | 361 Md€, 12,1 % du PIB [D] (dépenses totales 14,1 %) | idem |
| Retraités de droit direct 2025 | 17,4 millions, résidents en France et à l'étranger [D] | idem (pension moyenne : résidents en France) |
| Pension moyenne / revenu d'activité moyen | 54,6 % (2025), 55,3 % (2028), 48,8 % (2055) [D] | idem |
| Hypothèses | productivité 0,7 %/an depuis 2025, chômage 7 % atteint en 2040, solde migratoire 150 000 [D] | idem ; [partie 1 chap. 2](https://www.cor-retraites.fr/sites/default/files/2026-06/RA_Part1_Chap2.pdf) |
| Réforme de 2023 suspendue (LFSS 2026) | effet faible : générations 1964-1968 décalées d'une génération, plus d'effet une fois 1969 à 64 ans (2033) [D] | partie 2 chap. 1 |
| Âge conjoncturel de départ | 63,1 ans (2025), ≈ 64,6 ans dans les années 2040 [D] | idem |
| Revalorisations | base : +0,9 % au 1er janvier 2026 ; Agirc-Arrco : pas de revalorisation en 2025, 2026 = inflation − 0,4 pt ; convention du COR : 2027-2037 salaire moyen − 1,16 %, dès 2038 − 0,86 % [D/H] | partie 1 chap. 2 |
| Retraités de droit direct fin 2023 | 17,198 M, dont 16,309 M résidents en France ; +1,0 %/an en 2020-2023, +1,3 % en 2023 [D] | [DREES 2025, fiche 1](https://drees.solidarites-sante.gouv.fr/sites/default/files/2025-07/Fiche%2001%20-%20Les%20effectifs%20de%20retrait%C3%A9s.pdf) |
| Nouveaux retraités 2023 | 781 000 primo-liquidants (789 000 en 2022), 917 000 liquidants [D] | [DREES 2025, fiche 2](https://drees.solidarites-sante.gouv.fr/sites/default/files/2025-07/Fiche%2002%20-%20Les%20nouveaux%20retrait%C3%A9s%20de%20droit%20direct.pdf) |
| Sorties 2023 | ≈ 560 000 (781 000 − 223 000 de hausse du stock) [D dérivé] | fiches 1 et 2 |
| Évolution de la pension moyenne corrigée de la revalorisation légale (≈ effet de noria) | 2005-2011 : 1,3 %/an ; 2016-2023 : 0,60 ; 2018-2023 : 0,45 [D, 2018-2019 fragiles] | [DREES 2025, fiche 5, tableau 1](https://drees.solidarites-sante.gouv.fr/sites/default/files/2025-07/Fiche%2005%20-%20Le%20niveau%20des%20pensions.pdf) |
| Pension des primo-liquidants 2023 / ensemble | 1 557 € contre 1 666 € (−7 %) [D] | [DREES 2025, fiche 7](https://drees.solidarites-sante.gouv.fr/sites/default/files/2025-07/Fiche%2007%20-%20La%20pension%20des%20nouveaux%20retrait%C3%A9s.pdf) |

Non consultés : l'édition 2026 du panorama de la DREES ; le texte de l'accord Agirc-Arrco du 25 avril 1996 (date de
l'indexation de la valeur de service sur les prix, utilisée en P4) [NV, à vérifier].

**Champ.** M9 est calé (2015) sur SESPROS (Eurostat `spr_exp_pens` OLD, `spr_pns_ben` OLD_TOT), qui couvre plus large
que les pensions de droit direct du COR : 364 Md€ en 2024 contre 361 Md€ en 2025 pour le COR. Dans la référence p10,
M9 donne 404,7 Md€ en 2025 (13,5 % du PIB contre 12,1 % pour le COR), dont environ 10 Md€ dus à l'erreur de prix P1.
Seule la croissance de la masse après 2025 entre dans le solde public (`m8_reference.ajust_pensions`). L'écart de
niveau ne fait que multiplier la dérive en Md€, d'environ 1,06 à 1,12. Effectifs : M9 compte 17,81 M de retraités
en 2025 (17,73 M après corrections) contre 17,4 M pour le COR. Le facteur π = 1,06 représente les résidents à
l'étranger comme une proportion fixe de la population résidente [A].

## 2. Décomposition de l'écart M9 − COR (2025-2036)

Méthode : M9 seul, recalé en 2015 pour chaque variante, évalué avec les prix et salaires de la référence p10
(`trajectoires_m8`). La masse réelle est déflatée par l'indice de revalorisation de M9. Script :
`p_decomposition.py`.

Écart de croissance de la masse réelle sur 2025-2036 : M9 1,43 %/an. Pour le COR, il faut une approximation [A],
car il ne publie pas 2030-2036 à part : ≈ 0,9 %/an. L'écart est donc ≈ +0,5 pt/an, soit +5,8 pts de dette en 2036
(lacune L1-10).

| Composante (2025-2036, %/an) | M9 p10 | COR (≈) | Écart | Après P1-P6a | Explication |
|---|---|---|---|---|---|
| Retraités | 0,80 | 0,66 [A : 5 × 0,5 + 6 × 0,8] | +0,14 | 0,70 | P2 : −0,05 ; P3 : −0,05 (calendrier des entrées) |
| Pension moyenne réelle | 0,63 | 0,28 [A] | +0,35 | 0,45 | P4 −0,15, P5 −0,03, P6a −0,03, P1 +0,03 |
| Masse réelle | 1,43 | ≈ 0,9 | +0,53 | 1,14 | reste +0,24 |

### 2.1 Effectifs : les flux sont justes en 2023, mais la liquidation suit mal l'âge légal

- Les flux 2023 de M9 sont proches de l'observé : 788 000 à 796 000 entrées contre 781 000 primo-liquidants, et
  551 000 sorties contre ≈ 560 000 [D]. La mortalité des retraités (Insee, projection centrale) n'est donc pas en
  cause au premier ordre.
- **Erreur 1 (P2).** La part retraitée suit le pivot du profil d'activité, β·AOD + (1 − β)·62, avec β ≈ 0,77 estimé
  sur l'activité. La liquidation ne suit donc que 77 % des relèvements de l'AOD, et la hausse de la durée requise
  (170 → 172 trimestres) n'a aucun effet. Or la liquidation est bornée par l'AOD (y compris pour les carrières
  longues, dont les bornes ont été relevées) et le COR projette un âge de départ en hausse de 1,5 an. Résultat sur
  2025-2030 : 0,90 → 0,74 %/an.
- **Erreur 2 (P3, discrétisation).** La part retraitée est évaluée en un seul point par génération (âge révolu
  + 0,5). Le pivot franchit donc les âges entiers par à-coups : 491 000 entrées en 2026 et 516 000 en 2033, contre
  ≈ 750 000 les autres années, et le nombre de retraités baisse en 2026 (−94 000). D'après la chronique légale
  (AOD + 3 mois par génération), les entrées devraient au contraire se répartir régulièrement, à ≈ 0,75-0,8 cohorte
  par an de 2024 à 2032. Le lissage (huit dates de naissance par génération) supprime les baisses ; il reste des
  années plus faibles (minimum 679 000).
- **Reste.** Après correction, M9 progresse plus vite que le COR en 2025-2030 (0,71 contre 0,5) et moins vite en
  2030-2045 (0,63 contre 0,8). Sur 2025-2045, le cumul est plus faible (13,0 % contre 14,5 %) : c'est un écart de
  calendrier, pas de niveau. Explication non vérifiée [NV] : rampe des départs anticipés (la moitié des sorties
  précoces, figées à leur niveau de 2025), retraités à l'étranger proportionnels aux résidents (π), et le COR qui
  intègre la remontée des entrées après 2033.

### 2.2 Pension moyenne : la noria de M9 est trop forte

- **Test historique (indépendant du COR).** Une fois les revalorisations neutralisées, la pension moyenne de M9 croît
  de 0,96 %/an en 2015-2023 et de 1,01 %/an en 2017-2023. Selon la DREES, la pension moyenne corrigée de la
  revalorisation légale croît de 0,60 et 0,45 %/an sur ces périodes [D]. La noria de M9 est donc surestimée de
  0,4 à 0,55 pt/an. En projection, M9 la prolonge : chaque génération liquide sur la base des salaires réels des
  25 années précédentes, avec un taux de remplacement constant (ν), alors que les taux de remplacement baissent dans
  tous les régimes (COR).
- **Erreur 3 (P4).** M9 ne faisait suivre les prix à la part « régimes en points » (28 % de la masse, option p10)
  qu'après 2024. Or la valeur de service Agirc-Arrco suit les prix, et le prix d'achat les salaires, depuis 1996
  [NV pour la date exacte]. La pension à liquidation de cette part suit donc les prix depuis 1996, si bien que les
  générations récentes ont un taux de remplacement plus faible. Effet : noria historique 0,96 → 0,76, pension
  moyenne 2025-2036 −0,15 pt/an.
- **Erreur 4 (P5).** M9 appliquait la règle des 25 meilleures années à toutes les générations. Celles qui ont liquidé
  avant 2008 avaient 10 à 24 ans [D, loi de 1993], appliqués ici à la part régime général et alignés (45 % [A]).
  Leur pension était donc sous-évaluée, et leur disparition gonflait la noria. Effet : noria 0,76 → 0,69, −0,03 pt/an.
- **Revalorisations 2025-2026 (P6a, faits).** Sur la part en points : pas de revalorisation Agirc-Arrco en 2025,
  inflation − 0,4 pt en 2026. Effet : −0,03 pt/an, dette −0,33 pt. Les pensions de base suivent la règle légale
  (+0,9 % en 2026), ce que M9 reproduit déjà.
- **Erreur 5 (P1, niveau).** `trajectoires_m8` remplaçait l'IPC hors tabac observé par le déflateur de la
  consommation simulé dès 2023 : +7,0 % au lieu de +4,8 % en 2023 [D]. La masse 2025 était ainsi surestimée
  d'environ 10 Md€. La croissance après 2025 n'est presque pas touchée (+0,03 pt/an).
- **Reste après P1-P6a.** La pension moyenne progresse de 0,33 %/an en 2025-2030 (COR 0,5) et de 0,48 %/an en
  2030-2045 (COR 0,1). La noria historique reste de 0,69 contre 0,60 (DREES), et le rapport entrants/stock de
  1,11 contre 0,93 (DREES 2023). Mécanismes absents, en tête de la liste du COR (lacune L1-09a) :
  - fonction publique : pension sur le traitement indiciaire (point d'indice, part des primes en hausse) et
    proratisation plus faible ;
  - part croissante de carrières incomplètes (migrants) ;
  - pensions différenciées par sexe ;
  - mortalité différentielle : elle accroît la pension moyenne du stock, et joue donc dans le sens opposé ;
  - convention du COR pour Agirc-Arrco après 2027 (P6b, ci-dessous).
- **Salaires de M8.** Le salaire réel de p10 baisse de 0,15 %/an en 2025-2030, puis croît de 0,48 %/an
  (2030-2036) et de 0,67 %/an (2036-2045). Avec un salaire réel de +0,7 %/an (COR), la masse 2025-2036 de M9 ne
  change presque pas : +0,03 pt/an pour V0, +0,02 pour V6. La pension à liquidation dépend des 25 dernières années
  de salaires (`p_sensibilite_salaires.md`). L'effet devient sensible (+0,13 pt/an) avec la règle P6b indexée sur
  les salaires.

## 3. Corrections proposées (options de `src/m9_retraites.py`, désactivées par défaut)

| Option | Nature | Δ masse 2036 seule (Md€) | Δ dette 2036 seule (pt) | Δ dette cumulée |
|---|---|---|---|---|
| P1 `PRIX_OBSERVES_REFERENCE = True` | erreur de données | −12,6 (niveau) | +0,07 | +0,07 |
| P2 `LIQUIDATION_AOD_INTEGRALE = True` | mécanisme | −11,7 | −0,29 | −0,22 |
| P3 `LISSAGE_GENERATION = True` | artefact numérique | +11,3 | +1,21 (seule) | −0,25 |
| P4 `ANNEE_DEBUT_POINTS = 1996` | règle historique | −20,7 | −0,86 | −1,10 |
| P5 `PHASE_25_ANS = True` | règle historique | −7,5 | −0,27 | −1,31 |
| P6a `REGLES_AGIRC_ARRCO_COR = "observe"` | faits 2025-2026 | −2,0 | −0,33 | **−1,64** |
| P6b `REGLES_AGIRC_ARRCO_COR = "cor"` | hypothèse (convention du COR) | −14,8 | −1,37 | −2,60 |

Dette publique 2036 de la référence p10, R0 à taux exogènes (`G.regime("R0")`) : 163,80 % du PIB ; 162,49 avec
P1-P5 ; **162,16 avec P1-P6a** ; 161,20 avec P6b en plus. Masse des pensions 2036 : 582,8 → 532,8 Md€
(14,41 → 13,17 % du PIB), dont ≈ 12 Md€ de pur niveau (P1). Méthode : la masse de la variante remplace celle de la
référence par le canal du calage (`ajust_pensions`, appliqué comme un programme), sans recalibrer la référence.
Les effets de bouclage (revenu des ménages, recettes) sont inclus, mais pas un recalage des cibles 2023-2031.

Pourquoi P3 seule relève la dette de 1,2 pt : la référence p10 contient la baisse artificielle du nombre de retraités
de 2026. Le lissage la déplace vers 2025, avant le point d'ancrage de la masse observée. Avec P2, l'effet de P3 est
nul (−0,03). Les deux options doivent être activées ensemble (L1-09b).

Activation recommandée : P1 à P6a, dans une configuration p11 (`labo/propositions/P_pensions_p11.md`). **Avant toute
activation, il faut ajouter ces options à la clé du cache** de `m8_reference.compte_reference` : sinon la référence
p10 en cache serait réutilisée sans erreur visible. P6b reste une variante d'hypothèse. Aucune correction n'est calée
sur le COR : P2 repose sur la règle légale, P4-P5 sur des règles historiques, P6a sur des décisions observées.

Les corrections P1-P6a expliquent donc 1,6 pt (P6b compris : 2,6 pts) des 5,8 pts de dérive des pensions par
rapport à la Commission. Le reste vient de quatre sources : la noria résiduelle (fonction publique, composition),
le niveau SESPROS plus large, le calendrier des effectifs, et les différences d'hypothèses (salaires, prix).

## 4. Tableau de confrontation

Intervalles [H] : ±0,2 pt pour les taux du COR (publiés au dixième, hypothèses macro différentes) ; ±5 % pour les flux
DREES.

| Cible | Modèle p10 → après P1-P6a | Écart (après) | Dans l'intervalle | Explication | Confiance |
|---|---|---|---|---|---|
| COR retraités 2025-2030 : 0,5 [0,3 ; 0,7] | 0,90 → 0,71 | +0,21 | non (limite) | P2, P3 ; calendrier des entrées et π [NV] | moyenne |
| COR retraités 2030-2045 : 0,8 [0,6 ; 1,0] | 0,65 → 0,63 | −0,17 | oui | calendrier : cumul 2025-2045 inférieur au COR | moyenne |
| COR pension moyenne 2025-2030 : 0,5 [0,3 ; 0,7] | 0,60 → 0,33 | −0,17 | oui | P4-P6a ; salaires réels M8 négatifs | moyenne |
| COR pension moyenne 2030-2045 : 0,1 [−0,1 ; 0,3] | 0,53 → 0,48 | +0,38 | non | fonction publique, migrants, Agirc-Arrco après 2027 (P6b → 0,36) | moyenne |
| COR dépenses 2025-2030 : 0,9 [0,7 ; 1,1] | 1,50 → 1,04 | +0,14 | oui | somme des deux lignes | moyenne |
| COR dépenses 2030-2045 : 0,9 [0,7 ; 1,1] | 1,19 → 1,11 | +0,21 | non (limite) | pension moyenne | moyenne |
| COR droit direct 2025 : 12,1 % PIB | 13,53 → 12,77 % | +0,7 pt | non | champ SESPROS plus large (OLD) ; P1 | haute (champ) |
| DREES entrées 2023 : 781 000 [742 ; 820] | 796 → 792 k | +1 % | oui | — | haute |
| DREES sorties 2023 : ≈ 560 000 [532 ; 588] | 551 → 555 k | −1 % | oui | — | moyenne (dérivé) |
| DREES noria 2015-2023 : 0,60 [0,45 ; 0,75] | 0,96 → 0,69 | +0,09 | oui (après), non (p10) | P4, P5 | moyenne |
| DREES entrants / stock 2023 : 0,93 [0,90 ; 1,00] | 1,15 → 1,11 | +0,18 | non | L1-09a ; complémentaires liquidées plus tard non comptées par la DREES | moyenne |

## 5. Incertitudes et limites

- La date de 1996 (P4) et la part de 28 % des régimes en points (ordre de grandeur, DREES) sont [NV]/[A]. Avec un
  début en 2004 au lieu de 1996, l'effet serait plus faible (non chiffré).
- P5 suppose un régime général et alignés à 45 % de la masse [A], et ne modélise pas la sélection individuelle des
  meilleures années (M9 utilise le salaire moyen agrégé).
- La pension moyenne de comparaison du COR porte sur les résidents en France, alors que M9 inclut les résidents à
  l'étranger.
- Écarts SESPROS / DREES : de 2020 à 2023, les effectifs SESPROS croissent de 0,57 %/an, contre 1,0 % pour la
  DREES. La croissance de la pension moyenne SESPROS (+0,45 %/an réel en 2015-2024) ne sert donc pas de test de la
  noria ; seule la colonne DREES « corrigée de la revalorisation » est utilisée.
- Les écarts de dette sont calculés sans recalibrer la référence : le recalibrage d'une configuration p11 donnerait
  le chiffre définitif.
- Interactions : M8 (salaires, prix et solde par `ajust_prestations`) ; m23 (configurations) ; m8_reference (clé du
  cache). Les variantes de règle (`liens_m8`) passent aussi par `Pensions.masse` : les options s'y appliquent dès
  qu'elles sont activées.

## 6. Tests et non-régression

- `tests/test_P_pensions.py` (5 tests, ≈ 13 s) : options désactivées par défaut ; report de liquidation ; trajectoire
  de la valeur de service ; noria historique ramenée sous 0,8 %/an et calage 2015 exact ; aucune baisse annuelle du
  nombre de retraités avec P2 + P3.
- `python3 labo/reference/non_regression.py comparer v40_lot0 p5` : écart relatif maximal 0,0.
- `pytest tests/test_lot0.py tests/test_non_regression_programmes.py` : 7 tests passés.
- Avec les options par défaut, la masse p10 recalculée est identique à `env.R["pensions"]` (582 828,689 M€ en 2036).

## 7. Fichiers

Modifié : `src/m9_retraites.py`. Six options désactivées par défaut ; `Pensions.pension_cellule` est extraite de
`masse` avec une arithmétique identique ; ajout de `_decalage_liquidation` et `_ecart_valeur_point` ; option de prix
dans `trajectoires_m8`.

Créés : `labo/fiches/P/p_commun.py`, `labo/fiches/P/p_decomposition.py`, `labo/fiches/P/p_sensibilite_salaires.py`,
`labo/fiches/P/resultats/p_decomposition.{json,md}`, `labo/fiches/P/resultats/p_sensibilite_salaires.md`,
`labo/fiches/P/RAPPORT.md`, `tests/test_P_pensions.py`, `labo/propositions/registre_P.yaml`,
`labo/propositions/P_pensions_p11.md`.
