# Phase G — Simulation globale auditée (14 déc. 2026)

Branche `simulation-globale`, configuration analytique **A1** (voir `labo/CONFIGURATION_A1.md`). Le central historique p5 (rapport v40) n’est pas modifié : non-régression v40_lot0 / p5 = 0, et A1 a sa propre empreinte.
Tous les chiffres sont des **écarts à la référence** (même configuration, même régime R2 figé), sauf mention contraire. Horizon 2027-2047.

Scripts :

| Script | Rôle |
|---|---|
| `g_commun.py` | configuration A1 et variantes |
| `g01_campagne.py` | 10 variantes, trajectoires annuelles |
| `g02_couverture.py` | couverture des mesures |
| `g03_synthese.py` | tableau comparatif, robustesse, classements |
| `g04_canaux.py` | contributions par groupe de canaux |
| `g05_empreinte_A1.py` | empreinte de non-régression |
| `g06_pont.py` | pont entre v40 et A1 |

Résultats dans `resultats/` (CSV versionnés ; trajectoires `.pkl` non versionnées).

## 1. Tableau comparatif (A1, lecture A)
| | Mélenchon 2031 / 2036 / 2046 | Le Pen 2031 / 2036 / 2046 | Philippe 2031 / 2036 / 2046 |
|---|---|---|---|
| PIB réel (%) | −0,5 / −3,0 / −2,9 | −2,3 / −3,4 / −4,8 | +0,3 / +2,5 / +3,1 |
| Croissance réelle moyenne depuis 2026 (pt/an) | −0,10 / −0,30 / −0,15 | −0,46 / −0,34 / −0,24 | +0,05 / +0,25 / +0,16 |
| PIB nominal (%) | +5,5 / +3,9 / +1,3 | −2,7 / −3,6 / −4,9 | −0,2 / +0,1 / +1,6 |
| Prix à la consommation (niveau, %) | +3,5 / +4,0 / +2,1 | −0,5 / −0,4 / −0,4 | −0,1 / −1,3 / −0,7 |
| Emploi (milliers) | −49 / −667 / −887 | −727 / −1 022 / −1 429 | −574 / −107 / +344 |
| Chômage (pt) | −0,9 / +0,6 / +1,2 | −0,3 / −0,3 / −0,3 | +1,9 / +1,2 / +0,4 |
| Salaire réel (%) | +3,6 / +3,6 / +2,2 | +0,1 / +0,4 / +0,6 | +3,4 / +2,4 / +2,2 |
| Pouvoir d’achat, RDB réel (%) | +1,4 / +0,6 / −0,1 | −0,8 / −1,2 / −1,8 | 0,0 / +0,4 / +0,6 |
| Consommation (%) | +1,1 / −0,6 / −0,3 | −0,9 / −1,5 / −2,3 | 0,0 / +1,1 / +0,8 |
| Investissement FBCF (%) | +10,6 / +8,9 / +11,4 | −0,5 / −0,7 / −1,2 | +0,6 / +1,4 / +1,5 |
| Recettes (pt PIB) | +2,1 / +2,2 / +2,1 | +0,3 / +0,4 / +0,6 | −0,5 / −0,7 / −0,8 |
| Dépenses (pt PIB) | +0,7 / +2,1 / +2,4 | +1,0 / +1,8 / +3,7 | −0,1 / −1,3 / −2,6 |
| Solde (pt PIB) | +1,5 / +0,1 / −0,3 | −0,7 / −1,4 / −3,1 | −0,3 / +0,6 / +1,9 |
| **Dette (pt PIB)** | **−13,3 / −12,8 / −3,8** | **+5,1 / +11,3 / +32,4** | **+1,6 / +0,4 / −14,8** |

Référence A1 (niveaux) en 2027 / 2031 / 2036 / 2046 :

