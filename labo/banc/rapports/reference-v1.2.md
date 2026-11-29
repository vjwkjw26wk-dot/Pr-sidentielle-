# Banc d'essai de la référence v1.2 (29 novembre 2026)

Code : branche `labo` après fusion de `audit-v1.2` ; empreinte du code `8e85cf00e86a`, données `164985166342`, environnement `f6b5511669ee` (identique à celui de la v1.0). Traductions des programmes : v1.2 (AUDIT central).

## Trajectoire de référence et chocs standard

Identiques à la v1.0 (écart nul) : la v1.2 ne modifie que la traduction des programmes, pas le moteur ni l'environnement.

| Choc | 1 an | 5 ans | 10 ans | 19 ans |
|---|---|---|---|---|
| conso_publique | 1.24 | 0.75 | 0.30 | 0.03 |
| investissement_public | 0.66 | 0.77 | 1.13 | 2.08 |
| transferts_menages | 0.54 | 0.46 | 0.24 | 0.18 |
| cotisations_employeurs | 0.69 | 0.56 | 0.30 | 0.10 |
| impots_production | 0.09 | 0.03 | -0.04 | -0.02 |

## Programmes (lecture A, v1.2) et reproductibilité

| Candidat | PIB 5/10/20 ans (%) | Dette 5/10/20 ans (pt PIB) | Écart à la campagne v1.2 enregistrée (phase9) |
|---|---|---|---|
| melenchon | +0.37 / -1.60 / -2.16 | -17.6 / -31.0 / -57.1 | 0.0e+00 |
| le_pen | -1.95 / -2.89 / -3.64 | -0.3 / -1.6 / -3.3 | 0.0e+00 |
| philippe | +1.20 / +2.71 / +4.38 | +4.6 / +9.0 / +16.8 | 0.0e+00 |

La campagne v1.2 est reproduite **exactement** pour les trois candidats. Avec les traductions v1.0 (drapeaux AUDIT désactivés), le même code reproduit **exactement** la campagne v1.0 (phase7) : écart maximal 0.0e+00 ; banc v1.0 dans le code v1.2 contre banc v1.0 sur le gel : 0 alerte, écart nul.


## Confrontation à Mésange


| cible                                                  |   horizon |   modele |   reference |   ecart |
|:-------------------------------------------------------|----------:|---------:|------------:|--------:|
| mesange2017_investissement_public                      |         1 |     0.66 |        1.31 |   -0.65 |
| mesange2017_investissement_public                      |         5 |     0.77 |        0.93 |   -0.16 |
| mesange2017_investissement_public                      |        10 |     1.13 |        0.57 |    0.56 |
| mesange2017_cotisations_employeurs                     |         1 |     0.69 |        0.2  |    0.49 |
| mesange2017_cotisations_employeurs                     |         5 |     0.56 |        0.97 |   -0.41 |
| mesange2017_cotisations_employeurs                     |        10 |     0.3  |        1.29 |   -0.99 |
| mesange2017_population_active (PIB pour −1 % d'actifs) |         1 |     0.41 |        0.04 |    0.37 |
| mesange2017_population_active (PIB pour −1 % d'actifs) |         5 |     0.59 |        0.23 |    0.36 |
| mesange2017_population_active (PIB pour −1 % d'actifs) |        18 |     0.76 |        0.88 |   -0.12 |
