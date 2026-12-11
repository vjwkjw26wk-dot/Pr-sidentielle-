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

---

## Documentation demandée par Jean (11 déc., 9 h 37) avant intégration

### 1. Définition mathématique et unité

Notations : EG emploi public (administrations publiques et emplois directement financés, `emploi_additionnel`),
EP emploi privé, LF population active, U chômeurs ; toutes en personnes. Pour une variation durable ΔEG :

    φ = −ΔU / ΔEG          (sans unité : chômeurs en moins par emploi public en plus)
    p =  ΔLF / ΔEG         (actifs en plus par emploi public en plus)
    c = −ΔEP / ΔEG         (emplois privés évincés par emploi public)
    identité : φ = 1 − c − p

Dans le modèle (m8, bloc de fermeture), la cible de Z devient
`g1 = (u − u*) − (u_ref − u*_ref) + φ · 100 · ΔEG(t−1) / LF(t−1)` ; Z annule g1 à long terme, donc
Δu = −φ · 100 · ΔEG / LF (u en points). φ est appliqué avec un an de retard, à l'écart d'emploi public par rapport
à la trajectoire de référence du même régime.

### 2. Méthode économétrique

- Échantillon : 22 pays OCDE (EO120), annuel 1970-2025, 1 001 observations en différences annuelles.
- Normalisation : chaque variable divisée par la population de 15-74 ans (et non par la population active, ce qui
  permet de mesurer p séparément).
- Spécifications : différences premières (S1), retards distribués 0-4 ans (S2), différences longues de 5 ans non
  chevauchantes (S3), niveaux (S12) ; effets fixes pays et année dans toutes (les effets année absorbent les cycles
  communs) ; sous-périodes et sous-échantillons (S6-S8).
- Contrôles : aucun dans la spécification de base ; S11 ajoute la croissance du PIB (comparabilité avec Behar-Mok ;
  c'est un « mauvais contrôle », car il absorbe une partie de l'effet de demande de l'emploi public).
- Endogénéité : (i) effets fixes année ; (ii) S4 instrumente par la variation retardée d'un an (instrument interne,
  faible si l'emploi public suit le cycle avec retard) ; (iii) pas d'instrument externe disponible. Les cycles propres
  à chaque pays restent une source de biais (vers le haut pour φ en panel, vers le bas pour la France seule).
- Inférence : écarts-types groupés par pays (22 groupes).

| Spécification | φ | IC 90 % |
|---|---|---|
| S1 différences annuelles | 0,59 | [0,36 ; 0,82] |
| S2 retards 0-4 ans (cumul) | 0,27 | [0,02 ; 0,51] |
| S3 différences 5 ans | 0,52 | [0,22 ; 0,82] |
| S4 instrument retardé | 0,82 | [0,36 ; 1,28] |
| S6 1990-2025 | 0,19 | [−0,25 ; 0,63] |
| S7 1971-1999 | 0,58 | [0,30 ; 0,86] |
| S8 Europe continentale et nordique | 0,34 | [0,16 ; 0,52] |
| S11 contrôle de la croissance | 0,50 | [0,30 ; 0,70] |
| S12 niveaux (forme de la littérature) | −0,09 | [−0,29 ; 0,11] |

### 3. Court terme et long terme

Profil des retards (S2) : dU/dEG = −0,67 l'année même, −0,15 à un an, puis +0,10, +0,35 et +0,10 : l'effet sur le
chômage est fort à l'impact et se résorbe aux deux tiers en 3-4 ans. Court terme : φ ≈ 0,6-0,7 ; long terme : φ ≈
0,2-0,35 en différences, ≈ 0 en niveaux. Dans le modèle, la phase transitoire n'est pas portée par φ mais par la
dynamique de Z (vitesse ρ, chantier D5) : φ ne doit donc représenter que l'effet de long terme, d'où 0,25.

### 4. Comparabilité avec la littérature

- Algan, Cahuc et Zylberberg (2002) : 17 pays OCDE, 1960-2000, données annuelles en coupe et en séries regroupées ;
  100 emplois publics éviceraient environ 150 emplois privés et ajouteraient environ 33 chômeurs (φ ≈ −0,33), avec une
  légère baisse de la participation.
- Behar et Mok (FMI 2013) : jusqu'à 139 pays dont les économies avancées, moyennes sur 4 ans 1988-2011, niveaux avec
  effets fixes pays et période, contrôles (croissance, urbanisation, ouverture, réglementation des licenciements),
  GMM en robustesse ; variables rapportées à la population active ; pas de régression séparée pour les pays avancés ;
  éviction proche de 1 (100 emplois publics pour environ 98 emplois privés), soit φ ≈ 0.
- **Notre forme en niveaux (S12) retrouve ces ordres de grandeur** : éviction 0,62, φ ≈ −0,09. L'écart avec nos
  différences tient donc surtout à la spécification. Les niveaux mesurent des corrélations de long terme, exposées à
  des tendances communes (régressions potentiellement fallacieuses sur des séries non stationnaires) ; les différences
  mesurent des effets de court et moyen terme, exposés aux cycles nationaux. Ni l'une ni l'autre n'identifie à coup sûr
  l'effet d'équilibre. φ = 0,25 se situe entre les deux familles ; φ = 0 (niveaux, littérature) et φ = 0,5
  (différences) encadrent l'incertitude.

### 5. Double compte avec les mécanismes du modèle

| Mécanisme | Présent ailleurs dans le modèle ? | Traitement |
|---|---|---|
| Participation | Non : la population active est exogène (projections Insee, composantes des mesures de programme dans m30, sans lien avec l'emploi public) | Modélisée séparément : option `participation_publique` p (m8), qui ajoute p · ΔEG(t−1) à la population active |
| Chômage transitoire, reconversion | Oui : la résorption progressive de l'écart de chômage passe par Z (ρ) et par la courbe de salaire | Non portée par φ ; φ = effet de long terme seulement |
| Effets indirects de demande (masse salariale publique, consommation) | Oui : équations de demande explicites | φ n'entre que dans la cible de Z, pas dans les équations de demande ; ces effets jouent pendant la transition et ne s'ajoutent pas à long terme |
| Chômage structurel (coin socio-fiscal, SMIC) | Oui (u* endogène, travail_v1) | Indépendant : l'emploi public ne modifie pas le coin |

Décomposition retenue dans pE1 : φ = 0,25 (cible de long terme du chômage) et p = 0,65 (participation, panel S2, S3,
S8 : 0,65-0,71), d'où une éviction implicite c = 0,10. Sans p (pE1_p0, équivalent à pD3_25), le modèle attribuerait à
une éviction d'emplois privés (c = 0,75) ce que les données attribuent surtout à la participation : chômage identique,
mais emploi total, potentiel et PIB sous-estimés de 0,65 emploi par emploi public.
