# Simulateur macroéconomique de la France 2025-2047 — trois programmes présidentiels

Rapport, version 2 (13 décembre 2026). Configuration centrale **pG2**, régime budgétaire R2, branche `lot0`.

**Traçabilité.** Chaque chiffre provient de `livrables/base/pG2/` (régénérée par `labo/fiches/L7/l701_base_resultats.py`)
ou d'un fichier indiqué entre crochets. Les figures sont listées dans `livrables/figures/MANIFESTE.csv` (figure → fichier,
colonnes, script). Statut : **[M]** résultat du modèle ; **[C]** hypothèse de calibration ; **[R2]** niveau conditionnel
à la référence R2 ; **[L]** limite non résolue (registre `labo/registre_lacunes.yaml`).

## Résumé

1. **PIB.** En 2046, le PIB est inférieur à la référence de 3,7 % avec le programme Mélenchon et de 4,6 % avec le
   programme Le Pen. Il est supérieur de 2,4 % avec le programme Philippe. Ce résultat est robuste à toutes les
   hypothèses testées. [M]
2. **Dette, écarts à la référence.** En 2046, la dette s'écarte de la référence de +22 points de PIB (Mélenchon), +22
   (Le Pen) et −10 (Philippe), au cas central. Philippe est nettement plus favorable à la dette dans toutes les
   hypothèses testées. Le Pen et Mélenchon **ne peuvent pas être départagés** : l'ordre de leurs dettes dépend de la
   vitesse de retour à l'équilibre du chômage et de la compétitivité-prix. [M][C]
3. **Mécanismes de la dette.** Les causes diffèrent selon le programme. Mélenchon : dépenses nouvelles et indexation
   sur des prix plus élevés, que les recettes supplémentaires ne couvrent pas. Le Pen : baisse de l'activité, donc des
   recettes. Philippe : économies de dépenses, en partie compensées par moins de prélèvements et plus d'allocations
   chômage. [M]
4. **Distribution.** Mélenchon redistribue vers les déciles 1 à 9 aux dépens du dixième. Le Pen réduit le niveau de vie
   de tous les déciles. Philippe réduit celui des déciles 1 à 9 et augmente celui du dixième. [M]
5. **Niveaux absolus.** La référence porte la dette à 155 % du PIB en 2036 et 203 % en 2046, bien au-dessus des
   projections publiques. Les niveaux absolus sont conditionnels à cette référence. Les écarts entre programmes et leur
   signe ne le sont pas. [R2][L]

## 1. Objet et lecture

Chaque programme est comparé à un compte de référence à législation inchangée. Les résultats sont des **écarts**
conditionnels à cette référence et aux calibrages, pas des prévisions. Aucun classement unique n'est proposé : les
programmes sont comparés sur neuf dimensions (sections 6 à 9).

Trois statuts de résultats :
- **robuste** : même signe et ordre de grandeur dans toutes les variantes testées ;
- **conditionnel** : dépend d'un calibrage identifié ;
- **exploratoire** : paramètres peu documentés.

Programmes : Mélenchon (LFI), Le Pen (RN), Philippe (Horizons). Une seconde traduction de Philippe existe : « Philippe
alternatif », pour l'enveloppe d'économies non détaillée.

## 2. Architecture

- **Cœur M8.** Modèle annuel bouclé à 25 branches, avec le non-marchand et un tableau entrées-sorties de 64 produits.
  Les équations de comportement (consommation, investissement, emploi, prix, salaires, commerce) sont estimées sur
  1996-2019. Le modèle tient les comptes des ménages, des sociétés non financières, des administrations publiques et
  du reste du monde.
- **Marché du travail.**
  - Le chômage structurel est endogène : courbe de salaire (WS), coin socio-fiscal, SMIC relatif.
  - L'écart de chômage se résorbe à la vitesse ρ, dont une part φ passe par l'emploi public.
  - La demande de fermeture Z est répartie entre consommation et investissement.
