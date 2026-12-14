```{=latex}
\appendix
\renewcommand{\thechapter}{\Alph{chapter}}
```

# Configuration A1 et paramètres

A1 est la configuration analytique de référence du rapport. Elle est distincte du central historique p5 (rapport v40), qui reste reproductible à l’identique (empreinte de non-régression inchangée). Description complète : `labo/CONFIGURATION_A1.md`. Empreinte et test : `labo/fiches/G/empreinte_A1.json`, `tests/test_non_regression_A1.py`.

| Paramètre | Valeur A1 | Variantes | Origine |
|---|---|---|---|
| Socle | v2 (pG2 : lots 0-8, audits A2, Z1-Z3) | — | doc. 33-41 |
| Architecture des autres dépenses | C1 : volume d’ancrage × prix du PIB | — | Z3b (Eurostat : élasticité volume / PIB −0,36 ± 0,30) |
| Comptabilité de Z | résidu explicite | — | Z5, Z6 |
| Vitesse de retour ρ | 0,20 | 0,10 ; 0,35 ; sans fermeture | Z2, Z5 (demi-vie de 4 à 7 ans) |
| Réaction des salaires au chômage | −0,40, pente β fixée (0,0183) | −0,25 ; −0,66 | Z1, Z6 |
| Chômage structurel des programmes | révisé central (annexe C) | bas, haut, historique | Z6 |
| Régime budgétaire | R2 figé, prime de risque centrale | R0 ; sans prime | lot 1 |
| Horizon | 2027-2047 | — | — |

# Corpus des mesures et traduction

La liste complète des 66 mesures, avec leur montant, leur canal, leur classe et l’hypothèse de traduction, figure dans `labo/fiches/G/resultats/g02_couverture.csv`. Le tableau ci-dessous en donne la synthèse.

| | Modélisée | Simplifiée | Partielle | Non modélisée | dont objectifs globaux |
|---|---|---|---|---|---|
| Mélenchon | 15 | 14 | 1 | 6 | 1 |
| Le Pen | 2 | 7 | 1 | 6 | 2 |
| Philippe | 2 | 2 | 2 | 8 | 2 |

Mesures non modélisées (hors objectifs) :

| Programme | Mesure | Motif |
|---|---|---|
| Mélenchon | L12 : fin des exonérations de cotisations au-delà de 2 SMIC | montant non publié |
| Mélenchon | L25 : blocage du prix des carburants | coût dépendant du prix de marché |
| Mélenchon | L36 : retour à 60 ans | objectif de mandat, hors paquet 2027 |
| Mélenchon | L37, L38 : épargne réglementée, contrôle des capitaux | pas de canal |
| Le Pen | P09 : « corrections » sur les retraites (15-20 Md€) | mesures non détaillées ; sensibilité −2,2 pts de dette en 2036 |
| Le Pen | P14 : famille ; P15 : CFE | barème ou montant non publié |
| Le Pen | P16 : priorité nationale | pas de canal ; incompatibilité européenne |
| Philippe | H04 : enseignants +20 % | masse salariale ; sensibilité +0,8 pt de dette en 2036 |
| Philippe | H07 : chômage limité à 12 mois | montant non chiffré |
| Philippe | H09, H10, H13, H14 : carence, famille, agences, nucléaire | pas de canal ou de barème |

Mesures partielles :
- L21 : montant de 8 Md€ retenu, inférieur à une revalorisation générale ;
- P08 : capitalisation non représentée ;
- H05 : capitalisation collective non représentée ;
- H06 : exonération des heures supplémentaires non chiffrée.

# Chômage structurel par mesure (révision Z6)

