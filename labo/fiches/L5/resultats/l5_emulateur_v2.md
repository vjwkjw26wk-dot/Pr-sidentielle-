# Émulateur v2 (pF3, R2, 2046)

## Test d'additivité

| indicateur   | combinaison   | programme    |   effet_joint |   somme_effets |   interaction |
|:-------------|:--------------|:-------------|--------------:|---------------:|--------------:|
| dette_pt     | pF3_r35_zf    | melenchon    |         10.46 |          12.84 |         -2.37 |
| dette_pt     | pF3_r35_zf    | le_pen       |          3.77 |           4.26 |         -0.49 |
| dette_pt     | pF3_r35_zf    | philippe     |         -5.04 |          -5.86 |          0.83 |
| dette_pt     | pF3_r35_zf    | philippe_alt |         -5.69 |          -6.78 |          1.08 |
| dette_pt     | pF3_r10_zf    | melenchon    |        -29.95 |         -32.47 |          2.52 |
| dette_pt     | pF3_r10_zf    | le_pen       |         -6.42 |          -6.88 |          0.46 |
| dette_pt     | pF3_r10_zf    | philippe     |         12.29 |          13.22 |         -0.93 |
| dette_pt     | pF3_r10_zf    | philippe_alt |         15.52 |          16.76 |         -1.24 |
| dette_pt     | pF3_r35_phi0  | melenchon    |         23.61 |          22.97 |          0.64 |
| dette_pt     | pF3_r35_phi0  | le_pen       |         -1.36 |           0.27 |         -1.63 |
| dette_pt     | pF3_r35_phi0  | philippe     |        -10.26 |         -10.01 |         -0.24 |
| dette_pt     | pF3_r35_phi0  | philippe_alt |        -11.17 |         -11.14 |         -0.03 |
| PIB_%        | pF3_r35_zf    | melenchon    |          0.12 |           0.09 |          0.03 |
| PIB_%        | pF3_r35_zf    | le_pen       |         -0.29 |          -0.28 |         -0.01 |
| PIB_%        | pF3_r35_zf    | philippe     |         -0.04 |          -0.04 |          0.01 |
| PIB_%        | pF3_r35_zf    | philippe_alt |         -0.04 |          -0.03 |         -0.01 |
| PIB_%        | pF3_r10_zf    | melenchon    |          0.05 |           0.01 |          0.05 |
| PIB_%        | pF3_r10_zf    | le_pen       |          0.37 |           0.35 |          0.01 |
| PIB_%        | pF3_r10_zf    | philippe     |         -0.13 |          -0.11 |         -0.02 |
| PIB_%        | pF3_r10_zf    | philippe_alt |         -0.13 |          -0.1  |         -0.02 |
| PIB_%        | pF3_r35_phi0  | melenchon    |          0.19 |           0.2  |         -0.02 |
| PIB_%        | pF3_r35_phi0  | le_pen       |          0.03 |          -0    |          0.04 |
| PIB_%        | pF3_r35_phi0  | philippe     |         -0.06 |          -0.07 |          0.01 |
| PIB_%        | pF3_r35_phi0  | philippe_alt |         -0.1  |          -0.1  |          0.01 |

## dette_pt

|              |   central pF3 |   moyenne |    p10 |    p90 |    min |   max |   P(>0) |
|:-------------|--------------:|----------:|-------:|-------:|-------:|------:|--------:|
| melenchon    |         25.3  |     31.41 |   2.96 |  48.27 |  -4.65 | 48.27 |    0.92 |
| le_pen       |         22.8  |     21.96 |  16.61 |  28.16 |  11.29 | 28.16 |    1    |
| philippe     |         -5.13 |     -8.08 | -15.14 |  -2.71 | -15.14 |  7.16 |    0.1  |
| philippe_alt |        -24.13 |    -26.98 | -35.26 | -20.86 | -35.26 | -8.61 |    0    |

## ordre (dette)

|                               |   poids |
|:------------------------------|--------:|
| melenchon > le_pen > philippe |    0.81 |
| le_pen > philippe > melenchon |    0.1  |
| le_pen > melenchon > philippe |    0.09 |

## PIB_%

|              |   central pF3 |   moyenne |   p10 |   p90 |   min |   max |   P(>0) |
|:-------------|--------------:|----------:|------:|------:|------:|------:|--------:|
| melenchon    |         -3.69 |     -3.64 | -3.9  | -3.38 | -4    | -3.38 |       0 |
| le_pen       |         -4.59 |     -4.58 | -4.87 | -4.35 | -4.87 | -3.96 |       0 |
| philippe     |          2.58 |      2.56 |  2.45 |  2.67 |  2.38 |  2.73 |       1 |
| philippe_alt |          3.55 |      3.52 |  3.4  |  3.66 |  3.33 |  3.7  |       1 |
