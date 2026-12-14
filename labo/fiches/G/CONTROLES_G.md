# Contrôles avant rédaction (14 déc. 2026) — configuration A1, sans modification de A1 ni du central historique

## Contrôle 1 — Couverture des 66 mesures (`g02_couverture.py`, `resultats/g02_couverture.csv`)
Classification homogène :
- **modélisée** : canal et paramètre publiés ;
- **simplifiée** : mesure entière, mais par un canal ou une composition supposés [H] ;
- **partiellement modélisée** : une partie de la mesure est omise ;
- **non modélisée** : aucun effet en lecture A. Les objectifs globaux en sont une sous-classe, traitée par la lecture B.

| | Modélisée | Simplifiée | Partielle | Non modélisée (dont objectifs) | Total |
|---|---|---|---|---|---|
| Mélenchon | 15 | 14 | 1 | 6 (1) | 36 |
| Le Pen | 2 | 7 | 1 | 6 (2) | 16 |
| Philippe | 2 | 2 | 2 | 8 (2) | 14 |
| **Total** | **19** | **23** | **4** | **20 (5)** | **66** |

Montants annoncés (Md€, valeur absolue, hors objectifs) :

| | Modélisés | Simplifiés | Partiels | Non modélisés |
|---|---|---|---|---|
| Mélenchon | 102,6 | 77,5 | 8,0 | 0 |
| Le Pen | 10,3 | 62,8 | 18,6 | 17,5 |
| Philippe | 2,0 | — | — | — |

Philippe ne chiffre presque aucune mesure : la couverture n’y est pas mesurable en montant. Six de ses douze mesures (hors objectifs) ne sont pas modélisées. **C’est le programme le moins bien couvert.**

Effet potentiel des absences quantifiables (`g08_omissions.py` : sensibilités sur A1, non intégrées). Écart de dette en pts de PIB, 2031 / 2036 / 2046 :

| Mesure absente | Hypothèse de chiffrage | Dette | Conséquence sur les conclusions |
|---|---|---|---|
| Le Pen P09 : économies de retraite « corrections » | 17,5 Md€ (fourchette 15-20), en prestations [H] | −0,4 / −2,2 / −9,4 (fourchette : −1,9 à −2,5 en 2036) | Dette de Le Pen +11,3 → ≈ +9 en 2036 ; +32 → ≈ +23 en 2046. **Le signe ne change pas.** |
| Philippe H04 : +20 % pour les enseignants | 2 × 3,64 Md€ (amendement chiffrant +10 %), soit 7,3 Md€ [H canal] | +0,2 / +0,8 / +3,5 | Dette de Philippe +0,4 → ≈ +1,2 en 2036. Reste non concluant. |
| Philippe H10 (famille), H07 (chômage), H13 (agences) ; Le Pen P14, P15 (CFE), P16 ; Mélenchon L12 (au-delà de 2 SMIC), L25 (carburants) | aucun montant ni barème publié | non quantifiable | À signaler. Pour L12, les travaux parlementaires et Bozio-Wasmer ne trouvent pas d’effet significatif sur l’emploi des exonérations au-delà de 2,5 SMIC : l’effet sur u\* est probablement faible, et le gain budgétaire n’est pas chiffré. |

Ordre de grandeur pour une mesure non chiffrée : 1 Md€ permanent de solde primaire (prestations) ≈ 0,12 pt de dette en 2036 et 0,54 pt en 2046 sous A1 (déduit de P09).

## Contrôle 2 — Portée des écarts à la référence
Partager la même référence ne suffit pas à rendre les écarts fiables. Quatre tests ont été menés.

**(a) Position cyclique et règle de la référence.** Avec la référence sans règle budgétaire (R0), le chômage de référence revient à 6,9 % (u ≈ u\*), et la dette de référence monte à 255 % en 2046, contre 216 % en R2. Les écarts des programmes ne changent pas en 2031 et 2036 (à 0,1 pt près), et changent de moins de 2 pts en 2046. **Les écarts ne dépendent pas de la dérive conjoncturelle de la référence.**

**(b) Prime souveraine endogène** (au-delà de 90 % de dette). Sans prime, la dette de référence en 2046 tombe à 201 % (intérêts 7,3 % du PIB au lieu de 9,9 %). Écarts de dette :

| Programme | 2036, avec prime | 2036, sans prime | 2046, avec prime | 2046, sans prime |
|---|---|---|---|---|
| Mélenchon | −12,8 | −10,8 | −3,8 | **+0,6** |
| Le Pen | +11,3 | +10,3 | +32,4 | **+24,2** |
| Philippe | +0,4 | +0,2 | −14,8 | −12,8 |