| Programme et mesure | Historique | Basse | **Centrale A1** | Haute | Justification |
|----------------------|------|------|------|------|----------------------------------|
| Mélenchon — SMIC (composition) | 1,01 | 0,51 | **1,01** | 1,69 | élasticité de l’emploi au coût relatif de 0,3 à 1,0 (Kramarz-Philippon, 2001) |
| Mélenchon — SMIC (courbe de salaire) | 0,65 | 0 | **0** | 0 | double compte supprimé |
| Mélenchon — cotisations (L11) | 0,53 | 0 | **0,26** | 0,53 | 0,024 pt par Md€ (CICE : 100 000 à 160 000 emplois pour 18 Md€, France Stratégie 2020) |
| Mélenchon — assurance chômage | 0,05 | 0 | **0,05** | 0,10 | Le Barbanchon, Rathelot, Roulet (2019) |
| **Mélenchon, total** | 2,24 | 0,51 | **1,32** | 2,32 | |
| Philippe — bascule impôts de production / aides | 1,20 | 0 | **0,42** | 1,20 | part des exonérations dans les aides au sens large : 73,8 sur 211 Md€ (Sénat 2025) |
| Philippe — RSA | −0,28 | −0,28 | **0** | 0 | effet de participation, non structurel |
| **Philippe, total** | 0,92 | −0,28 | **0,42** | 1,20 | |
| Le Pen — immigration | −0,11 | −0,11 | **0** | 0 | effet de composition, sorti de u\* |
| Le Pen — TVA (coin) | 0 | −0,20 | **0** | 0 | non vérifié, borne basse seulement |

# Trajectoires annuelles et tableau comparatif

Données complètes, 2026-2047 :
- 22 indicateurs, pour la référence et les trois programmes : `labo/fiches/G/resultats/g01_A1_annuel.csv` ;
- tableau comparatif 2031, 2036 et 2046 pour les 11 variantes : `g03_tableau_comparatif.csv` ;
- indicateurs complémentaires (PIB par habitant, productivité, commerce extérieur, intérêts) : `g12_complements.csv`.

| Référence A1 (niveaux) | 2027 | 2031 | 2036 | 2046 |
|---|---|---|---|---|
| Croissance réelle (%) | 0,3 | 1,2 | 1,0 | 0,4 |
| Inflation (%) | 2,4 | 1,6 | 1,6 | 2,0 |
| Chômage (%) | 8,3 | 8,5 | 8,9 | 9,5 |
| Chômage structurel (%) | 7,4 | 7,0 | 7,0 | 7,0 |
| Solde public (% du PIB) | −5,8 | −7,1 | −8,3 | −10,9 |
| Dette publique (% du PIB) | 120 | 134 | 157 | 216 |
| Charge d’intérêts (% du PIB) | 3,0 | 4,4 | 5,9 | 9,9 |
| Demande résiduelle Z (% du PIB) | −0,2 | 0,5 | 1,6 | 3,8 |

# Robustesse : variantes et classements

Les onze variantes sont décrites en annexe A. Pour chaque indicateur, horizon et programme, `g03_robustesse.csv` donne la valeur A1, les bornes entre variantes et le statut. `g03_classements.csv` donne l’ordre des programmes et le nombre de variantes dans lesquelles il est identique.

Règle de statut :
- **robuste** : même signe dans toutes les variantes ;
- **conditionnel** : changement de signe dans une seule famille, qui est nommée ;
- **non concluant** : changement de signe dans plusieurs familles, ou dans les familles u\* ou ρ ;
- seuil de signe : 5 % de la valeur centrale, avec un minimum de 0,05.

# Décompositions par groupe de mesures

Chaque groupe de canaux est simulé seul ; l’interaction est le reste (`g04_canaux_*.csv`). Dette en points de PIB, 2036 (2046) :

| Groupe | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| Dépenses publiques et investissement hors APU | −10,0 (−9,3) | +1,0 (−3,0) | −2,0 (−7,8) |
| Prestations, dont pensions | −0,6 (+1,3) | +2,5 (+10,2) | −3,7 (−10,6) |
| Prélèvements | −20,1 (−53,3) | −2,5 (−5,4) | +10,7 (+24,8) |
| Salaires, coût et durée du travail, u\*, TVA | −0,6 (+12,8) | +4,4 (+13,3) | −8,8 (−22,4) |
| Population active, emploi des seniors | +5,3 (+12,8) | +11,5 (+35,9) | −6,3 (−19,9) |
| Interaction | +13,2 (+31,9) | −5,5 (−18,6) | +10,6 (+21,0) |

L’interaction atteint 32 points en 2046 : la décomposition n’est pas additive à long terme.

# Lecture B

Les cibles sont celles du corpus (m27.OBJECTIFS) :
- Mélenchon : stabilisation de la dette en 2032 ;
- Le Pen : déficit de 3 % en 2030 ;
- Philippe : déficit sous 2,5 % en 2032.

Répartition de l’effort :
- Mélenchon : impôts des ménages ;
- Le Pen : consommation publique 60 %, prestations 40 % ;
- Philippe : prestations deux tiers, consommation publique un tiers.

Séries annuelles : `g01_V_B_annuel.csv`, `rapport_materiaux/f_lecture_B.csv`.

