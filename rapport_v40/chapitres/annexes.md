# Paramètres principaux et statut
\label{ann:parametres}

| Paramètre | Valeur centrale | Fourchette | Statut | Source |
|---|---|---|---|---|
| Pente de la courbe de salaire β | 0,018 | 0,018-0,044 | [CAL] | Mésange (2017) |
| Pente effective au-dessus du chômage structurel | β × 0,5 | — | [CAL] | équation de salaire (v4.0, V7-PA-04) |
| Fermeture de demande ρ | 0,10 | p5x : fermeture explicite | [CAL] | Mésange |
| Élasticité-prix des exportations | −0,59 | — | [EST] | données annuelles ouvertes |
| Part des impôts sur les produits assise sur la consommation | 0,41 | 0,35-0,50 | [HYP] | TVA et accises ≈ 13 % de la consommation (v4.0, V7-03) |
| Emploi maintenu par actif senior supplémentaire | 0,62 | 0-0,73 (p5abs) | [EST] | Rabaté et Rochut (2016), Dubois et Koubi (2017) |
| Transmission âge légal → âge effectif | 0,6 | 0,5-1,0 | [CAL] | COR (2026) |
| Diffusion du SMIC (≤1,05 / 1,05-1,3 / 1,3-1,6 / 1,6-2 / >2 SMIC) | 100 / 50 / 25 / 10 / 0 % | basse / haute | [L] | Goarant et Muller (2011) ; Aeberhardt et al. (2017) |
| Élasticité de l'emploi au coût relatif (SMIC) | 0,6 | 0,3-1,0 | [L] | Kramarz et Philippon (2001) |
| Résorption annuelle de la diffusion du SMIC (micro) | 0,5 | — | [HYP] | v4.0 (V7-PA-03) |
| Part des salaires publics dans la masse salariale | 24,8 % | — | [OBS] | comptes 2025 |
| Érosion des droits de succession | 25 % | 10-40 % | [HYP] | v4.0 (V7-11) |
| Investissement hors APU : additionnalité | 0,5 | 0-1 ; requalification | [HYP] | v1.1 (A-01) |
| R&D : additionnalité / élasticité au niveau du PIB | 0,5 / 0,04 | 0,3-1,0 / 0,02-0,08 | [L]/[HYP] | Hall, Mairesse et Mohnen (2010) ; CNEPI (2021) |
| 37 heures : couverture / production par heure | 0,5 / 0,7 | 0,35-0,65 / 0,5-0,9 | [HYP]/[L] | Pencavel (2015) |
| Paquet migratoire (Le Pen) : part protégée des prestations | 0,60 | 0,35-1,0 | [HYP] | Conseil constitutionnel 2024-6 RIP |
| Propensions à consommer (D1 → D10) | 0,90 → 0,40 | plat / accentué | [CAL] | Insee Focus 338 |
| Mortalité D1/D10 | ×2,6 (hommes), ×2,0 (femmes) | — | [L] | Blanpain (2018) |
| Taux de validation des années (hommes / femmes) | 1,00 / 0,95 | ±15 % | [CAL] | DREES |
| Décote / surcote par trimestre | 1,25 % | — | [OBS] | Code de la sécurité sociale |
| OAT 10 ans | 4,89 % | 3,82-5,9 % | [OBS]/[HYP] | Eurostat |
| Règle d'or D : vitesse, frein, réaction, clé | 0,5 pt/an ; 0,25 pt ; 0,8 ; 60/40 | clés alternatives, plafond 6 pts | [HYP] | note documentaire, règlement (UE) 2024/1263 |
| Dépréciation du capital public | 6 % | — | [CAL] | CCF/FBCF = 0,86 (FIPECO, Insee) |

# Sensibilités
\label{ann:sensibilites}

Chaque ligne modifie une hypothèse dans la référence **et** dans le programme, ou retraduit les programmes (variantes de
traduction). Le tableau donne l'effet des programmes en 2036 sous cette hypothèse (modèle macroéconomique sans boucle
de consommation).

\petit
{{TABLE:t09_sensibilites}}
\finpetit

![Sensibilité de l'effet des programmes sur la dette en 2036 (écart à la valeur centrale).\label{fig:sensi}](figures/f11_sensibilites_dette.pdf){width=100%}

**Lecture.**

- **Sans effet matériel** : comportements de consommation, anticipations, base de l'IS, inflation importée, taux
  d'intérêt (±0,8 point de dette), productivité (±0,8 point).
- **Ampleur** : configuration du modèle (pente de la courbe de salaire, fermeture explicite), transmission de l'âge
  légal, diffusion et élasticité du SMIC, érosion des droits de succession.
- **Signe** :
  - emploi des seniors (p5abs) pour l'effet du programme Le Pen sur la dette ;
  - requalification de l'investissement hors APU pour celui du programme Mélenchon.
- **La traduction de l'immigration du programme Le Pen** (v3.0 contre v4.0) change sa dette de 2 à 3 points en 2036.

# Propagation des blocs de mesures à un an (2027)

\petit
{{TABLE:t11_blocs_2027}}
\finpetit

# Mesures isolées (criblage)

\petit
{{TABLE:t12_mesures_isolees}}
\finpetit

*Lecture hybride du niveau de vie (ménages de 2024, effets macroéconomiques reportés). Non fiable pour les mesures de
retraite. Éducation et santé ont le même canal dans le modèle (consommation publique) : une seule ligne. Prime
d'activité : la hausse porte sur le montant forfaitaire, ce qui étend fortement l'éligibilité.*

# Pouvoir d'achat par décile en 2031 (Mélenchon)
\label{ann:pa}

\petit
{{TABLE:t18_pouvoir_achat_2031}}
\finpetit

# Règle d'or : rendement de l'effort et variantes
\label{ann:regle}

Effet d'un effort permanent de 1 point de PIB (ex ante), réalisé par un seul instrument, sur le solde public (points de
PIB) et le PIB, par rapport au monde sans réaction (R0).

