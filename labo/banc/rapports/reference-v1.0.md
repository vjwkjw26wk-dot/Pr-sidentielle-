# Banc d'essai de la référence v1.0 (29 novembre 2026)

Empreintes : code `99f788bd7474`, données `164985166342`, environnement `f6b5511669ee`, commit `45e4b81` (branche labo). Durée : 1653 s.

## Trajectoire de référence (R2 figé, taux exogènes)

| Année | PIB (vol.) | Chômage (%) | Solde (% PIB) | Dette (% PIB) | Inflation (%) |
|---|---|---|---|---|---|
| 2026 | 2,493 | 8.14 | -5.40 | 117.4 | 2.37 |
| 2031 | 2,585 | 8.47 | -6.98 | 132.8 | 1.64 |
| 2036 | 2,676 | 9.20 | -8.14 | 155.8 | 1.77 |
| 2046 | 2,837 | 9.49 | -11.98 | 224.6 | 1.69 |

## Multiplicateurs des chocs standard (≈ 0,5 pt de PIB, dès 2028)

| Choc | 1 an | 5 ans | 10 ans | 19 ans |
|---|---|---|---|---|
| conso_publique | 1.24 | 0.75 | 0.30 | 0.03 |
| investissement_public | 0.66 | 0.77 | 1.13 | 2.08 |
| transferts_menages | 0.54 | 0.46 | 0.24 | 0.18 |
| cotisations_employeurs | 0.69 | 0.56 | 0.30 | 0.10 |
| impots_production | 0.09 | 0.03 | -0.04 | -0.02 |

## Programmes (lecture A) et reproductibilité de la campagne v1.0

| Candidat | PIB 5/10/20 ans (%) | Dette 5/10/20 ans (pt PIB) | Écart max. à la campagne enregistrée |
|---|---|---|---|
| melenchon | +1.84 / -0.54 / -1.07 | -20.1 / -38.1 / -73.6 | 0.0e+00 |
| le_pen | -1.95 / -2.89 / -3.64 | -0.3 / -1.6 / -3.3 | 0.0e+00 |
| philippe | +0.96 / +2.45 / +4.08 | +5.3 / +8.4 / +13.2 | 0.0e+00 |

La campagne v1.0 est reproduite **exactement** (écart nul) pour les trois candidats.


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