- **Finances publiques.** Recettes et dépenses par catégorie, pensions (M9), charge d'intérêts par cohortes de dette,
  règle de taux de la BCE, prime souveraine estimée.
- **Mécanismes de décembre 2026.**
  - commerce (m40) ;
  - finances des ménages (m42) ;
  - capital public, R&D et capital éducatif (M44) ;
  - inadéquations par métier (M45) ;
  - leviers de compétences (M47) ;
  - postes publics en effectifs.
- **Ménages.**
  - microsimulation OpenFisca (M10, revenus 2024) ;
  - distribution dynamique (M16) ;
  - services publics par décile (M43) ;
  - évaluation des mesures (M46 : coût net, MVPF, Pareto).
- **Régimes budgétaires.** R0 (sans règle), R2 (ajustement, régime principal), RD (règle d'or). En R2, l'effort
  budgétaire de la référence est imposé à chaque programme.

## 3. Calibrages déterminants [C]

| Paramètre | Central | Variantes | Fondement |
|---|---|---|---|
| ρ, vitesse de rappel de l'écart de chômage | 0,20 (demi-vie ≈ 5 ans) | 0,10 ; 0,35 | demi-vies historiques 1975-2025 : 0,7 à 3,8 ans (D5) |
| β, pente de la courbe de salaire | 0,018 (Mésange 2017) | 0,044 (équation estimée v1.2) | L6-01 |
| φ, part de l'emploi public dans le retour à l'équilibre | 0,25 | 0 | D4 |
| Allocation de Z (consommation / investissement) | 100 / 0 | 60 / 40 | aucune donnée |
| Élasticités-prix du commerce (exportations / importations) | −0,73 / −0,35 (Mésange) | −0,56 / −0,16 ; −1,27 / −0,94 | m40 PARAMS_DOC |
| Productivité de long terme | 0,7 %/an (COR) | 1,0 % | COR |
| Prime souveraine | +3,1 pb par point de dette au-delà de 90 % | aucune | panel L1-01 |

## 4. Référence et dépendance à la référence

[R2] Dans la référence pG2 (régime R2) :
- dette publique : 116 % du PIB en 2025, 130 % en 2030, 155 % en 2036, 203 % en 2046 ;
- déficit : 9,1 % du PIB en 2046, malgré un effort de 6,5 points ;
- chômage : 7,4 % en 2025, 9,8 % en 2046 ;
- solde extérieur : −7,6 % du PIB en 2046.

Les projections publiques situent la dette autour de 125-130 % du PIB vers 2035 [L1-REF].

Deux conventions de ces projections ont été testées, sans viser de niveau de dette [`reference_alternative.csv`] :

| Variante de référence | Dette 2036 | Dette 2046 |
|---|---|---|
| pG2 | 155 % | 203 % |
| Productivité 1,0 % | 156 % | 204 % |
| Sans prime endogène | 153 % | 191 % |
| Les deux | 154 % | 192 % |

**Ces conventions ne rapprochent pas la référence des projections publiques.** L'écart tient à son déficit primaire
structurel : solde de −6,5 % du PIB en 2030 malgré 2 points d'effort. Ce point n'est pas résolu.

Les **écarts entre programmes résistent** à ces variantes :
- PIB et emploi : identiques à 0,1 point près ;
- dette 2046 : Mélenchon de +19 à +22 points, Le Pen de +16,5 à +22, Philippe de −8 à −10.

La prime endogène amplifie les écarts de dette, jusqu'à 5 points pour Le Pen.

## 5. Traduction des programmes

Conventions communes à tous les programmes :
- **postes publics annoncés** : traduits en effectifs, achats publics maintenus (Philippe −250 000 en 5 ans ;
  Mélenchon +20 000) [L2-G2] ;
- **économies non ventilées** : réparties au prorata de la consommation publique (Le Pen, réorganisation de l'État,
  20,7 Md€) ;
- **mesures fiscales et sociales des ménages** : microsimulées sur la même population pour les trois programmes ;
- **flux sans payeur identifié** : routés vers le secteur qui les finance ;
- **paie publique** : indexée sur le salaire brut privé (correction L6-01) ;
- **consommation** : correction des dividendes appliquée de façon identique à la référence et aux variantes
  (correction L6-02).

Le résidu comptable des variantes reste inférieur à 0,4 point de PIB.

## 6. Croissance, emploi, pouvoir d'achat [M]

| Écart à la référence (R2) | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| PIB 2030 / 2036 / 2046 (%) | −0,5 / −4,3 / −3,7 | −2,0 / −3,3 / −4,6 | −0,1 / +1,6 / +2,4 |
| Population 2046 (%) | 0 | −2,0 | 0 |
| PIB par habitant 2046 (%) | −3,7 | −2,6 | +2,4 |
| Emploi 2046 (milliers) | −1 100 | −1 380 | +120 |
| Chômage 2046 (points) | +1,8 | −0,5 | +1,0 |
| Prix 2036 (%) | +3,8 | −0,5 | −0,6 |
| Salaire réel 2046 (%) | +2,1 | +0,4 | +2,6 |
| Revenu disponible réel par habitant 2046 (%) | −0,1 | 0,0 | +0,5 |

Sources : `programmes_trajectoires.csv` et `par_habitant.csv`. La population vient de la projection Insee et, pour
Le Pen seulement, de l'effet de la restriction de l'immigration (M29) : −1,37 million d'habitants en 2046.

Chez Le Pen, la baisse du PIB (−4,6 %) se décompose en −2,6 % de production par habitant et −2,0 % de population. Le
revenu disponible réel par habitant est inchangé en 2046, mais le niveau de vie par unité de consommation baisse dans
tous les déciles (section 8). Le PIB par habitant n'est pas le pouvoir d'achat : ce dernier est mesuré par le revenu
disponible et par les déciles M16.

Chez Le Pen, l'emploi baisse fortement alors que le chômage baisse légèrement : la population active diminue (retraite
à 62 ans, immigration). Chez Philippe, l'emploi baisse d'abord (postes publics, −550 000 en 2030) puis augmente
(âge de départ, 37 heures).

