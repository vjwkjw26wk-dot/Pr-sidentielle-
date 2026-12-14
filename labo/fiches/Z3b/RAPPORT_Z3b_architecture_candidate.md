# Arbitrage Z3b — architecture candidate des « autres dépenses » (14 déc. 2026)

Aucun changement du central publié : non-régression p5 = 0,0 ; central et écarts publiés reproduits (assertions z322). Ajouts : option `regle_autres_depenses = "desagregee"` avec `autres_depenses_parts` (défaut inactif) ; colonne de sortie `prix_fbcf_idx` (sans effet sur les résultats).
Scripts : z321 (sous-postes, données Eurostat gov_10a_main via DBnomics), z322 (configurations), z323 (réconciliation). Architecture A (avec Z), R2 à effort central imposé, ancrage = référence centrale.
Correction mineure de Z3 bis : l'année de base des comptes du modèle est 2022, pas 2025.

## 1. Postes concernés et règle candidate

« Autres dépenses » du modèle = dépenses totales − consommation finale − prestations en espèces − intérêts, soit 11,5 points de PIB en 2024 :

| Sous-poste (Eurostat, APU) | 2024 (Md€) | Part | Volume / PIB réel (1997-2019) | Prix |
|---|---|---|---|---|
| Investissement (P51G) | 127,0 | 37,5 % | 0,14 ± 0,71 | prix FBCF 2,25 ± 0,66 ; PIB 2,88 ± 0,97 |
| Subventions (D3) | 57,7 | 17,0 % | −2,21 ± 0,79 (contracyclique) | non identifié |
| Autres transferts courants (D7) | 93,2 | 27,5 % | −0,41 ± 0,35 | prix PIB 1,92 ± 0,61 |
| Transferts en capital (D9) | 44,1 | 13,0 % | 0,48 ± 1,40 | non identifié |
| Autres (D29, NP, D5) | 16,5 | 4,9 % | −0,07 ± 0,55 | non identifié |
| **Total** | **338,5** | 100 % | **−0,36 ± 0,30** | prix FBCF 0,96 ± 0,33 ; PIB 1,55 ± 0,46 ; conso 0,47 ± 0,57 |

- La règle actuelle impose une élasticité unitaire du volume au PIB réel ; les données la rejettent nettement pour l'agrégat (−0,36 ± 0,30) et ne la soutiennent pour aucun sous-poste.
- L'indexation sur les prix est compatible avec les données ; les sous-postes sont trop bruités pour justifier des indices distincts.
- **Règle candidate (C1)** : volume d'ancrage (celui de la référence centrale) × prix du PIB ; le ratio porteur des mesures discrétionnaires des programmes est conservé et appliqué à cette base, sans double indexation. Hypothèse agrégée assumée, avec deux sensibilités : investissement au prix de la FBCF (C1s1) ; autres transferts courants, où figure la contribution européenne assise sur le revenu national, au PIB nominal (C1s2).
- Limite : la référence de chaque configuration reste la référence centrale (ancrage) ; la règle ne gouverne que la réponse aux écarts de prix et d'activité créés par les programmes.

## 2. Rémunérations publiques : règle actuelle conservée