# Pont entre le rapport v40 et A1

Étapes cumulatives : `g06_pont_*.csv` (chapitre 11). Les traductions des mesures sont identiques jusqu’à la dernière étape, qui applique la révision du chômage structurel.

# Fermeture, demande résiduelle Z et portée des écarts

Les dossiers Z5 et Z6 (`labo/fiches/Z5`, `Z6`) documentent :
- la comptabilité de Z : le rejet de son imputation aux ménages ;
- les demi-vies associées à ρ ;
- le rôle de u\*, qui n’agit qu’à travers la fermeture.

Les contrôles de portée des écarts figurent dans `labo/fiches/G/CONTROLES_G.md` :
- effet de dénominateur ;
- prime de risque ;
- référence sans règle budgétaire ;
- interaction avec Z.

# Distribution : méthode et contrôle de cohérence

La méthode reprend celle du lot 6 :
- effet statique de la microsimulation M10 (Philippe : microsimulation dédiée de la baisse des effectifs du RSA, L4-01) ;
- effet dynamique M16, calculé sur les trajectoires A1 ;
- services publics individualisables (M43), publiés à part dans le bilan d’efficacité.

Contrôle : la somme des effets microsimulés est comparée au revenu disponible réel macroéconomique.

| 2036 | Micro | Macro | Écart | Publication |
|---|---|---|---|---|
| Mélenchon | +2,95 % | +0,64 % | −2,31 | profil relatif seulement |
| Le Pen | −1,03 % | −1,18 % | −0,15 | niveaux |
| Philippe | +0,13 % | +0,42 % | +0,29 | premier décile seulement |
| Combinaison C1 | +0,50 % | +1,06 % | +0,57 | profil |

Fichiers : `g07_deciles_*.csv`, `g07_global_*.json`, `g07b_groupes_*.csv`, `g10_*.csv`, `g11_*.csv`.

# Sources, registre des incertitudes et traçabilité

**Sources externes citées**

- Insee, *Dette des administrations publiques au sens de Maastricht*, Informations rapides n° 322, 19 décembre 2025 (117,4 % du PIB au 3^e^ trimestre 2025).
- FMI, *France : 2026 Article IV Consultation* (déficit 2025 de 5,1 % du PIB) ; *France : 2025 Article IV Consultation*, rapport n° 25/179 (procédure pour déficit excessif, objectif 2029).
- OCDE, *Études économiques de l’OCDE : France 2026* (dette de 115,5 % du PIB en 2025 ; charge d’intérêts de 1,3 % du PIB en 2020 et 2,1 % en 2025).
- Oxford Economics, « France’s debt burden is set to become much heavier », 17 octobre 2025.
- France Stratégie, *Évaluation du CICE, synthèse des travaux d’approfondissement*, septembre 2020.
- Sénat, rapport n° 808 (2024-2025) de la commission d’enquête sur l’utilisation des aides publiques aux grandes entreprises (211 Md€ au sens large en 2023) ; Haut-commissariat à la Stratégie et au Plan (2025), 111,9 Md€ au sens strict.
- Bozio A. et Wasmer É., *Les politiques d’exonérations de cotisations sociales : une inflexion nécessaire*, octobre 2024 ; Assemblée nationale, rapport d’information de la MECSS (Ferracci, Guedj), 2023.
- Assemblée nationale, amendement au PLF 2026 chiffrant une revalorisation de 10 % des enseignants à 3,64 Md€.
- Kramarz F. et Philippon T. (2001), « The impact of differential payroll tax subsidies on minimum wage employment », *Journal of Public Economics*.
- Le Barbanchon T., Rathelot R. et Roulet A. (2019), « Unemployment insurance and reservation wages », *Journal of Public Economics*.

**Sources internes.**
- Corpus des programmes : `src/m27_corpus.py`, sources par mesure.
- Paramètres : `labo/registre_traduction_v2.md`, `modele/14_registre_parametres.md`.

**Registre des incertitudes.** Entrées G-01 à G-08 (phase G), Z4 à Z6 et A2 dans `labo/registre_lacunes.yaml`.

**Reproduire les résultats.** Scripts `labo/fiches/G/g01` à `g14`, puis `rapport_A1/figures.py` et `rapport_A1/compiler.sh`. Les trajectoires complètes (`*.pkl`) ne sont pas versionnées ; elles sont régénérées par `g01`.