La prime amplifie les écarts de 2046 de façon non linéaire, d’autant plus que la référence est endettée.

**(c) Effet dénominateur.** On décompose l’écart de ratio en deux parts :
- un **écart en euros** : (D_a − D_b) / Y_b ;
- un **effet de dénominateur** : D_a × (1/Y_a − 1/Y_b), proportionnel au niveau de dette.

| | Mélenchon 2036 | Mélenchon 2046 | Le Pen 2036 | Le Pen 2046 | Philippe 2036 | Philippe 2046 |
|---|---|---|---|---|---|---|
| Écart total | −12,8 | −3,8 | +11,3 | +32,4 | +0,4 | −14,8 |
| En euros (dont intérêts) | −7,1 (−2,6) | −1,0 (−9,3) | +5,4 (+0,2) | +20,5 (+4,3) | +0,5 (+0,5) | −11,6 (0,0) |
| Dénominateur | −5,7 | −2,8 | +5,9 | +12,0 | −0,1 | −3,2 |

Pour Mélenchon et Le Pen, environ **la moitié de l’écart de dette de 2036 est un effet de dénominateur** : variation du PIB nominal multipliée par une dette de référence de 157 %. Avec une référence proche des projections externes (environ 125 à 145 % en 2035), cet effet serait réduit d’environ 10 à 20 % en 2036 ; en 2046, il est proportionnel au niveau de dette de la référence (par exemple −40 % pour une référence à 130 %). Les écarts de dette restent de même signe, mais leur ampleur dépend du niveau de la référence. Ce calcul est un ordre de grandeur indicatif, pas une simulation.

**(d) Interaction avec la fermeture.** Zdev atteint −4,2 % du PIB pour Mélenchon en 2036 (écart de PIB −3,0 %), +2,5 % pour Philippe (+2,5 %) et −0,9 % pour Le Pen (−3,4 %). Les écarts de PIB de Mélenchon et de Philippe à 10 ans sont donc des écarts de **potentiel**, atteints parce que la fermeture y ramène l’économie. Ceux de Le Pen viennent surtout de l’offre (population active).

**Conclusion du contrôle 2**
- Les écarts de 2031 et 2036 (PIB, emploi, prix, solde) ne dépendent ni de la position cyclique de la référence ni de la prime.
- Les **écarts de dette de 2036** sont **conditionnels au niveau de la référence** pour environ la moitié de leur ampleur : effet de dénominateur et intérêts. Leur signe reste stable.
- Les **écarts de dette de 2046** sont **conditionnels** à la fois au niveau de la référence, à la prime et à la fermeture. Ils sont présentés en éventail.
- Les écarts de PIB de Mélenchon et de Philippe sont conditionnels à la convergence vers le potentiel (Z).

## Distribution par décile sous A1 (`g07_deciles.py`)
La méthode du lot 6 est appliquée aux trajectoires A1 : statique M10 (Philippe : microsimulation L4-01), dynamique M16, services M43 à part. Contrôle de fiabilité : la somme des canaux microéconomiques est comparée au RDB réel macroéconomique.

| Programme | Somme micro 2036 | RDB macro 2036 | Résidu | Écart D1 − D10 (pts) | Pauvreté (pt) |
|---|---|---|---|---|---|
| Mélenchon | +2,95 % | +0,64 % | **−2,3** (de −1,9 à −2,9 selon les variantes) | +10,0 (de +9,9 à +11,5) | −1,6 (de −1,3 à −2,8) |
| Le Pen | −1,03 % | −1,18 % | −0,15 | −4,9 (de −4,4 à −5,3) | +0,4 |
| Philippe | +0,13 % | +0,42 % | +0,29 (jusqu’à +0,65) | −6,8 (de −5,7 à −7,3) | +0,1 |

Verdict :
- **Mélenchon** : le résidu dépasse l’effet moyen. Les niveaux par décile, le pouvoir d’achat moyen micro et la pauvreté **ne sont pas assez fiables et sont écartés**.
- **Le profil relatif** (D1 − D10 : progressif pour Mélenchon, régressif pour Le Pen et Philippe) est stable dans les 6 variantes. Le résidu est agrégé et ne porte pas sur ce profil. Il est publiable comme **résultat conditionnel**, en écart D1 − D10 uniquement.
- **Le Pen** : résidu faible ; les niveaux sont publiables (D1 −6,5 %, D10 −1,6 % en 2036).
- **Philippe** : la baisse de D1 (−5,5 à −6,7 %) vient de la mesure statique sur le RSA ; elle est robuste. L’effet moyen est inférieur au résidu et n’est donc pas concluant.
- Aucun résultat du v40 n’est repris.