| | 2027 | 2031 | 2036 | 2046 |
|---|---|---|---|---|
| Croissance réelle (%) | 0,3 | 1,2 | 1,0 | 0,4 |
| Inflation (%) | 2,4 | 1,6 | 1,6 | 2,0 |
| Chômage (%) | 8,3 | 8,5 | 8,9 | 9,5 |
| Solde (% PIB) | −5,8 | −7,1 | −8,3 | −10,9 |
| Dette (% PIB) | 120 | 134 | 157 | 216 |
| Intérêts (% PIB) | 3,0 | 4,4 | 5,9 | 9,9 |

Trajectoires annuelles complètes : `resultats/g01_A1_annuel.csv`.

## 2. Couverture des mesures (`resultats/g02_couverture.csv`)
| | Traduites | Traduites, simplifiées | Objectif ou régime | Non modélisées | Total |
|---|---|---|---|---|---|
| Mélenchon | 18 | 13 | 1 | 4 | 36 |
| Le Pen | 4 | 5 | 2 | 5 | 16 |
| Philippe | 2 | 5 | 2 | 5 | 14 |

Mesures non modélisées et effet attendu de leur omission :
- **Mélenchon** : L12 (fin des exonérations au-delà de 2 SMIC, montant non publié), L25 (blocage des carburants), L37 et L38 (épargne réglementée, contrôle des capitaux).
- **Le Pen** : P09 (17,5 Md€ d’économies de retraite non détaillées, effet favorable sur la dette omis), P14, P16 (priorité nationale). P06 et P07 sont traitées comme des composantes de P05.
- **Philippe** : H04 (+20 % pour les enseignants, coût omis), H09 (carence), H10 (politique familiale, coût omis), H13 (agences), H14 (nucléaire et ZAN).

Les objectifs globaux (déficit, dette, enveloppes d’économies) relèvent de la lecture B.

Mesures simplifiées principales :
- Mélenchon L11 : répartition 50/50 entre ménages et entreprises [H].
- Philippe H11 : composition des aides recomposée (Z6), et H07 sans montant.
- Le Pen P03 : composition des économies liées à l’immigration non publiée.
- Le Pen P15 : montant non publié.

## 3. Robustesse (`resultats/g03_robustesse.csv`, `g03_classements.csv`)
Neuf variantes de la lecture A : u\* bas, haut, historique ; ρ 0,10 et 0,35 ; γ −0,66 et −0,25 ; sans Z.

Règle de classement :
- **robuste** : même signe dans toutes les variantes ;
- **conditionnel** : le signe change dans une seule famille (préciser laquelle) ;
- **non concluant** : le signe change dans u\* ou ρ, ou dans plusieurs familles.

| Résultat | 2036 | 2046 | Statut |
|---|---|---|---|
| Le Pen : PIB, emploi, consommation, pouvoir d’achat en baisse ; dette en hausse | dette +9 à +13 | dette +17 à +38 | **robuste** |
| Mélenchon : prix, salaire réel, investissement, recettes en hausse | prix +3,2 à +5,1 % | | **robuste** |
| Mélenchon : PIB et emploi en baisse | PIB −0,2 (sans Z) à −4,5 % | PIB −1,2 à −4,1 % | conditionnel (Z) en 2036, robuste en 2046 |
| Mélenchon : dette en baisse | −3,6 à −31,8 | −64 à +12 | **robuste en 2031-2036**, **non concluant en 2046** |
| Mélenchon : pouvoir d’achat | 0,0 à +2,4 % | −0,3 à +1,4 % | conditionnel (ρ) en 2036, non concluant en 2046 |
| Philippe : PIB en hausse, prix en baisse, salaire réel en hausse | PIB +0,5 à +3,5 % | +2,0 à +4,0 % | **robuste** |
| Philippe : chômage en hausse (37 heures) | +0,5 à +2,2 | | **robuste** en 2036, non concluant en 2046 |
| Philippe : dette | −4,6 à +10,8 | −24 à +22 | non concluant en 2036, **conditionnel (Z)** en 2046 (négative dans toutes les variantes avec fermeture) |

Classements :
- **PIB 2046** : Philippe > Mélenchon > Le Pen dans 9 variantes sur 9.
- **Emploi 2046** : même ordre, 9 sur 9.
- **Dette 2031** : Mélenchon < Philippe < Le Pen, 9 sur 9.
- **Dette 2036** : même ordre, 7 sur 9.
- **Dette 2046** : ordre instable (6 sur 9).

