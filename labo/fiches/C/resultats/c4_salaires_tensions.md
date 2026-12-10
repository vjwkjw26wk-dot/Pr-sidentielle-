# C4 — Pénuries de main-d'œuvre, salaires relatifs et production (panel UE, Eurostat)

Panel : 27 pays × 3 secteurs × 2005-2024 ; part moyenne d'entreprises citant le manque de main-d'œuvre : 16.2 % ; écart type intra (pays × secteur) : 11.2 pts.

| Équation | Variable | Coefficient | Erreur type | N | Pays |
|---|---|---|---|---|---|
| W_niveau_retarde | pen_1 | 0.00019 | 0.00023 | 1512 | 27 |
| W_niveau_retarde_hors_2020_2021 | pen_1 | 0.00026 | 0.00024 | 1352 | 27 |
| W_contemporain | penurie | 0.00038 | 0.00029 | 1512 | 27 |
| Q_penurie_et_demande | penurie | 0.00101 | 0.00058 | 1512 | 27 |
| Q_penurie_et_demande | demande | -0.00095 | 0.00048 | 1512 | 27 |
| Q_variation_penurie | pen_d | -0.00022 | 0.00065 | 1272 | 27 |
| Q_variation_penurie | dem_d | -0.00206 | 0.00046 | 1272 | 27 |

Lecture : coefficient W = surcroît de croissance annuelle (log) du salaire par salarié d'un secteur, relativement aux autres secteurs du même pays la même année, par point de pourcentage d'entreprises du secteur déclarant une pénurie l'année précédente.

France, part d'entreprises citant le manque de main-d'œuvre (%) :

|   annee |   construction |   industrie |   services |
|--------:|---------------:|------------:|-----------:|
|    2005 |           38.6 |         5.1 |        9.5 |
|    2006 |           45.4 |         7   |       11.8 |
|    2007 |           49   |         8.3 |       15.3 |
|    2008 |           34.9 |         8.8 |       14.3 |
|    2009 |           12.2 |         2.7 |        5.7 |
|    2010 |           11.3 |         3.4 |        7.4 |
|    2011 |           15.4 |         6.6 |        9.8 |
|    2012 |           13.6 |         6.2 |        8.1 |
|    2013 |           11   |         7.6 |        5.8 |
|    2014 |            8.8 |         7.8 |        6.5 |
|    2015 |            7.1 |         7.2 |        7.3 |
|    2016 |            9.5 |         8.6 |        9.1 |
|    2017 |           20   |         8.6 |       15.2 |
|    2018 |           34.9 |        13.2 |       19.2 |
|    2019 |           43.5 |        13.6 |       19.3 |
|    2020 |           32.2 |         9.8 |        9.5 |
|    2021 |           37.8 |        10.5 |       12.4 |
|    2022 |           45.3 |        19.2 |       23.6 |
|    2023 |           44   |        19.7 |       21.2 |
|    2024 |           34.1 |        13.8 |       12.6 |
