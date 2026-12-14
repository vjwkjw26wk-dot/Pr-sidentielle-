# Mandat « Reconstruction économique de Z » — jalon 1 : audit de la formation de Z et cartographie des contributeurs (14 déc. 2026)

Aucun changement du modèle central ni des résultats publiés. Scripts : a205, a206 (déjà publiés), a209 (nouveau, exploratoire).
Étiquettes : [D] démontré par le code ou le calcul ; [E] estimation empirique ; [H] hypothèse ; [NV] non vérifié.

## 1. Ce que mesure Z dans le code (m8_modele.py, l. 1070-1141, 1378, 1532-1536)

**Référence** (mode « production », l. 1078-1098) :
Z_t = Z_{t−1} − ρ·g_{t−1} − a·(g_{t−1} − g_{t−2}) ; Z_dem = (Z_t + θ·Δpot_{t−1})·(ΣVA₀ + Σtx₀)
avec g = écart de production (%), ρ = 0,20 (RHO_DEFAUT, [E] « estimé avec θ »), a = 0 (AMORTI_PRODUCTION), θ = 0,75 (THETA_ANTICIPATION).
C'est un **correcteur intégral** : Z est proportionnel à la somme des écarts de production passés. En R2 2046 : −ρ·Σg(2025-2045) = 5,6 % du PIB de base, pour Z = 4,8 % du PIB de base (4,1 % du PIB courant) [D]. Tant que l'écart reste négatif, Z croît sans borne ; sa taille n'est fixée que par ρ et la durée de l'écart.

**Variantes** (l. 1107-1124) : Z = Z_réf + Zdev, Zdev_t = Zdev_{t−1} + ρ·OKUN/100·[(u−u*) − (u−u*)_réf + φ·Δemploi public/PA]_{t−1}. Le moteur de Zdev est l'écart de chômage, pas l'écart de production ; θ n'intervient pas.

**Affectation** :
- en volume (l. 1378) : 60 % consommation, 40 % FBCF (codé en dur ; pH1 = 100 % consommation) ;
- dans les comptes (pG2, `secteurs_total`, l. 1131-1136, 1532-1533) : 100 % consommation des ménages, c_nom = (C_comportement + c_z)·p_c. **Aucun revenu ne correspond à c_z** : c'est une consommation financée par désépargne [D] ;
- fiscalité : c_z entre dans l'assiette des impôts sur les produits (l. 1138).

## 2. Pourquoi la consolidation fait monter Z

| Référence | effort 2046 | Σ écarts 2025-45 (pts·an) | Z 2046 % PIB |
|---|---|---|---|
| R0 | 0 | −2,7 | 0,2 |
| R2 | 6,5 | −27,9 | 4,1 |
| RD | 15,2 | −58,1 | 8,8 |