## 7. Dette et déficit : décomposition exacte [M]

L'identité de M8 en projection est D_t = D_{t−1} − solde_t, sans ajustement stock-flux après 2026. L'écart de dette se
décompose exactement : la somme des contributions retrouve l'écart simulé à 10⁻¹³ près
[`dette_decomposition.csv`, `l802_decomposition_dette.py`].

Conventions :
- **recettes induites** : recettes de la référence × variation du PIB nominal, à taux de prélèvement constant ;
- **taux de prélèvement** : le reste de la variation des recettes ;
- **dépenses** : allocations chômage (induites) + indexation (dépenses × écart de prix, induites) + mesures (direct) ;
- **intérêts** : effet de stock + effet de taux ;
- **effet du dénominateur** : variation du PIB nominal.

| Contribution à l'écart 2046 (points de PIB) | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| Dépenses primaires : mesures (direct) | +35,3 | −11,2 | −9,5 |
| Dépenses : indexation sur les prix (induit) | +28,2 | −5,1 | −2,5 |
| Allocations chômage (induit) | +3,5 | −2,2 | +5,5 |
| Recettes : taux de prélèvement (mesures, composition) | −24,8 | −4,0 | +6,0 |
| Recettes induites (activité, prix) | −19,9 | +34,4 | −7,2 |
| Intérêts : stock / taux | +3,9 / −3,0 | +2,7 / −2,7 | −0,7 / +1,1 |
| PIB nominal (dénominateur) | −1,0 | +10,4 | −2,6 |
| **Écart de dette** | **+22,2** | **+22,3** | **−9,8** |

Lecture : les deux écarts de +22 points ont des causes opposées. Chez Mélenchon, la dépense supplémentaire et son
indexation sur des prix plus élevés (+67 points) l'emportent sur des recettes plus fortes (−45). Chez Le Pen, la
baisse de l'activité réduit les recettes (+34) et le PIB nominal (+10), au-delà des économies (−16).

