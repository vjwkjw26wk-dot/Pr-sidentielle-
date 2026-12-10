# Z2-01 — Équations de comportement exécutées (p13)

## emploi — Demande de travail (emploi en personnes), 25 branches (n = 575, R² = 0.66)

| coef | valeur | e.-t. | t |
|---|---|---|---|
| const | -0.4437 | 0.0670 | -6.6 |
| dlq | 0.2556 | 0.0435 | 5.9 |
| dlq_1 | 0.0181 | 0.0182 | 1.0 |
| dlh_1 | 0.3135 | 0.0578 | 5.4 |
| ecm_1 | -0.1948 | 0.0302 | -6.4 |
| rupture_2008 | 0.0029 | 0.0006 | 5.1 |

- élasticité de court terme aux volumes : 0.256
- vitesse d'ajustement λ : -0.195
- élasticité de long terme aux volumes (contrainte) : 1.000
- élasticité de long terme au coût réel (calibrée) : -0.450
- version libre : élasticité de long terme aux volumes : 0.454
- version libre : élasticité au coût réel : -0.218

## prix_va — Prix de la valeur ajoutée, 25 branches (n = 550, R² = 0.42)

| coef | valeur | e.-t. | t |
|---|---|---|---|
| const | 0.0119 | 0.0168 | 0.7 |
| dlclu | 0.7211 | 0.0756 | 9.5 |
| dlq | 0.1352 | 0.0561 | 2.4 |
| tucd | 0.0018 | 0.0008 | 2.1 |
| ecm_f | -0.1037 | 0.0296 | -3.5 |

- transmission de court terme du coût salarial unitaire : 0.670
- effet de court terme de la demande (volume) : 0.109
- effet d'un point de TUC au-dessus de la normale (industrie) : 0.001
- vitesse de retour de la marge λ : -0.117
- version libre : transmission de long terme (1 = homogénéité) : 0.745

## investissement — Investissement (FBCF en volume), 25 branches : accélérateur (n = 575, R² = 0.30)

| coef | valeur | e.-t. | t |
|---|---|---|---|
| const | -0.7342 | 0.5085 | -1.4 |
| dlq | 0.6703 | 0.2042 | 3.3 |
| dlq_1 | 0.2561 | 0.0970 | 2.6 |
| li_1 | -0.2854 | 0.1088 | -2.6 |
| lk_1 | 0.1915 | 0.0963 | 2.0 |
| lq_1 | 0.1129 | 0.0481 | 2.3 |

- élasticité de court terme aux volumes : 0.670
- vitesse λ : -0.285
- long terme : élasticité aux volumes : 0.395
- long terme : élasticité au capital installé : 0.671

## investissement_snf — Investissement des sociétés non financières (agrégat) (n = 23, R² = 0.82)

| coef | valeur | e.-t. | t |
|---|---|---|---|
| const | -1.0237 | 0.3336 | -3.1 |
| dlq | 1.9457 | 0.3332 | 5.8 |
| dlq_1 | 0.2579 | 0.3835 | 0.7 |
| ecm_1 | -0.3952 | 0.1392 | -2.8 |
| tm_1 | 0.7390 | 0.5378 | 1.4 |
| lcu_1 | -0.0728 | 0.0244 | -3.0 |

- élasticité de court terme à la valeur ajoutée : 1.946
- vitesse λ : -0.395
- long terme : élasticité au coût d'usage du capital : -0.184
- long terme : semi-élasticité au taux de marge (par point de VA) : 0.019
- long terme : effet d'une baisse de 1 point du taux d'IS (≈ 25 %) : 0.002

## salaires — Salaire moyen par tête, secteur marchand (n = 22, R² = 0.40)

| coef | valeur | e.-t. | t |
|---|---|---|---|
| const | -0.0316 | 0.0203 | -1.6 |
| dlpc | 0.1948 | 0.1959 | 1.0 |
| dlprod | 0.2040 | 0.1476 | 1.4 |
| ecm_c_1 | -0.1367 | 0.0569 | -2.4 |