La consolidation crée un écart de production négatif et durable. Les canaux de retour à l'équilibre explicites du modèle sont faibles face à elle (R2 contre R0, 2046, avec Z) :
- taux directeur −0,47 pt (règle de Taylor BCE, poids France 0,20, m24) ;
- prix à la consommation **+1,2 %** (les hausses d'impôts sur les produits dominent la désinflation ; κ = 0,10 ne porte que sur les branches non industrielles ; pas de tension sur les prix industriels en pG2) ;
- exportations +1,2 %, importations −0,5 % ;
- consommation comportementale −8,6 % ; potentiel −0,8 % (capital).
Sans Z, à effort identique, l'écart atteindrait −3,4 % en 2046 (a206/a209). **Z est la demande qui manque au modèle pour converger vers son potentiel** ; il ferme 1,8 pt d'écart en 2046 [D].

## 3. Épargne 17 → 9 % : un artefact d'affectation [D]

R2 2046 : taux d'épargne publié 8,9 % ; c_z représente 7,55 % du RDB. Taux d'épargne comportemental (hors c_z) : **16,4 %**, contre 16,0 % sans Z (R2, ρ = 0) et 15,9 % en R0. En RD, le taux publié devient **négatif (−0,7 %)**.
Décomposition 2025 → 2046 : normalisation comportementale 18,4 → ~16 (fonction de consommation à correction d'erreur ; cohérente avec un retour vers le niveau d'avant-Covid de 14-15 % [E]) ; affectation de Z −7,5 pts. La baisse n'est pas une conséquence des hypothèses de comportement : c'est la conséquence comptable d'avoir imputé Z aux ménages sans revenu en contrepartie.

## 4. Mécanismes déjà présents (risque de double comptage si on les réajoute)

| Mécanisme | Module | Statut |
|---|---|---|
| Politique monétaire BCE (Taylor, poids France 0,2), spreads souverains, taux du crédit | m24, m42 | présent |
| Taux réel et épargne de précaution dans la consommation | m8 (PSI_TAUX, PSI_CHOMAGE) | présent |
| Revenu permanent | conso_revenu « permanent » (pG2) | présent |
| Accélérateur, coût d'usage, production anticipée | m8 investissement | présent |
| Élasticités du commerce (demande, prix relatifs) | m8, m40 | présent |
| Courbe de salaire (ECM) et u* | m8, m31, m41 | présent |
| Pente de Phillips des prix | κ = 0,10, branches non industrielles | **faible** |
| Hystérésis (potentiel) | capital, θ·Δpot | partiel |
| Ajustement du taux de change | absent (zone euro ; poids 0,2 dans la BCE) | hors sujet |

## 5. Test discriminant : le canal prix-compétitivité peut-il remplacer Z ? (a209, R2, effort imposé, 2046)

| ρ | κ | Z % PIB | écart de production | PIB / réf. | prix conso / réf. | taux d'épargne | dette |
|---|---|---|---|---|---|---|---|
| 0,2 | 0,10 (central) | 4,06 | −1,60 | 0 | 0 | 8,9 | 203 |
| 0,2 | 0,30 | 3,41 | −1,28 | +0,4 | −1,6 | 10,0 | 211 |
| 0,2 | 0,50 | 2,90 | −1,06 | +0,6 | −2,7 | 10,8 | 217 |
| 0 | 0,10 | 0 | −3,39 | −2,8 | −1,6 | 16,0 | 241 |
| 0 | 0,30 | 0 | −2,39 | −1,5 | −4,1 | 15,9 | 248 |
| 0 | 0,50 | 0 | −1,73 | −0,7 | −5,5 | 15,8 | 253 |

Lecture :
1. **Effet réel** : avec une pente de Phillips de 0,3 à 0,5, le canal prix referme sans Z 56 % à 93 % de l'écart que Z refermait (1,0 à 1,7 pt sur 1,8). L'essentiel de l'effet réel de Z est reproductible par un mécanisme identifié (désinflation → pouvoir d'achat → consommation, compétitivité → exportations) [D, sous l'hypothèse κ].
2. **Effet nominal et budgétaire** : ce mécanisme ne reproduit pas la dette de référence. À activité réelle presque égale, la dette 2046 atteint 248-253 % au lieu de 203 % : la baisse des prix réduit le PIB nominal et les recettes, tandis que Z maintenait une consommation taxée sans baisse des prix. **La dette de référence R2 (203 %) dépend directement de la nature de la fermeture** [D].
3. L'épargne reste à 16 % : sans l'imputation de Z, l'anomalie disparaît.
4. La plausibilité de κ = 0,3-0,5 n'est pas établie [NV] : à documenter (estimations françaises et zone euro de la pente de Phillips, Banque de France, BCE, Insee). Le test sert uniquement à mesurer un ordre de grandeur. Il ne vaut pas calibrage.

## 6. Cartographie des contributeurs (premier état)

| Famille | Mécanisme | Résultats quantitatifs | Données | Recouvrement | Identification | Contribution possible à l'écart fermé par Z (2046) |
|---|---|---|---|---|---|---|
| Ajustement nominal | Phillips prix et salaires, compétitivité intra-zone | voir §5 ; littérature à extraire | Insee (comptes, prix de VA), Eurostat | courbe de salaire, κ, élasticités du commerce | estimable | **55 à 95 %** (κ 0,3-0,5) [E/H] |
| Multiplicateur | effet récessif de la consolidation | consolidation de 1 % du PIB → PIB −0,43 % et chômage +0,28 pt à 2 ans, en partie amortis par la baisse des taux, du change et les exportations (Guajardo, Leigh, Pescatori 2010) | narratif OCDE | déjà dans le multiplicateur du modèle | observable à court terme | sert à valider, pas à remplir Z |
| Hystérésis | baisse du potentiel au lieu d'un retour de la demande | effets durables et forts des consolidations sur le PIB, consolidations potentiellement contre-productives pour la dette (Fatás et Summers 2018) | OCDE, CE (potentiel) | capital, θ | contesté | réduit le Z nécessaire (l'écart se ferme par le bas) : incertitude **structurelle** |
| Épargne des ménages | normalisation, précaution, confiance | taux 2025 : 18,3 % du RDB (Insee) ; environ 14 % avant la crise sanitaire | Insee, BdF | ECM de consommation, PSI_CHOMAGE | estimable | faible en plus du modèle ; sert surtout à interdire l'imputation actuelle |
| Monétaire et financier | Taylor BCE, spreads, crédit | présent (−0,47 pt de taux directeur) | BCE, BdF | m24/m42 | estimé | ≈ 0 supplémentaire (double comptage sinon) |
| Effets non keynésiens (confiance, Ricardo) | consommation en hausse avec la consolidation | peu de preuves d'effets expansionnistes (même source) | — | — | faible | ≈ 0, hypothétique |
| Investissement induit | accélérateur, coût du capital | présent | — | m8, m44 | estimé | ≈ 0 supplémentaire |