{{TABLE:t25_rendement_effort}}

Un point d'effort sur la consommation publique n'améliore le solde que de 0,2 point à cinq ans. Il réduit l'emploi
public et les cotisations et recettes qui lui sont liées, et son multiplicateur de court terme (1,4) dépasse celui du
choc composite de Mésange (0,8 à un an) [point d'audit]. Le rendement d'un effort sur les prestations ou les impôts des
ménages est d'environ 0,7 point. À vingt ans, le PIB revient près de la référence et le rendement dépasse 1 point grâce
aux intérêts évités.

\petit
{{TABLE:t17_regle_variantes}}
\finpetit

# Validation des carrières

{{TABLE:t15_liquidants}}

*Nouveaux retraités de moins de 75 ans, monde de référence.*

{{CHAP:annexe_registre}}

# Réconciliation des chiffres entre chapitres
\label{ann:reconciliation}

Un même effet peut apparaître avec des valeurs légèrement différentes selon la configuration de simulation utilisée.

| Configuration | Où | Différence avec la lecture centrale | Exemple (Mélenchon, dette 2036) |
|---|---|---|---|
| Centrale : p5, règle figée R2, dynamique avec boucle de consommation | chapitres 5 à 9, 12, 13 | — | −16,2 points |
| Macroéconomique sans boucle de consommation | sensibilités, enveloppes, Fisher, loyers | boucle de consommation absente (quelques dixièmes de point) | −15,9 points |
| Blocs de mesures | chapitres \ref{ch:blocs}, \ref{ch:melenchon} | chaque bloc seul ; la somme diffère du total (interactions) | somme des blocs −22 points ; programme complet −15,9 |
| Mesures isolées | chapitre \ref{ch:efficacite} | mesures de taille standard, lecture hybride du niveau de vie | — |
| Règle d'or D | chapitre \ref{ch:regle} | règle réactive au lieu de la règle figée ; écarts contre la référence soumise à la même règle | −12,5 points |
| Niveau de vie (micro) contre RDB réel (macro) | chapitres \ref{ch:pouvoir}, \ref{ch:niveau} | champ, pondération, conventions | NdV +2,1 % ; RDB +2,2 % |

Les valeurs de la v3.0 ne sont reprises qu'au chapitre \ref{ch:audit}, pour la traçabilité.

# Sources

**Statistique publique et données.**

- Insee :
  - comptes de la Nation 2025 (Insee Première n° 2105-2106) ;
  - déficit et dette des APU (Informations rapides n° 78-79, 2026) ;
  - *Projections de population 2026* ;
  - recensement 2022 ;
  - Blanpain (2018), *Insee Première* n° 1687 ;
  - *Insee Focus* n° 338.
- DREES, *Les retraités et les retraites*, édition 2025.
- Cnaf, données allocataires.
- DGEF, premiers titres de séjour 2024.
- DGFiP, IRCOM.
- Eurostat, comptes nationaux et marché du travail.
- FIPECO (F. Ecalle), patrimoine des administrations publiques et investissement public.

**Modèles et évaluations.**

- DG Trésor et Insee, modèle Mésange (G2017/04).
- COR, documents de séance 2026.
- OFCE, document de travail 2026-9.
- FMI, *World Economic Outlook* (octobre 2014, chapitre 3 ; octobre 2026).
- Bom et Ligthart (2014).
- Ramey (2020).
- France Stratégie (2020, CICE).
- CAE :
  - notes n° 47 et n° 63 sur les règles budgétaires ;
  - Martin et Trannoy (2019) sur les impôts de production.
- OCDE (2021), contribution budgétaire des immigrés.
- Chojnicki, Ragot et Sokhna (2018).

**Règles budgétaires.**

- Règlement (UE) 2024/1263.
- Recommandation du Conseil sur la France (PSMT 2025-2029).
- Blanchard, Leandro et Zettelmeyer (2021).
- Darvas et Wolff (Bruegel, 2021-2022).
- Pisani-Ferry et Mahfouz (2023).
- Ardanaz et al. (2021).
- Règles britanniques (Charter for Budget Responsibility 2024).
- Frein à l'endettement suisse.
- Article 115 de la Loi fondamentale allemande et réforme de 2025.

**Littérature mobilisée par l'audit.**

- Marché du travail :
  - Kramarz et Philippon (2001) ;
  - Goarant et Muller (2011) ;
  - Aeberhardt, Givord et Marbot (2016) ;
  - Cengiz et al. (2019) ;
  - Harasztosi et Lindner (2019).
- Durée du travail :
  - Chemin et Wasmer (2009) ;
  - Estevão et Sá (2008) ;
  - Crépon, Leclair et Roux (2004) ;
  - Pencavel (2015).
- Patrimoine et innovation :
  - Goupille-Lebret et Infante (2018) ;
  - Kopczuk et Slemrod (2001) ;
  - Hall, Mairesse et Mohnen (2010) ;
  - CNEPI (2021).
- Retraites : Bozio (2011).

**Projet.**

- Rapports v3.0 et v4.0.
- Audits V7 :
  - traduction ;
  - pouvoir d'achat ;
  - dette ;
  - efficacité.
- Registre des lacunes.
- Note documentaire sur la règle d'or (1er décembre 2026).