Il n’y a pas de classement unique des programmes : l’ordre dépend de l’indicateur et de l’horizon.

**Lecture B** (objectifs budgétaires annoncés). L’effort supplémentaire requis culmine à :
- **14 pts de PIB pour Le Pen** (déficit de 3 % en 2030) ;
- **10 pts pour Philippe** (2,5 % en 2032) ;
- **7 pts pour Mélenchon** (stabilisation en 2032) ;

au milieu des années 2030, parce que la référence dérive. Au-delà de 2032, la fermeture Z produit un **dépassement** : u − u\* devient négatif, et le PIB de Philippe en 2046 passe au-dessus de la lecture A. La lecture B n’est donc utilisée que comme **mesure de l’effort requis jusqu’en 2032**, pas comme trajectoire. Statut : non concluante au-delà de 2032.

## 4. Mécanismes : contributions par groupe de canaux (`resultats/g04_canaux_*.csv`)
Chaque groupe est simulé seul ; l’interaction est l’écart entre le total et la somme des groupes.

**Correction du 14 déc.** : `emploi_additionnel` (seniors maintenus en emploi, M9) avait d’abord été rangé par erreur dans les dépenses publiques. Il est rattaché à la population active.

Dette en pts de PIB, 2036 (2046) :

| Groupe | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| Dépenses publiques (consommation, investissement, autres dépenses) | −10,0 (−9,3) | +1,0 (−3,0) | −2,0 (−7,8) |
| Prestations, dont pensions | −0,6 (+1,3) | +2,5 (+10,2) | −3,7 (−10,6) |
| Prélèvements (recettes, cotisations, IS, marges) | **−20,1 (−53,3)** | −2,5 (−5,4) | +10,7 (+24,8) |
| Salaires, coût et durée du travail, u\*, niveaux (dont TVA pour Le Pen) | −0,6 (+12,8) | +4,4 (+13,3) | −8,8 (−22,4) |
| Population active et emploi des seniors (âge de la retraite, immigration, RSA) | +5,3 (+12,8) | **+11,5 (+35,9)** | −6,3 (−19,9) |
| Interaction | +13,2 (+31,9) | −5,5 (−18,6) | +10,6 (+21,0) |

Emploi en 2036, en milliers : principaux groupes (total) :

| Programme | Principaux groupes | Total |
|---|---|---|
| Mélenchon | dépenses +464 ; population active et seniors −619 ; coût du travail −504 | −667 |
| Le Pen | population active et seniors −841 ; dépenses −227 | −1 022 |
| Philippe | population active et seniors +369 ; coût et durée du travail −236 ; dépenses −172 | −107 |

Les mécanismes déterminants sont les suivants :
- **Mélenchon** : les prélèvements nouveaux et la dynamique nominale des dépenses réduisent la dette. Le coût du travail (SMIC, cotisations) et la retraite à 62 ans pèsent sur l’emploi. L’emploi public et l’investissement le soutiennent.
- **Le Pen** : la contraction de la population active (62 ans, immigration) explique la quasi-totalité de la baisse du PIB et de l’emploi, et l’essentiel de la hausse de la dette.
- **Philippe** : la population active (65 ans) et la durée du travail soutiennent le PIB. Les 37 heures et la baisse de l’emploi public réduisent l’emploi à 5 ans. La bascule impôts de production / aides coûte en recettes.

L’interaction atteint jusqu’à 13 pts en 2036 et 32 pts en 2046 (boule de neige, Zdev). **On ne peut pas présenter une décomposition additive de la dette** ; on en donne les ordres de grandeur en 2031-2036.

