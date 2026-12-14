# Configuration analytique A1 (gelée le 14 déc. 2026)

A1 est la configuration de travail de la phase G (simulation globale et rapport). Elle est **distincte du central historique publié** : p5, rapports v30/v40, empreinte `labo/reference/non_regression_v40_lot0.json`. Elle ne le modifie pas, et le central historique reste reproductible à l’identique.

Points d’entrée :
- code : `labo/fiches/G/g_commun.py` (`A1`, `conf()`, `variante_env()`, `traduction()`) ;
- empreinte : `labo/fiches/G/empreinte_A1.json`, vérifiée par `g05_empreinte_A1.py comparer` et `tests/test_non_regression_A1.py`.

Seules les traductions des déplacements de u\* sont modifiées, sur des copies (`labo/fiches/Z6/z6_commun.reviser`). Aucune option nouvelle n’est ajoutée au modèle.

## Paramètres et statut
| Élément | Valeur A1 | Origine | Statut |
|---|---|---|---|
| Socle | v2 (pG2 : lots 0 à 8, corrections des audits A2, Z1 à Z3) | doc 33-41 | validée (audits) |
| Architecture des dépenses | C1 (pAC1) : autres dépenses = volume d’ancrage × prix du PIB | Z3b, ARCHITECTURE_C1.md | provisoire (volume/PIB −0,36 ± 0,30 rejette l’élasticité unitaire) |
| Comptabilité de Z | résidu explicite, sans imputation (`fermeture_comptable False`) | Z5, Z6 | provisoire (convention) ; le rejet de Z en consommation fictive est **validé** |
| Fermeture ρ | 0,20 (référence et programmes) | Z2, Z5, Z6 | **non identifiable** (demi-vie de 4 à 7 ans pour ρ de 0,10 à 0,35) |
| Réaction salariale γ | −0,40, β fixé à 0,01829 | Z1, Z6 | provisoire |
| u\* des programmes | révisé central (Mélenchon 1,32 ; Philippe 0,42 ; Le Pen 0) | Z6 §1 | provisoire |
| Régime budgétaire | R2 central, effort de la référence imposé aux programmes (règle figée) | v40 | convention (lecture A) |
| Lecture | A : mesures telles qu’annoncées, sans réaction budgétaire | — | convention |

## Variantes de robustesse (un élément modifié à la fois)
| Code | Modification |
|---|---|
| V_ustar_bas / V_ustar_haut / V_ustar_ancien | u\* bas, haut ou historique (Z6) |
| V_rho010 / V_rho035 | ρ 0,10 / 0,35 |
| V_g066 / V_g025 | γ −0,66 / −0,25 |
| V_sansZ | ρ 0, sans fermeture des variantes (test de résistance) |
| V_B | lecture B : objectifs budgétaires annoncés (m27.OBJECTIFS), à interpréter comme un effort requis |

## Ce qui n’est pas modifié
- Le central p5 et les empreintes v40.
- Les traductions historiques (`traductions()` de C).
- Le code de M8 (non-régression p5 = 0).
