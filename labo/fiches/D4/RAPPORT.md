# D4 — Estimation empirique de φ (emploi public et chômage d'équilibre)

Arbitrage de Jean du 11/12 (option C) : estimer à partir des données la part φ
d'une variation d'emploi public qui modifie durablement le chômage, en séparant
les canaux ; à défaut d'un coefficient robuste, garder plusieurs scénarios.

Script : `d4_phi_emploi_public.py`. Résultats : `resultats/d4_phi.json|md`.
Données [D] : OCDE Economic Outlook n°120, emploi des administrations publiques
(EG), emploi total, population active, chômeurs, population 15-74 ans ;
22 pays, 1970-2025 (projections exclues) ; fichier `data/raw/oecd_eo120_emploi_public.csv`.

## Décomposition retenue

Pour un emploi public de plus (en part de la population 15-74 ans) :
dU = dLF − dEG − dEP, donc φ = −dU/dEG = 1 + dEP/dEG − dLF/dEG.

| Canal demandé | Mesure | Ce que disent les données |
|---|---|---|
| Substitution public / privé (et effets indirects de demande, non séparables en forme réduite) | dEP/dEG | ≈ 0 en panel (−0,07 à +0,23, jamais significatif) |
| Participation / sorties du marché du travail | dLF/dEG | +0,35 à +1,0, significatif dans toutes les spécifications de panel |
| Retour à l'emploi, délais de reconversion | profil des retards | effet sur le chômage −0,67 l'année du choc, puis reflux (+0,35 à 3 ans) : la moitié environ se résorbe en 3-4 ans |
| Asymétrie créations / suppressions | S5 | φ 0,47 (créations) contre 0,74 (suppressions, écart-type 0,35) : différence non significative |

## Résultats (φ, effets fixes pays et année, écarts-types groupés par pays)

| Spécification | φ | écart-type de dU/dEG |
|---|---|---|
| S1 différences annuelles, 1971-2025 | 0,59 | 0,14 |
| S2 cumul des retards 0-4 ans | 0,27 | 0,15 |
| S3 différences longues 5 ans | 0,52 | 0,18 |
| S4 instrument : variation retardée | 0,82 | 0,28 |
| S6 1990-2025, retards 0-4 | 0,19 | 0,27 |
| S7 1971-1999, retards 0-4 | 0,58 | 0,17 |
| S8 Europe continentale et nordique, retards 0-4 | 0,34 | 0,11 |
| S9-S10 France seule | −1,6 à −1,9 | 0,6-0,7 |

Littérature [L] : Algan, Cahuc et Zylberberg (Economic Policy, 2002), 17 pays
OCDE 1960-2000 : 100 emplois publics créés évinceraient environ 150 emplois
privés et ajouteraient environ 33 chômeurs, soit φ ≈ −0,33. Behar et Mok (FMI
2013, RDE 2019) : éviction complète ou quasi complète, soit φ ≈ 0.

## Lecture

1. **φ = 1 est rejeté.** Aucune spécification de long terme ne l'approche
   (S2 : 0,27 ± 0,15 ; S8 : 0,34 ± 0,11). Le scénario pD2 (périmètre
   « marchand ») est un cas extrême, non un scénario plausible.
2. **Aucun coefficient unique n'est identifié.** Le panel donne 0,2 à 0,6 ; la
   littérature 0 à −0,33. L'écart tient surtout à la participation (forte dans
   nos données, légèrement négative chez Algan et al.) et à la substitution.
3. **Biais connus, de sens opposés.** En panel, les cycles propres à chaque pays
   font monter ensemble emploi public et privé : dEP/dEG est biaisé vers le haut,
   donc φ aussi. En France seule, l'emploi public a été contracyclique
   (emplois aidés, recrutements en crise) : le biais est inverse et la
   régression n'a pas de sens causal ; elle n'est pas retenue.
4. **Dynamique.** L'effet sur le chômage est plus fort la première année
   (≈ 0,6-0,7) qu'à 4 ans (≈ 0,2-0,3). Le modèle applique un φ constant ; un φ
   décroissant dans le temps serait plus fidèle (lacune L2-D4b).
5. **Le modèle a une population active exogène.** Le canal de participation
   n'y existe pas ailleurs ; φ doit donc l'inclure, comme ici. Pas de double
   compte avec les mécanismes de demande : dEP/dEG est une forme réduite qui
   contient les effets indirects, mais φ ne s'applique qu'au ciblage de Z,
   pas aux équations de demande.

## Proposition (à arbitrer)

Pas de coefficient robuste : conserver trois scénarios documentés.

| Scénario | φ | Fondement |
|---|---|---|
| Éviction (borne basse) | 0 | Algan et al., Behar-Mok ; pC5 actuel |
| Panel, long terme | 0,25 | S2, S6, S8 (0,19-0,34) |
| Panel, court terme ou différences longues | 0,5 | S1, S3, S7 (0,52-0,59) |
| Cas extrême (sensibilité seulement) | 1 | rejeté par les données |

Le choix du scénario central modifie les conclusions sur le programme Le Pen
(dette 2046 : +17,5 avec φ = 0, +23,9 avec 0,25, +31,3 avec 0,5). Il relève
donc de l'arbitrage de Jean. Si un central est nécessaire, 0,25 est la valeur
la mieux soutenue par les estimations de long terme en panel, mais la
littérature publiée pointe plus bas.