## 5. Audit
1. **Identités comptables** : les résidus B8g et B9 sont nuls dans toutes les simulations (10 variantes). L’identité emplois-ressources n’est pas bouclée : le résidu explicite Z vaut 3,8 % du PIB en 2046 dans la référence. C’est un défaut connu, documenté (Z5, Z6).
2. **Référence pessimiste (anomalie connue, registre)** :
   - la dette atteint 157 % en 2036 ; c’est au-dessus d’un scénario externe de blocage politique (Oxford Economics, octobre 2025 : environ 125 % en scénario central et 145 % en blocage, en 2035) ;
   - le régime R2 augmente l’effort budgétaire de façon continue, et la fermeture intégrale sur l’écart de production y répond avec retard : l’écart reste à −1,4 % et u − u\* monte à 2,5 pts ;
   - conséquence : **les niveaux ne sont pas des prévisions ; seuls les écarts entre programmes sont commentés**, et les écarts de 2046 sont amplifiés par la boule de neige (taux apparent supérieur à la croissance).
3. **Lecture B** : efforts irréalistes et dépassement dus à la fermeture (§3). Elle est traitée comme une métrique d’effort requis jusqu’en 2032.
4. **Pont avec le rapport publié v40** (`g06_pont`, dette 2036 / 2046 en pts) :

| Étape | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| S0 : p5, v40 publié (le rapport donne −16,2 / +9,5 / +11,2 en 2036) | −16,6 / −23,3 | +8,8 / +19,1 | +11,9 / +29,7 |
| S0b : socle v2 (pG2, lots 0 à 8, audits A2, Z1 à Z3) | −1,7 / +22,2 | +8,3 / +22,3 | +0,4 / −9,8 |
| S1 : + C1 (pAC1) | +0,7 / +33,5 | +11,8 / +34,8 | −0,1 / −14,6 |
| S2 : + résidu explicite | −3,9 / +19,8 | +11,4 / +32,3 | +1,0 / −10,2 |
| S3 : + γ −0,40, ρ 0,20 | −8,3 / +11,2 | +11,2 / +31,9 | +2,3 / −7,7 |
| S4 : + u\* révisé = **A1** | **−12,8 / −3,8** | **+11,3 / +32,4** | **+0,4 / −14,8** |

Conclusions du v40 révisées. Elles doivent être signalées dans le rapport, car elles viennent du socle v2, pas d’un recalibrage :
- **Pouvoir d’achat de Mélenchon** : +2,2 % en 2036 dans le v40, présenté comme robuste. Il est à **+0,6 %** dans A1 (0 à +2,4 selon les variantes). L’écart se fait dès le socle v2 (S0b : 0,0 %). Le v40 attribuait ce gain au prix de la valeur ajoutée plus dynamique que celui de la consommation, une hypothèse qu’il jugeait lui-même fragile.
- **Dette de Philippe** : +11 pts en 2036 et +19 en 2046 dans le v40 ; environ 0 et −15 dans A1, conditionnel à Z. Le changement de signe en 2046 se fait au socle v2.
- **Dette de Le Pen en 2046** : +21 dans le v40 ; +32 dans A1, à cause de C1 (dépenses indexées sur les prix, et non plus sur le PIB nominal).

Résultats qui restent stables du v40 à A1 :
- le PIB de Mélenchon (−2,8 contre −3,0 % en 2036) et la dette de Mélenchon et de Le Pen en 2031-2036 ;
- l’ordre des PIB.

5. **Ordres de grandeur** :
   - **Le Pen, −1,4 M d’emplois en 2046** : c’est une population active réduite, et non du chômage (−0,3 pt), ce qui est cohérent avec m29 et l’âge de 62 ans ;
   - **Mélenchon, investissement +11 %** : il est porté par le pôle public hors administrations publiques (100 Md€, L33) ;
   - **Philippe, chômage +1,9 pt en 2031** : c’est l’effet des 37 heures, déjà au v40 (+3,4) ; il est amorti par l’effet de C1 et de u\*.

   Aucune anomalie nouvelle n’a été trouvée sur ces points.

## 6. Incertitudes inscrites au registre
- **G-01** : référence pessimiste, niveaux non publiables.
- **G-02** : lecture B non concluante au-delà de 2032.
- **G-03** : décomposition de la dette non additive en 2046.
- **G-04** : couverture des mesures (14 non modélisées).
- **G-05** : conclusions du v40 révisées (pouvoir d’achat de Mélenchon, dette de Philippe).