- indexation de court terme sur les prix à la consommation : 0.528
- effet de court terme de la productivité : 0.004
- vitesse de retour de la part des salaires λ : -0.103
- effet d'un point d'écart de chômage (calibré) : -0.003
- effet estimé librement (biaisé par la composition de l'emploi) : 0.001

## consommation — Consommation des ménages (volume) (n = 23, R² = 0.62)

| coef | valeur | e.-t. | t |
|---|---|---|---|
| const | -0.0366 | 0.0399 | -0.9 |
| dlrdb | 0.8532 | 0.2054 | 4.2 |
| ecart_1 | -0.2178 | 0.2109 | -1.0 |

- propension marginale de court terme (élasticité) : 0.853
- vitesse λ : -0.218

## importations — Importations (volume) (n = 23, R² = 0.96)

| coef | valeur | e.-t. | t |
|---|---|---|---|
| const | -3.0548 | 1.0895 | -2.8 |
| dld | 1.4645 | 0.0919 | 15.9 |
| dlprel | -0.1142 | 0.1014 | -1.1 |
| lm_1 | -0.6610 | 0.1495 | -4.4 |
| ld_1 | 0.9058 | 0.2258 | 4.0 |
| lprel_1 | -0.1076 | 0.0731 | -1.5 |
| t | 0.0039 | 0.0013 | 3.0 |

- élasticité à la demande, court terme : 1.465
- élasticité à la demande, long terme : 1.370
- élasticité-prix, long terme : -0.163
- tendance annuelle de pénétration : 0.006
- vitesse λ : -0.661

## exportations — Exportations (volume) (n = 23, R² = 0.85)

| coef | valeur | e.-t. | t |
|---|---|---|---|
| const | 0.0018 | 0.0047 | 0.4 |
| dldm | 0.7112 | 0.0944 | 7.5 |
| dlprel | -0.5947 | 0.1710 | -3.5 |

- élasticité à la demande mondiale : 0.711
- élasticité-prix : -0.595
- tendance des parts de marché (% par an) : 0.177
- forme à correction d'erreur : λ (t) : -0.247 (-1.6)

## transmission — Transmission des prix d'importation aux prix à la consommation (n = 27, R² = 0.69)

| coef | valeur | e.-t. | t |
|---|---|---|---|
| const | 0.0091 | 0.0020 | 4.5 |
| dlpm | 0.1803 | 0.0566 | 3.2 |
| dlpm_1 | 0.1868 | 0.0781 | 2.4 |
| dlclu | -0.1779 | 0.1836 | -1.0 |
| dlclu_1 | 0.1221 | 0.1266 | 1.0 |
| dlpc_1 | 0.2187 | 0.0622 | 3.5 |

- transmission immédiate b0 : 0.180
- transmission l'année suivante b1 : 0.187
- part transmise l'année même θ : 0.491
- sur 1998-2019 seulement : b0 : 0.275
- sur 1998-2019 seulement : b1 : -0.055

## logement — Investissement des ménages (logement) (n = 23, R² = 0.26)

| coef | valeur | e.-t. | t |
|---|---|---|---|
| const | -0.6677 | 0.4825 | -1.4 |
| dlrdb | 1.4837 | 0.3504 | 4.2 |
| ecart_1 | -0.2820 | 0.2021 | -1.4 |

- élasticité de court terme au revenu disponible réel : 1.484
- vitesse λ : -0.282

## revenus_d4 — Revenus de la propriété nets des ménages (n = 23, R² = 0.60)

| coef | valeur | e.-t. | t |
|---|---|---|---|
| const | -1.2376 | 0.6096 | -2.0 |
| dpibn | 0.8737 | 0.7609 | 1.1 |
| dpc | 3.0454 | 1.0106 | 3.0 |
| ecm_1 | -0.3662 | 0.1866 | -2.0 |
| r_1 | 0.0209 | 0.0117 | 1.8 |

- élasticité de court terme au PIB nominal : 0.874
- effet des prix : 3.045
- vitesse λ : -0.366
- long terme : semi-élasticité au taux long (par point) : 0.057

## revenus_ebe — Excédent brut et revenu mixte des ménages (n = 23, R² = 0.90)

| coef | valeur | e.-t. | t |
|---|---|---|---|
| const | -0.4664 | 0.2999 | -1.6 |
| dpibn | 0.8897 | 0.1904 | 4.7 |
| dpc | 0.8241 | 0.2341 | 3.5 |
| ecm_1 | -0.2282 | 0.1524 | -1.5 |
| r_1 | 0.0047 | 0.0022 | 2.1 |

- élasticité de court terme au PIB nominal : 0.890
- effet des prix : 0.824
- vitesse λ : -0.228
- long terme : semi-élasticité au taux long (par point) : 0.021

## Paramètres calibrés lus par M8

- E.PHILLIPS (gamma) : -0.0025
- beta_ws = gamma/lambda : 0.018288146274586883
- E.SIGMA_TRAVAIL : 0.45
- KAPPA_PRIX : 0.1
- MU_IMPORT : 0.0
- PSI_CHOMAGE : 0.3
- PSI_TAUX : 0.2
- ASYM_SALAIRES : 0.5
- OKUN : 1.5
- SIGMA_W : 1.0
- ALPHA_K : 0.35
- THETA_TRESORERIE : 0.1
- THETA_K_ANTICIPATION : 1.0
- THETA_C_PERMANENT : 0.65
- THETA_ANTICIPATION : 0.75
- RHO_V2 (fermeture_ecart) : 0.1
- fermeture_offre (reference) : 0.2
- theta_import : 0.49124047329843773
- ELAST_DELOC_ENERGIE : 0.15
- DELTA_USAGE : 0.07
- CONTENU_IMPORT : {'c': 0.13, 'g': 0.06, 'fbc': 0.23, 'x': 0.33}
- comportements_env : None