**Réponse provisoire à la question du mandat.** L'effet réel de Z (environ 1,8 pt d'écart de production en 2046) est explicable en majeure partie (55 à 95 %) par un mécanisme identifié, l'ajustement nominal salaires-prix-compétitivité, sous-représenté dans le modèle. Le reste (5 à 45 %) dépend de la pente retenue et d'un choix structurel (retour de la demande ou baisse du potentiel). En revanche, **l'effet nominal et budgétaire de Z (dette de référence, assiette fiscale, épargne) n'est expliqué par aucun mécanisme économique** : c'est un artefact de l'imputation aux ménages.

## 7. Architecture proposée

La forme Z = Σ Zᵢ + ε **n'est pas compatible** avec la définition de Z : le principal contributeur (ajustement nominal) n'est pas une demande autonome additionnelle mais un mécanisme de prix et de revenus. Proposition :
1. remplacer progressivement la règle de fermeture par des mécanismes endogènes (modules Zᵢ) ;
2. mesurer ce qui reste : ε = écart de production résiduel par rapport à une cible d'ancrage explicite (ou absence d'ancrage), décomposé par simulations séquentielles (ordre de Shapley pour neutraliser l'ordre d'introduction) ;
3. si une fermeture résiduelle est conservée, l'affecter de façon comptablement neutre (pas de consommation sans revenu ; par défaut écart d'ancrage publié, non imputé aux ménages) ;
4. incertitude paramétrique (Monte-Carlo sur κ, élasticités, corrélées) distincte de l'incertitude structurelle (demande vs potentiel ; avec ou sans ancrage).

## 8. Plan de développement hiérarchisé

| Rang | Sous-module | Importance | Données | Qualité empirique | Faisabilité | Risque de double comptage |
|---|---|---|---|---|---|---|
| 1 | **Ajustement nominal** : estimation de κ par branche et de la boucle salaires-prix sur données françaises 1995-2024 ; recherche bibliographique ciblée sur les pentes de Phillips | dominante | bonne | moyenne | bonne (paramètre existant) | élevé avec la courbe de salaire et u* → estimation conjointe obligatoire |
| 2 | **Comptabilité de la fermeture résiduelle** : suppression de l'imputation aux ménages ; règle d'affectation neutre | dominante pour la dette et l'épargne | — | — | bonne | faible |
| 3 | **Hystérésis** comme alternative structurelle (fermeture par le potentiel) | élevée | OCDE, CE | contestée | moyenne | élevé avec le capital et θ |
| 4 | Épargne : test de l'ECM de consommation sur 1990-2025 et ses cibles | moyenne | bonne | bonne | bonne | moyen |
| — | Monétaire, investissement, confiance | faible | — | — | audit seulement | — |

Prochain pas proposé : sous-module 1 seul (bibliographie ciblée + estimation), puis rejouer a209 avec la pente estimée, sans toucher au central.

## 9. SMIC (AUD-13, en parallèle)
Configurations conservées ; aucune convention centrale. Audit à poursuivre après le sous-module 1 : contenu économique de l'élasticité de composition (0,6) et de la cible WS ; comparaison aux estimations à horizon et population comparables.
