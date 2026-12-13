# Sources empiriques du calibrage v2 (retraites, commerce extérieur)

Règle : un nombre n'est marqué **vérifié** que s'il a été lu dans la publication originale (PDF ou page de l'éditeur).
Nature : **causal** (estimation identifiée), **descriptif**, **simulation** (sortie d'un modèle), **calibrage**.
Lecture effectuée le 29/11/2026. Les PDF ont été lus par extraction de texte : quand l'extraction était illisible
(coefficients des équations de Mésange), le nombre n'est pas repris.

## 1. Retraites — effets d'un relèvement de l'âge légal sur l'emploi

| Nombre | Source originale | Population / données | Horizon | Méthode | Nature | Statut |
|---|---|---|---|---|---|---|
| Statut à 60 ans, générations 1952-53 vs 1950-51 : retraite −40,2 pts ; emploi RG +13,5, emploi hors RG +1,7, chômage +13,3, maladie +1,4, invalidité +5,9, inactivité +4,4 | Rabaté S., Rochut J., « Employment and substitution effects of raising the statutory retirement age in France », COR, séance du 19/10/2016, doc. n°11 | Échantillon interrégimes CNAV au 1/20 ; salariés du régime général ; exclut carrières longues (RACL), fonctionnaires, indépendants | Court terme (statut à 60 ans) | Doubles différences entre générations | Causal | Vérifié |
| Report vers les autres prestations ≈ 1/3 de l'économie de pensions (31,5-32,1 %) | idem | idem | CT | Calcul comptable sur les effets causaux | Causal + comptable, indicatif | Vérifié |
| Part en emploi des actifs supplémentaires : (13,5 + 1,7) / (13,5 + 1,7 + 13,3) = **0,53** | Calcul à partir de la ligne précédente | idem | CT | — | Dérivé (causal) | Calcul propre |
| Activité à 60 ans +24 pts (H), +22 pts (F) ; emploi +17 / +16 pts ; chômage +7 / +6 pts | Dubois Y., Koubi M., « Relèvement de l'âge de départ à la retraite : quel impact sur l'activité des seniors de 60 ans et plus ? », Insee Analyses n°30, janvier 2017 | Enquêtes Emploi 2008-2014 ; générations 1951-52 (traitées) vs 1949-50 ; fin d'études à 18 ans ou plus | CT | Quasi-expérience (doubles différences) | Causal | Vérifié |
| Part en emploi des actifs supplémentaires : 17/24 = **0,71** (H), 16/22 = **0,73** (F) | Calcul | idem | CT | — | Dérivé (causal) | Calcul propre |
| Activité 19-22 pts plus élevée | Dubois, Koubi, document de travail Insee G2016/08 | idem + Destinie | CT | idem | Causal | Vérifié (cohérent avec l'Analyse) |
| Δ emploi / Δ activité des 60-64 ans 2010-2019 : 0,89 | Calcul M9 sur Eurostat `lfsa_argan` | 60-64 ans | 9 ans | Rapport de différences | **Descriptif** (mêle conjoncture et réforme) | Valeur v1.2, **non retenue en v2** |
| Activité des 60-64 ans : 17,4 % (F) / 20,0 % (H) en 2010 → 34,4 / 36,5 % en 2019 → 44,9 / 45,6 % en 2024 | Eurostat `lfsa_argan` (données de M9) | 60-64 ans | — | — | Descriptif | Vérifié (données) |

Retenu (M31.RETRAITE) : **k_relèvement = 0,62** (milieu de 0,53-0,73), fourchette testée 0,53 / 0,73 et 0,89 (v1.2).
Les deux estimations causales sont de court terme et portent sur l'âge de 60 ans ; leur extrapolation à 64-65 ans et au
long terme est une hypothèse.

## 2. Retraites — effets macroéconomiques et budgétaires simulés

| Nombre (+1 an d'âge d'ouverture des droits, montée en charge immédiate) | Source | Méthode | Nature | Statut |
|---|---|---|---|---|
| DG Trésor : PIB +0,1 / +0,5 / +0,7 % (2 ans / 5 ans / LT) ; emploi +29 / +142 / +210 milliers ; chômage 0 ; solde primaire +0,1 / +0,2 / +0,2 pt ; solde du système de retraite +0,1 / +0,4 / +0,5 pt | COR, séance du 26/03/2026, doc. n°2, tableau 4 p. 8 | Approche comptable + Prisme (CNAV) ; maintien déterministe dans le statut d'emploi | Simulation | Vérifié (attribution des colonnes : 2 ans, 5 ans, LT — lecture du tableau, la colonne « 1 an » est vide pour la DG Trésor) |
| I-MIP : PIB +0,28 / +0,44 / +0,93 % ; emploi +114 / +172 / +229 ; chômage −0,2 / −0,3 / −0,4 pt ; solde primaire +0,18 / +0,27 / +0,42 pt | idem | Modèle macro + Prisme | Simulation | Vérifié |
| OFCE : PIB +0,11 / +0,36 / +0,78 % ; emploi +50 / +140 / +230 ; chômage +0,56 / +0,31 / 0,0 pt ; solde primaire +0,12 / +0,13 / +0,22 pt | idem | Emod + Prisme | Simulation | Vérifié |
| Effet sur le solde public à LT +0,3 à +0,7 pt (texte p. 8) | idem | — | Simulation | Vérifié ; correspond à la ligne « solde du système de retraite », pas au solde primaire |
| Décomposition du solde (pensions, autres prestations, recettes) | idem p. 9 | — | Qualitative seulement | Aucun chiffre publié |

Non trouvé en source originale dans le temps imparti : Trésor-Éco spécifique sur la réforme de 2023 (chiffrage par
poste) ; données CNAV sur les carrières longues 2012 (le décret de 2012 n'est documenté que par Rabaté-Rochut : générations 1952
éligibles, emploi +38,2 / retraite −54,4 pts ; 1953 : +14,1 / −24,8). Les éléments du rapport de recherche antérieur qui ne
figurent pas ci-dessus ne sont **pas** considérés comme vérifiés.

## 3. Abaissement de l'âge, substitution, remplacement

| Paramètre | Valeur | Base | Nature |
|---|---|---|---|
| k_abaissement (part en emploi des actifs sortants) | 0,75 | Taux d'emploi / taux d'activité des 60-64 ans ≈ 0,93 (Eurostat 2024) ramené vers le bas parce que les sortants marginaux sont plus souvent chômeurs | Descriptif + hypothèse |
| Remplacement des emplois libérés | 0 / **0,25** / 0,5 | Aucune estimation causale française ; la littérature internationale rejette le remplacement « un pour un » (pas de chiffrage repris ici) | Hypothèse |
| Substitution hors assurance chômage | 0,08 / **0,12** / 0,17 de l'économie de pensions | Rabaté-Rochut : report total ≈ 1/3 ; part invalidité + maladie dans les transitions indemnisées ≈ 35 % | Dérivé, indicatif |
| Transmission âge légal → âge effectif | 1 (M9 brut) / **0,6** / 0,5 | M9 : profil estimé 2003-2019, tout le profil d'activité se décale ; le COR (Prisme) donne 210-230 milliers d'emplois à LT, soit ≈ 60 % de M9 × 0,62 | Estimé (M9) / comparaison à une simulation |
| Productivité relative des seniors maintenus | 1 | Approche comptable de la DG Trésor (salaire moyen par tête) | Hypothèse |

## 4. Commerce extérieur

| Nombre | Source | Population / période | Méthode | Nature | Statut |
|---|---|---|---|---|---|
| Exportations marchandes : élasticité à la compétitivité-prix 0,05 (T) / 0,27 (1 an) / 0,47 (2 ans) / 0,66 (5 ans) / **0,73** (LT) ; demande mondiale 0,73 → 1 | Bardaji J. et al., « Le modèle macroéconométrique Mésange : réestimation et nouveautés », Insee-DG Trésor, document de travail G2017/04, section 3.6.1 | France, trimestriel | MCE estimé | Causal (équation estimée) | Vérifié (profils lisibles ; coefficients des équations illisibles dans l'extraction) |
| Exportations DAI : compétitivité LT 0,77 (1992T1-2014T4) ; services exposés 0,81 | idem | idem | MCE | Estimé | Vérifié |
| Importations marchandes : élasticité au prix d'importation 0 (T) / −0,06 / −0,20 / −0,32 / **−0,35** (LT) ; demande 1,17 → 1 | idem, section 3.6.2 | trimestriel 1984-2014 | MCE | Estimé | Vérifié |
| Importations DAI : compétitivité LT 0,44 ; énergie 0 ; services exposés 0,29 | idem | idem | MCE | Estimé | Vérifié |
| TUC | idem | — | Absent des équations de commerce ; présent dans l'équation de prix de production DAI | — | Vérifié |
| Exportations (M7, annuel 1997-2019, forme en différences) : −0,59 (t = −2,4) ; sous-périodes −0,46 / −0,69 ; 1997-2024 −0,68 | `labo/fiches/V2/v201_commerce_estimation.py` | Comptes nationaux annuels, demande = importations de l'UE | MCO | Estimé (propre) | Reproductible |
| Exportations en MCE (même données) : LT −1,07 (é.-t. 0,93), λ t = −1,8, demande LT 0,56 ; instable entre sous-périodes (LT −2,1 ; −4,5) | idem | — | MCO | Non identifié | — |
| Importations (M7, MCE avec tendance de pénétration) : prix LT −0,16 (é.-t. 0,14) ; sans tendance −1,6 (é.-t. 0,7, λ non significatif) ; 2009-2019 sans tendance −0,82 (é.-t. 0,16) | idem | — | MCO | Non identifié de façon robuste | — |

Retenu pour p5x : exportations = estimation M7 (−0,59, inchangée) ; importations LT = **0,35 calibré sur Mésange 2017**
(estimation externe) ; variantes 0,16 (M7) et 0,8 (borne haute). Les valeurs −1,0 et 0,6 de la version précédente
de p5x sont abandonnées (aucune justification économétrique). La TUC n'entre que dans la variante exploratoire p5x_cap.