Règle : salaire par tête = prix de t−1 × dérive réelle de +0,09 %/an (moyenne 2014-2021 hors crise : point d'indice, GVT, mesures catégorielles et primes confondus) ; effectifs séparés (emploi non marchand, 9,2 millions en 2022, +0,6 %/an de 2015 à 2024) ; mesures de point d'indice des programmes par `niveaux["salaire_public"]`. Les comptes nationaux ne permettent pas de séparer point d'indice, GVT, catégoriel et primes : limite publiée. Lien au salaire privé : sensibilité θ = 0 / 0,25 / 0,5, sans valeur centrale.

## 3. Réconciliation : pourquoi environ 12 points sans effet sur le PIB

Différence C1 − C0 pour chaque programme (références identiques, même effort, même périmètre de mesures ; pts du PIB 2046) :

| | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| **Δ écart de dette** | **+11,3** | **+12,4** | **−4,8** |
| Autres dépenses nominales (cumul 2027-2046) | +6,8 | +7,0 | −3,2 |
| Autres dépenses primaires (second tour) | 0,0 | 0,0 | 0,0 |
| Recettes (signe dette) | −0,1 | −0,1 | 0,0 |
| Solde primaire (signe dette) | +6,8 | +7,0 | −3,2 |
| Intérêts (effet boule de neige) | +4,6 | +5,5 | −1,6 |
| Dénominateur | −0,1 | −0,1 | 0,0 |
| Résidu | 0,0 | 0,0 | 0,0 |
| Dette nominale 2046 (Md€) | +555 | +579 | −236 |
| Autres dépenses réelles du programme / référence (C0 → C1) | +1,0 % → +4,7 % | −4,4 % → +0,2 % | +2,3 % → −0,1 % |
| PIB réel C1 / C0 | +0,03 % | +0,03 % | −0,01 % |

Lecture :
- Avec la règle actuelle, un programme qui réduit le PIB réel de 4,6 % (Le Pen) réduit automatiquement ses autres dépenses réelles de 4,4 % : environ 0,35 point de PIB par an d'économies non annoncées. C1 supprime cette économie implicite ; elle s'accumule (+7 points sur 20 ans) puis génère ses intérêts (+5,5).
- L'effet sur le PIB est négligeable parce qu'en architecture A la fermeture Z neutralise l'effet de demande des dépenses supplémentaires (Zdev ramène le chômage vers u*). Le canal est donc purement comptable : dépenses, puis intérêts. Le dénominateur ne joue pas.
- Chez Mélenchon, les mesures discrétionnaires sur ces postes sont conservées en volume (+4,7 % réel) au lieu d'être rognées par la baisse du PIB.

## 4. Les trois configurations (2046 ; référence identique : dette 202,8 %, solde primaire −0,2 pt, chômage 9,8 %)

| Configuration | Mélenchon dette / PIB réel | Le Pen dette / PIB réel | Philippe dette / PIB réel |
|---|---|---|---|
| Central publié (C0) | +22,2 / −3,7 % | +22,3 / −4,6 % | −9,8 / +2,4 % |
| **Candidate C1** (autres dépenses en volume × prix du PIB) | **+33,5 / −3,7 %** | **+34,8 / −4,6 %** | **−14,6 / +2,4 %** |
| C1 + salaire public θ = 0,5 | +39,3 / −3,7 % | +35,2 / −4,6 % | −8,8 / +2,4 % |
| Sensibilités de C1 : investissement au prix FBCF / transferts courants au PIB nominal | +29,9 / +30,4 | +35,0 / +31,3 | −13,9 / −13,3 |
| Sensibilité salariale θ = 0,25 | +36,4 | +35,0 | −11,7 |

Solde primaire 2046 (écart à la référence) : Mélenchon −2,1 (C0) → −2,5 (C1) ; Le Pen −1,3 → −1,9 ; Philippe +1,0 → +1,3.

## 5. Recommandation

- **C1 est suffisamment justifiée pour devenir l'architecture de référence de travail** (sans modifier le central historique) : la règle actuelle repose sur une élasticité unitaire au PIB réel que les données rejettent ; la candidate remplace une convention non fondée par une hypothèse plus faible (volume décidé, revalorisé par les prix), cohérente avec le traitement des autres postes et neutre pour la référence.
- Incertitudes à publier avec elle : composition par sous-poste (±3,5 points pour Mélenchon et Le Pen selon C1s1 / C1s2) ; indice de prix commun (FBCF ou PIB) non discriminé par les données ; ancrage du volume sur la référence centrale.
- Le lien salaires publics – privés reste une sensibilité distincte (θ = 0 à 0,5 : ±3 points pour Mélenchon, ±6 pour Philippe), sans valeur centrale.
- Le classement de la dette n'est pas modifié ; les écarts de Mélenchon et Le Pen augmentent d'environ un tiers, celui de Philippe d'environ la moitié.