Trajectoire : chez Mélenchon, la dette est inférieure à la référence jusqu'en 2036 (−9,8 points en 2030), puis la
dépasse. Chez Le Pen, l'écart croît continûment. Chez Philippe, il est proche de 0 jusqu'en 2036, puis devient négatif.
Les **niveaux** de dette (par exemple 225 % du PIB en 2046 pour Mélenchon et Le Pen) cumulent la référence R2 et
l'écart : ils sont conditionnels [R2].

## 8. Inégalités, niveau de vie et services publics [M]

Niveau de vie élargi en 2036, en € par unité de consommation, écart à la référence. Il additionne les effets directs
(microsimulation et transferts), les effets indirects (M16) et les services publics reçus (M43)
[`distribution.csv`, figure `distribution_2036.png`] :

| Décile | 1 | 2 | 5 | 9 | 10 |
|---|---|---|---|---|---|
| Mélenchon | +996 | +1 413 | +1 237 | +1 325 | −4 426 |
| Le Pen | −864 | −561 | −374 | −566 | −1 617 |
| Philippe | −677 | −711 | −346 | −162 | +318 |

Services publics, en moyenne par décile : +721 €/UC (Mélenchon), −460 (Le Pen), −324 (Philippe). Ils sont valorisés
au coût de production, convention Insee [C].

Cohérence micro-macro en 2036 : l'écart entre la somme des effets ménage par ménage et le revenu macroéconomique est de
0,8 point pour Mélenchon, 0,4 pour Le Pen et 0,0 pour Philippe.

Philippe en statique : la baisse de 30 % des effectifs du RSA représente −322 €/UC pour le premier décile [L4-01].
37 heures (P0, `labo/fiches/L8/RAPPORT_P0_37h.md`) : la hausse de salaire est attribuée aux seuls salariés couverts
(temps complet, hors forfait jours : M48), et non plus uniformément ; le gain du 10e décile passe de +549 à +318 €/UC.

## 9. Investissement, productivité, compétitivité, comptes extérieurs [M][C]

- **Productivité** : ses écarts suivent ceux du PIB. Les effets propres du capital public, de la R&D et de l'éducation
  (M44) sont faibles pour les programmes : ±0,2 point de dette selon les élasticités. Une règle qui couperait
  l'investissement public réduirait la productivité de 3,3 % en 2046 (pF2, section 11).
- **Solde extérieur 2046**, écart à la référence : +1,0 point de PIB (Mélenchon), +1,7 (Le Pen), −1,3 (Philippe).
- **Compétitivité-prix** (variantes cohérentes `pG2_comb2`, `pG2_comh2`, audit `l804_commerce.csv`) :
  - Dans la référence, le prix relatif des exportations baisse de 7,6 % entre 2025 et 2046, et le prix relatif des
    importations monte d'environ 17 %. C'est une dévaluation interne : le chômage monte sous l'effort de R2 et freine
    les salaires et les prix, en change fixe.
  - Les élasticités déterminent ce que cette dérive rapporte au commerce. Solde extérieur 2046 de la référence :
    −12,2 % du PIB (élasticités basses), −7,6 % (centrales), +4,4 % (hautes).
  - Les extrêmes combinent des valeurs extrêmes de même sens pour les exportations et les importations. Aucune
    incohérence d'unité n'a été trouvée. L'élasticité FR-BDF des importations, qui porte sur les importations hors
    énergie, a été ramenée à l'ensemble des importations (−1,11 × 0,85).
  - Plage centrale retenue : élasticités intermédiaires, soit un solde 2046 de la référence d'environ −10 % à −2 % du
    PIB (interpolation linéaire, [H]). Les extrêmes restent documentés.
  - Effet sur les écarts de dette 2046 : Mélenchon de +17 à +31 points (son programme relève les prix, donc il est
    sensible à la compétitivité), Le Pen +21 à +22,5, Philippe −9 à −11,5 [`sensibilites_dette_2046.csv`].
- Un ré-ancrage des équations sur 2025 n'a eu aucun effet mesurable : le prix relatif de l'année d'ancrage est proche
  de zéro. L'hypothèse d'un saut de niveau artificiel est écartée.

## 10. Sensibilités et incertitude [C]

Variantes une à une, effet sur l'écart de dette 2046 en points [`sensibilites_dette_2046.csv`, figure
`sensibilites_dette_2046.png`] :

| Hypothèse | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| ρ = 0,10 | −25,9 | −5,9 | +8,9 |
| ρ = 0,35 | +19,1 | +5,5 | −6,7 |
| β = 0,044 | −12,1 | 0,0 | −10,7 |
| φ = 0 | +3,8 | −5,1 | −3,1 |
| Z 60/40 | −6,3 | −1,1 | +2,0 |
| Élasticités du commerce basses / hautes | −5,0 / +9,2 | +0,2 / −1,4 | +0,9 / −1,7 |
| M44 bas / haut | ±0,2 | 0 | 0 |

**Émulateur v3** [`incertitude_emulateur.csv`, `l5_emulateur_v3.py`] :
- méthode : 216 états pondérés (ρ, β avec dépendance ρ|β, allocation de Z, φ, M44, commerce), effets principaux et
  interactions mesurées par simulations jointes ;
- pondérations : documentées dans le script ;
- **les probabilités dépendent de ces pondérations et du domaine d'hypothèses retenu : ce ne sont pas des probabilités
  objectives.**

| 2046, écart à la référence | Cas central | p10 | Médiane | p90 |
|---|---|---|---|---|
| Dette, Mélenchon (points) | +22 | +3 | +22 | +41 |
| Dette, Le Pen (points) | +22 | +16 | +21 | +28 |
| Dette, Philippe (points) | −10 | −32 | −19 | −8 |
| PIB, Mélenchon (%) | −3,7 | −4,0 | −3,0 | −2,5 |
| PIB, Le Pen (%) | −4,6 | −5,0 | −4,5 | −4,0 |
| PIB, Philippe (%) | +2,4 | +2,5 | +3,0 | +3,5 |

Ordre des dettes selon les pondérations retenues :
- Mélenchon > Le Pen > Philippe : 0,50 ;
- Le Pen > Mélenchon > Philippe : 0,45 ;
- Philippe en dernier : 0,95.

**Philippe** [`incertitude_decomposition_central.csv`] :
- son cas central (−10) est au bord défavorable de sa distribution (médiane −19) ;
- l'état central ne pèse que 2,5 % de la grille ;
- la moyenne s'écarte du central de −9,6 points : β −5,3, ρ −2,8, φ −1,6, interaction ρ×β −1,0, allocation +1,0 ;
- le cas central n'est donc pas représentatif de ses résultats : il correspond à la combinaison d'hypothèses la moins
  favorable à son programme parmi les centrales ;
- les pondérations n'ont pas été modifiées.

## 11. Évaluation des mesures et arbitrages [M][C]

**Conventions** (M46, `labo/fiches/L6/NOTE_MVPF.md`) :
- coût net : valeur actuelle de la dégradation du solde primaire, de 2028 à 2046, taux de 3,2 %, effets de retour
  compris ;
- bénéfice : revenu disponible réel des ménages, plus services publics valorisés au coût ;
- le PIB et les économies budgétaires ne sont jamais comptés comme des bénéfices ;
- régime R0.

**Résultats pG2** (`mesures_mvpf.csv` ; variante β = 0,044 : base `pG2b`) :
- MVPF élevés :
  - CSG activité −1 point : 9,7 (2,8 si β = 0,044) ;
  - cotisations employeurs −10 Md€ : 7,0 (2,4) ; elles regagnent 72 % de leur coût (54 % si β = 0,044), contre
    40-60 % dans la littérature, l'écart venant du calibrage Mésange et du périmètre [L6-01] ;
  - emploi public +100 000 : 5,7 ;
  - formation : 3,6 ;
  - prime d'activité +10 % : 3,1.
- MVPF faibles :
  - SMIC +5 % : 0,12 (−173 000 emplois) ;
  - impôts de production, IS, investissement public : 0,4 à 0,6 ;
  - RSA +10 % : 0,56.
- Mesures de recettes, en bien-être perdu par euro levé :
  - successions +30 % : 0,15 ;
  - âge légal 65 ans : 0,19, en déduisant la valeur du temps libre ;
  - allocations chômage −10 % : 0,98 ;
  - IR des hauts revenus +5 points : 1,46 ;
  - ISF : 1,48 ;
  - baisse des dépenses de fonctionnement : 1,81.
- Immigration de travail, +50 000 par an :
  - finances publiques : +58 Md€ ;
  - bénéfice pour l'ensemble des résidents : +149 Md€ ;
  - bénéfice pour la population résidente initiale : −36 Md€ (revenu des entrants et partage des services publics) ;
  - +22 Md€ pour cette population si le gain budgétaire lui revenait.
- Leviers de compétences (exploratoire, L3-02) :
  - apprentissage +100 000 : +19 000 emplois ;
  - formation de 100 000 chômeurs : +13 000 emplois.

**Combinaisons** :
- méthode : 4,2 millions de combinaisons évaluées par métamodèle additif, fronts de Pareto contre la dette ;
- mesures présentes sur le front quel que soit β : âge légal, 37 heures, successions, allocations chômage, formation ;
- baisses de cotisations : présentes sur le front dans 87 % des cas (β central) ou 57 % (β = 0,044) ;
- 12 combinaisons optimales simulées conjointement : elles coûtent 0,7 à 1,4 point de dette de plus que la somme de
  leurs mesures. Une marge de 1,5 point suffit **pour ces combinaisons** (10 à 12 mesures), sans être généralisable
  [`pareto_combinaisons_jointes.csv`, L6-06].

## 12. Conclusions

**Robustes** (toutes variantes testées) :
- PIB et PIB par habitant 2046 plus bas pour Mélenchon et Le Pen, plus hauts pour Philippe ;
- dette 2046 plus basse pour Philippe ;
- dette plus haute pour Le Pen dans tous les états ;
- causes de la dette propres à chaque programme (section 7) ;
- profil distributif par décile ;
- faible efficacité du SMIC +5 %, des baisses d'IS et d'impôts de production.

**Conditionnels** :
- ampleur de la dette de Mélenchon : ρ, compétitivité-prix, β ;
- ampleur de la dette de Philippe : β, ρ, φ ;
- ordre Mélenchon / Le Pen : non départagé ;
- MVPF des baisses de prélèvements sur le travail : β ;
- fronts de Pareto ;
- tous les niveaux absolus : référence R2.

**Exploratoires** : leviers de compétences, immigration, capital éducatif, combinaisons non simulées conjointement.

**Limites non résolues** :
- déficit primaire structurel de la référence (L1-REF) ;
- comptes extérieurs de la référence sensibles aux élasticités (L5-04) ;
- part perdue élevée des hausses d'IR (L6-02b) ;
- dépenses par fonction sans effet propre (L6-03) ;
- valeur du temps libre (L6-04) ;
- non-additivité des combinaisons (L6-06) ;
- paramètres des leviers (L3-02).

## Annexes

A. Corrections de la semaine (`SUIVI.md`) :
- postes publics en effectifs ;
- microsimulation de Philippe ;
- paie publique indexée sur le brut ;
- biais de consommation des variantes microsimulées ;
- clés de cache de la référence (commerce, productivité) ;
- élasticité FR-BDF des importations ramenée à l'ensemble des importations.

B. Paramètres et sources : registre et `livrables/base/`.

C. Figures : `livrables/figures/MANIFESTE.csv`.

D. Interface : `livrables/interface/index.html`.
