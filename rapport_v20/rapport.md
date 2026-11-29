---
title: "Le laboratoire du modèle et l'étude des migrations"
subtitle: "Rapport d'étape — version 2.1"
author: "Projet « Présidentielle » — modèle macroéconométrique ouvert de l'économie française"
date: "29 novembre 2026 — version 2.1 : référence v1.2 (remplace la version 2.0 du même jour, conservée)"
lang: fr-FR
documentclass: report
classoption: [11pt, a4paper]
geometry: [margin=2.4cm, top=2.5cm, bottom=2.5cm]
mainfont: "TeX Gyre Pagella"
mathfont: "Latin Modern Math"
sansfont: "TeX Gyre Heros"
monofont: "DejaVu Sans Mono"
linestretch: 1.12
toc: true
toc-depth: 2
numbersections: true
colorlinks: true
linkcolor: "blue!50!black"
urlcolor: "blue!50!black"
header-includes: |
  \input{entete.tex}
  \usepackage{pdflscape}
---

# Guide de lecture et principaux enseignements {-}

**Ce que contient ce rapport.** Il couvre trois sujets. D'abord la transformation du projet en **laboratoire** à
amélioration continue : organisation, règles, version de référence, banc d'essai, confrontation aux modèles de
référence. Ensuite le premier grand chantier économique, **les migrations** : un module de simulation construit de
façon indépendante de tout programme, calé sur le recensement, puis soumis à une contre-expertise interne. Enfin la
**reprise de la mesure du RN** sur le « coût de l'immigration » avec ce nouvel outil. Les retraites, deuxième
chantier, ne sont pas encore traitées : le chapitre 5 en donne le plan.

**Version de référence.** Ce rapport s'appuie sur la **v1.2** du modèle. Tous les résultats ont été vérifiés
compatibles avec la v1.2 comme avec la v1.0 : le moteur est le même et les deux campagnes sont reproduites à
l'identique (§2.1).

**Comment lire les résultats.** Chaque information porte l'une de quatre étiquettes : [F] fait observé,
[E] estimation publiée, [H] hypothèse du modèle, [O] opinion. Un résultat du modèle est une estimation
*conditionnelle* à ses hypothèses. Lorsque deux lectures du modèle divergent, les deux sont données.

**Les enseignements, du plus robuste au plus fragile.**

1. **Robuste.** Moins d'immigration, c'est moins de PIB. Plus d'immigration, c'est plus de PIB. À 20 ans, un solde
   migratoire de +70 000 par an au lieu de +150 000 réduit le PIB de 1,6 à 2,3 % selon la lecture.
2. **Robuste.** Les effets budgétaires des flux migratoires sont **faibles** à l'horizon de 20 ans. Si l'on admet
   qu'à long terme le marché du travail absorbe les nouveaux actifs, l'effet sur le solde public d'un écart de
   ±80 000 entrées nettes par an est **à peu près nul** (moins de 0,05 point de PIB). Cela concorde avec les
   estimations publiées, qui situent la contribution nette de l'ensemble des immigrés entre −1 et +1 point de PIB.
3. **Moyennement robuste.** Le PIB **par habitant** augmente un peu quand l'immigration diminue, surtout si les
   entrées évitées ont un faible taux d'emploi (motifs familial et humanitaire). L'effet est de +0,3 à +1,0 % à
   20 ans pour le solde à +70 000 par an. C'est un **effet de composition** : il ne mesure pas le revenu des
   personnes déjà présentes.
4. **Fragile.** Dans le modèle bouclé, une baisse de l'immigration fait nettement baisser le chômage et améliore le
   solde public. Ce résultat vient surtout d'un défaut que le laboratoire a découvert : **le modèle absorbe trop
   lentement les chocs de population active** (lacune MAC-03). Il est donc présenté avec sa borne « absorption
   complète ».
5. **Paquet de type RN.** Il réunit les entrées familiales et d'asile divisées par deux, des éloignements, la
   priorité nationale sur les prestations et la suppression de l'AME. Les économies directes sont de 5 à 6 Md€ en
   2031 et de 12 Md€ en 2046 (euros 2024). L'amélioration nette du solde est d'environ 0,1 point de PIB à droit
   constant partiel. On est loin des 15 Md€ annoncés pour 2027 et des 29 Md€ « en année pleine ». L'essentiel de
   l'écart tient au fait que les personnes concernées paient aussi des impôts et des cotisations, et que la
   priorité nationale se heurte au droit constitutionnel et européen.
6. **Pour le modèle lui-même**, la confrontation à Mésange révèle un second écart majeur : dans le modèle, les baisses
   du coût du travail n'ont presque pas d'effet durable sur l'activité (MAC-04). Les conclusions antérieures sur les
   mesures de ce type (Horizons, impôts de production du RN) sont donc à considérer comme **prudentes, voire basses**,
   en attendant la correction.

# Le laboratoire : organisation et règles

## Pourquoi un laboratoire

Jusqu'à la version 1.2, le modèle progressait par **audits successifs** : une campagne d'expertise, des
corrections, un rapport. Le laboratoire organise ce travail en continu. Les lacunes sont inscrites dans un
**registre**. Chaque évolution est développée sur une **branche expérimentale** et mesurée sur un **banc d'essai**
fixe, puis comparée à des **cibles externes** (données observées et modèles de référence). Une évolution n'est
intégrée qu'après une décision motivée.

## Quatre agents, pas six

Les six fonctions demandées (recherche, audit, confrontation empirique, benchmarking, red team, amélioration) sont
regroupées en quatre agents, chacun défini par **ce qu'il produit**. Le but est d'éviter que plusieurs agents
écrivent des rapports sur le même sujet sans que rien ne change dans le modèle.

| Agent | Fonctions | Produit vérifiable |
|---|---|---|
| **Veille** | recherche scientifique, données | sources notées de A à D, paramètres candidats avec fourchette, données téléchargées et enregistrées |
| **Contradicteur** | audit économique et red team | lacunes inscrites au registre, chacune avec un **test de falsification exécutable** |
| **Confrontation** | confrontation empirique, benchmarking | écarts chiffrés du modèle aux cibles externes (Mésange, COR, Insee, OCDE…) |
| **Ingénieur** | amélioration | branche expérimentale, option désactivable, tests, rapport du banc d'essai |

L'**intégration** dans la référence n'appartient à aucun agent. Elle relève de la session principale, selon des
critères écrits : non-régression exacte quand l'option est désactivée, identités comptables, tests, apport démontré,
explication de tout indicateur qui franchit un seuil d'alerte.

## Règles

- **Un accord entre agents ne vaut pas validation.** Seuls comptent une donnée observée, une estimation publiée, un
  test exécutable ou une confrontation chiffrée.
- **Aucune calibration n'est modifiée pour rendre un résultat plus intuitif.** Une calibration ne change que si une
  donnée, une estimation ou une erreur démontrée le justifie.
- **Les mécanismes non quantifiables ne sont jamais mis à zéro en silence.** Chaque fiche comporte une section qui
  les recense et dit comment ils sont traités.

## Premier cycle : le dispositif a-t-il servi à quelque chose ?

Le premier cycle a été mené sur le module des migrations, et les deux agents lancés en parallèle ont eu un effet
concret.

- La **Confrontation** a rassemblé 19 cibles chiffrées : 6 variantes Mésange, les sensibilités du COR et de la
  Commission européenne au solde migratoire, les projections de population active de l'Insee, et les contributions
  budgétaires estimées par l'OCDE et le CEPII. Elle a aussi signalé cinq cibles introuvables, par exemple l'absence
  d'estimation française récente de l'effet du solde migratoire sur le PIB par habitant.
- Le **Contradicteur** a relevé 18 faiblesses dans la première version du module, dont **7 erreurs démontrées par
  un test**. La plus grave invalidait deux scénarios : des valeurs manquantes se propageaient jusqu'à la dépense
  publique. Treize ont été corrigées avant la campagne de simulations présentée ici ; les autres sont au registre.
- En simulant les scénarios migratoires, le laboratoire a découvert une **lacune du modèle central** qui n'était
  connue que vaguement : l'absorption des chocs d'offre de travail (§2.3). Elle concerne tous les programmes qui
  modifient la population active, y compris les réformes des retraites.

# Version de référence et confrontation

## Référence v1.2, compatibilité avec la v1.0

**Ce qui a changé entre la version 2.0 et la version 2.1 de ce rapport.** La version 2.0 prenait la v1.0 pour
référence : le code des versions 1.1 et 1.2 n'était pas encore sur le dépôt. Il y a été poussé depuis. Les branches
`audit-v1.1` et `audit-v1.2` ont été fusionnées dans le laboratoire, **sans conflit**, car la v1.2 ne modifie que la
**traduction des programmes** (simulateur, corpus, cas types). Le moteur, l'environnement calibré et le module de
retraites sont identiques. **La référence du laboratoire est désormais la v1.2.**

**Contrôles de compatibilité**, tous satisfaits :

| Contrôle | Résultat |
|---|---|
| Environnement calibré (empreinte) | identique en v1.0 et en v1.2 |
| Trajectoire de référence et multiplicateurs des chocs standard | identiques (écart nul) |
| Campagne v1.2 des trois programmes (lecture A), réévaluée par le banc | reproduite **exactement** |
| Campagne v1.0, réévaluée dans le code v1.2 avec les corrections désactivées | reproduite **exactement** ; banc d'essai : 0 alerte contre le gel v1.0 |
| Tests des versions 1.1 et 1.2 et du module des migrations | 27 sur 27 |
| Scénarios migratoires (chapitre 3) en v1.0 et en v1.2 | identiques (écart maximal de l’ordre de 1e-13, arrondi numérique) |

Le passage de la v1.0 à la v1.2 ne modifie que les programmes de LFI et d'Horizons. Il s'agit des corrections déjà
publiées dans le rapport 1.2 : SMIC segmenté, RSA traité par les effectifs, barème de l'IR à 14 tranches,
additionnalité de l'investissement hors administrations, recettes ciblées, 37 heures. Le programme du RN est
inchangé. Les constats du laboratoire sur le moteur (MAC-03, MAC-04) et les résultats migratoires valent donc à
l'identique pour les deux versions. **Les conclusions publiées dans le rapport 1.2 restent la référence pour les
programmes**, sauf pour la mesure P03 (chapitre 4).

Données : les 121 fichiers re-téléchargés ont des **empreintes identiques** à celles du gel ; les deux
environnements calibrés ont été reconstruits (≈ 50 minutes chacun).

## L'état des lieux en une page

L'audit d'entrée (`labo/ETAT_DES_LIEUX.md`) classe les mécanismes en trois groupes.

- **Représentés et estimés sur données françaises** : demande, offre de moyen terme, prix et salaires, finances
  publiques, microsimulation de l'impôt et des prestations, activité des seniors.
- **Simplifiés** : la population active (tirée de la projection Insee centrale), le chômage (un seul marché du
  travail), les pensions (une pension moyenne par génération), les dépenses « à politique inchangée » et les taux
  d'intérêt.
- **Absents** : les migrations comme variable de politique, le logement et les territoires, les services publics
  par usager, la capitalisation, et les effets de long terme sur la productivité autres que par le capital physique.

## Une lacune du modèle central : l'absorption des chocs d'offre de travail

Pour tester le canal par lequel passe toute politique migratoire, on retire 500 000 actifs de façon permanente en
2028. Le modèle est comparé à Mésange (Insee et DG Trésor), qui publie une variante comparable (figure 1).

![Réponse à un choc permanent de population active : modèle et Mésange, pour 1 % d'actifs.](figures/f4_absorption.pdf){width=100%}

Deux défauts apparaissent.

- **Le PIB réagit trop vite.** Dans le modèle, il perd dès la première année 0,4 % pour 1 % d'actifs en moins,
  contre 0,04 % dans Mésange.
- **Le chômage revient trop lentement à l'équilibre.** Après 18 ans, l'emploi n'a absorbé que 76 % du choc ; le
  chômage reste plus bas de 0,2 point pour 1 % d'actifs en moins, contre 0,03 dans Mésange à long terme.

Ce comportement **ne dépend pas** de la vitesse de fermeture choisie : les régimes lent, rapide et « sur le chômage »
donnent le même résultat.

**Conséquence.** Une baisse de l'immigration fait baisser le chômage des personnes déjà présentes plus longtemps
qu'il n'est vraisemblable, ce qui améliore le solde public dans le modèle. Les résultats migratoires sont donc donnés
**aussi** dans une lecture d'« absorption complète » : à long terme, chaque nouvel actif trouve un emploi au taux de
chômage d'équilibre de son groupe. La correction de ce défaut est la lacune MAC-03, priorité 1.

## Multiplicateurs : écart à Mésange

Le banc d'essai calcule les multiplicateurs des chocs budgétaires standard et les compare aux variantes Mésange
(annexe B). Les deux modèles ne font pas les mêmes hypothèses : Mésange garde les taux d'intérêt réels constants,
alors que le modèle garde les taux nominaux exogènes et applique une règle budgétaire figée. Ces écarts servent
de repère, non de verdict.

Deux écarts ressortent.

- **L'investissement public.** Le multiplicateur du modèle croît avec le temps (0,7 à 1 an, 2,1 à 19 ans), alors
  que celui de Mésange décroît (1,3 puis 0,6 à 10 ans). L'écart est en grande partie **expliqué** : le modèle donne
  au capital public un effet d'offre, que Mésange exclut par construction.
- **Les baisses de cotisations employeurs.** Le modèle les traite surtout comme un soutien transitoire à la demande
  (0,7 à 1 an, 0,1 à 19 ans). Dans Mésange, elles ont un **effet d'offre durable** qui grandit avec le temps (1,3 à
  10 ans, 1,7 à long terme). Cet écart n'est pas expliqué à ce stade. Il est inscrit comme lacune majeure (MAC-04),
  car il touche directement les programmes qui baissent le coût du travail ou les impôts de production.

Mésange signale lui-même que son effet de long terme disparaît si les salaires suivent une courbe de Phillips plutôt
qu'une courbe salaire-chômage. La correction devra donc trancher une question de spécification, et non seulement
caler un paramètre.

La **reproductibilité** est vérifiée : les campagnes v1.0 et v1.2 des trois programmes sont reproduites à l'identique
(écart nul).

# Les migrations : étude et modèle

## La question

Le module n'a pas été construit pour traduire un programme. Il fournit un **cadre général** pour simuler n'importe
quel écart à la référence démographique de l'Insee. Cette référence suppose un solde migratoire de +150 000 par an à
partir de 2030 [E]. Il distingue quatre leviers, qui ne produisent pas les mêmes effets :

1. **Les entrées**, par motif : travail, famille, études, asile, Union européenne, autres.
2. **Le stock** : départs supplémentaires de personnes déjà présentes, au profil « séjour irrégulier » ou moyen.
3. **La composition** : un motif remplacé par un autre à flux total constant.
4. **Les conditions** : accès aux prestations, aide médicale de l'État, droit au travail des demandeurs d'asile,
   politique d'intégration.

## Les faits

| Grandeur | Valeur |
|---|---|
| Immigrés en 2025 | 8,0 millions, soit 11,6 % de la population ; un tiers sont devenus français [F] |
| Entrées en 2024 | 313 200 ; âge médian 26 ans ; un quart de moins de 19 ans ; 53 % de femmes [F] |
| Premiers titres de séjour (pays tiers) | 343 000 en 2024, 384 000 en 2025 (étudiants 31 %, famille 24 %, asile 23 %, travail 14 %) [F] |
| Taux d'emploi des 15-64 ans (2024) | immigrés 62,4 % ; descendants d'immigrés 58,1 % ; sans ascendance migratoire 71,4 % [F] |
| Taux d'emploi des 25-54 ans selon la durée de séjour (2022) | hommes 64 % avant 5 ans, 82 % après 10 ans ; femmes 41 %, puis 62 % [F] |
| Logement social (15-64 ans) | 32 % des immigrés, 14 % des non-immigrés [F] |

Sources : Insee (estimations de population, enquête Emploi, fichier détail du recensement 2022), DGEF.

## Ce que dit la littérature

- **Finances publiques.** Les études comptables trouvent une contribution nette de l'ensemble des immigrés
  **faible en valeur absolue**.
  - Pour la France, l'OCDE trouve +1,0 % du PIB hors biens publics, et −0,85 % si les biens publics sont imputés au
    coût moyen [E].
  - Le CEPII trouve entre −0,5 % et +0,05 % sur 1979-2011 [E].
  - Le signe dépend surtout du traitement des biens publics, de la structure par âge et de la qualification. Ces
    chiffres portent sur le **stock**. L'effet **marginal** d'un flux supplémentaire, que calcule le module, est une
    autre question.
- **Marché du travail.** La littérature ne converge pas.
  - Avec des salaires rigides, une partie des travaux trouve des effets défavorables sur l'emploi des natifs en
    concurrence directe [E].
  - D'autres trouvent des effets sur les salaires des ouvriers natifs, corrigés de la sélection, de −0,7 à −1,0 en
    élasticité pour le même groupe de qualification [E].
  - Ces effets sont **distributifs et locaux**. À long terme, le capital s'ajuste.
- **Démographie et retraites.** Un solde migratoire plus élevé accroît d'abord les cotisants, puis, bien plus tard,
  les pensions. Le COR estime qu'un écart de 80 000 entrées nettes par an modifie les dépenses de retraite d'environ
  0,4 à 0,5 point de PIB vers 2040-2045 [E].
- **Intégration.** La formation linguistique a un effet positif mesuré en France [E]. L'emploi progresse surtout
  pendant les 5 à 10 premières années.

## Le module

Le module suit des **cohortes d'écart**, c'est-à-dire les personnes en plus ou en moins par rapport à la référence,
par motif, sexe, âge et durée de séjour. Pour chaque cohorte, il calcule successivement :

- la mortalité et les départs, selon la durée de séjour ;
- les naissances ;
- l'emploi et le chômage d'insertion, puis l'efficacité relative des emplois ;
- les dépenses publiques par usager : éducation, santé, prestations familiales, aides au logement, minima sociaux
  (le RSA suppose cinq ans de séjour régulier [F]), asile, AME, pensions acquises au prorata de la durée en France.

Ces grandeurs sont ensuite transmises au modèle bouclé : population active, chômage structurel, productivité moyenne,
consommation publique et prestations. **Les impôts et cotisations sont calculés par le modèle bouclé** à partir de
l'emploi, des salaires et de la consommation, ce qui évite de les compter deux fois.

**Calage sur le recensement.** Les trajectoires d'emploi selon la durée de séjour ont été calées sur le fichier
détail du recensement 2022 (17,5 millions d'individus). L'écart absolu moyen est de **1,5 point** sur 16 cellules
(sexe, durée, âge), contre 5,0 points avant calage. La constante d'intégration estimée est de 7,3 ans (figure 2).
Limite : il s'agit d'une coupe transversale, où les effets de durée et de cohorte se mêlent.

![Taux d'emploi des immigrés de 25 à 54 ans selon la durée de séjour : recensement 2022 et module calé.](figures/f1_validation_rp.pdf){width=100%}

## La contre-expertise interne et ses corrections

Le Contradicteur a relevé 18 faiblesses dans la version 0.1. Les principales corrections intégrées dans la version
0.2 sont les suivantes.

- **Erreurs démontrées.**
  - Valeurs manquantes dans la dépense en cas de départs.
  - Unités incohérentes pour le solde migratoire.
  - Chômage structurel ajusté dans un seul sens.
  - Profil de santé surestimé de 18 %.
  - Condition de cinq ans des minima appliquée deux fois.
  - Effet d'intégration limité à tort aux cinq dernières cohortes.
- **Simplifications corrigées.**
  - L'effet de composition sur la productivité était amplifié une seconde fois par l'ajustement du capital ; il est
    désormais pondéré par la part du travail.
  - L'allocation chômage n'est plus versée aux primo-arrivants sans droits.
  - Le coût de l'asile est compté par demandeur, et non par personne protégée.
  - Le coût des éloignements est ajouté.
  - Le levier « stock » est borné.
- **Hypothèse révisée.** La part des prestations juridiquement inatteignable par une « priorité nationale » passe de
  35 % à 60 % en valeur centrale. Les variantes vont de 35 % (après révision constitutionnelle et renégociations) à
  100 % (droit constant : Conseil constitutionnel 2024, directives européennes, accords d'association, Convention
  européenne des droits de l'homme).

**Reste ouvert.**

- L'horizon de 20 ans omet l'essentiel des pensions futures des immigrés, ce qui avantage les hausses d'entrées et
  pénalise leurs réductions.
- Les réactions des flux aux conditions d'accueil ne sont pas représentées. Une étude danoise bien identifiée les
  trouve fortes.
- Les effets sur les salaires des natifs peu qualifiés, le logement et les transferts de fonds ne sont pas
  représentés.
- Le motif « famille » n'est pas découpé selon ce qui est juridiquement atteignable.

## Résultats

Tous les scénarios commencent en 2028. Ils sont simulés dans l'environnement de référence, avec la règle budgétaire
figée et des taux exogènes. Les montants budgétaires directs sont exprimés en euros de 2024.

![Solde migratoire inférieur ou supérieur de 80 000 par an à la référence : PIB et PIB par habitant, dans les deux lectures.](figures/f2_demographie.pdf){width=100%}

\begin{landscape}
\small

\input{tab_scenarios.tex}

\normalsize
\end{landscape}

*Lecture du tableau : « PIB/hab 2046 (%) (absorption complète) » donne d'abord le résultat du modèle bouclé, puis
entre parenthèses la lecture d'absorption complète.*

![Effets à 20 ans des leviers de politique migratoire (modèle bouclé).](figures/f3_leviers.pdf){width=100%}

**Lecture.**

1. **Le PIB évolue dans le même sens que la population active.** L'effet est fort pour une variation du solde total
   (−80 000 par an, soit −1,8 million d'habitants en 2046 : PIB −1,6 à −2,3 %). Il est plus faible quand on agit sur
   un seul motif.
2. **Le PIB par habitant évolue en sens inverse quand les personnes en moins travaillent moins que la moyenne.**
   C'est le cas des motifs familial et humanitaire. Pour les étudiants et les travailleurs, l'effet est proche de
   zéro, voire de signe opposé. Il s'agit d'un **effet de composition** : retirer des personnes dont le taux
   d'emploi est plus faible relève mécaniquement la moyenne. **Il ne dit pas** que le revenu des personnes déjà
   présentes augmente. À long terme, avec un capital qui s'ajuste, celui-ci ne varie que par les transferts publics
   et par les effets distributifs sur les salaires, non représentés.
3. **Le solde public.** Dans le modèle bouclé, moins d'immigration améliore le solde (+0,4 point de PIB en 2046 pour
   −80 000 par an). Mais cette amélioration vient presque entièrement de la baisse du chômage décrite au §2.3. En
   absorption complète, l'effet devient **négligeable**, inférieur à 0,05 point dans tous les scénarios de flux. Les
   personnes évitées auraient coûté en éducation, en santé et en prestations à peu près ce qu'elles auraient rapporté
   en impôts et cotisations sur vingt ans. Ce résultat concorde avec la littérature.
4. **Les conditions.**
   - La restriction des prestations aux étrangers hors UE améliore le solde de 0,12 point (3,2 Md€ par an) dans la
     valeur centrale de la part protégée. Le gain tombe vers zéro à droit constant et monte vers 5 Md€ après
     révision constitutionnelle. Ce chiffrage est **statique** : il ne tient compte ni des départs ni des pertes
     d'emploi induits.
   - La suppression de l'AME rapporte 0,8 Md€ si 35 % des soins sont reportés sur l'hôpital et les urgences.
   - Une politique d'intégration (+5 points d'emploi pour les primo-arrivants des motifs familial et humanitaire,
     3 000 € par entrant) accroît le PIB de 0,2 % à 20 ans pour un coût budgétaire presque neutre.

**Robuste ou incertain ?**

| Conclusion | Statut | Pourquoi |
|---|---|---|
| Le PIB suit la population active | robuste | même signe dans tous les régimes de fermeture et dans les deux lectures |
| Le PIB par habitant monte quand les entrées à faible emploi baissent | moyennement robuste | signe stable, ampleur divisée par 2 à 3 en absorption complète ; dépend des taux d'emploi calés |
| L'effet budgétaire des flux est faible à 20 ans | robuste en ordre de grandeur | concordant avec l'OCDE et le CEPII ; horizon trop court pour les pensions |
| Moins d'immigration fait baisser le chômage et améliore le solde | **fragile** | dû à l'absorption lente du modèle (MAC-03) |
| Économies de la priorité nationale | **très incertain** | dépend du droit (de 0 à 5 Md€) et des réactions, non représentées |

# La mesure P03 du RN revue avec le module

Le programme du RN annonce **15 Md€** d'économies sur le « coût de l'immigration » en 2027, et **29 Md€** en année
pleine, sans composition publiée. Le rapport 1.2 traduisait cette annonce en une baisse de transferts aux ménages de
15 Md€, faute de mieux. Le module permet de construire une traduction **hypothétique** [H] des orientations connues :

- entrées familiales divisées par deux (fin du regroupement familial et restriction des autres motifs familiaux) ;
- demandes d'asile divisées par deux ;
- 15 000 éloignements supplémentaires par an pendant cinq ans ;
- priorité nationale sur les prestations familiales, les aides au logement et les minima sociaux ;
- suppression de l'AME.

**Résultats.**

| | 2031 | 2036 | 2046 |
|---|---|---|---|
| Population (millions) | −0,23 | −0,60 | −1,37 |
| Dépenses directes évitées (Md€ 2024) | 5,6 | 7,7 | 12,2 |
| PIB (%) — modèle bouclé | −0,18 | −0,33 | −0,87 |
| PIB par habitant (%) — modèle bouclé (absorption complète en 2046 : +0,82) | +0,16 | +0,53 | +1,13 |
| Solde public (pt de PIB) — modèle bouclé (absorption complète en 2046 : +0,13) | +0,10 | +0,16 | +0,34 |

Ce qu'il faut en retenir :

- **Les dépenses directes évitées n'atteignent pas l'annonce.** Elles valent 5,6 Md€ en 2031, contre 15 Md€ annoncés
  pour 2027 et 29 Md€ en année pleine.
- **L'effet sur le solde est bien plus faible que les dépenses évitées.** Les personnes qui ne viennent pas ne paient
  pas non plus d'impôts ni de cotisations. En absorption complète, l'amélioration du solde en 2046 se limite à
  environ 0,13 point de PIB, c'est-à-dire à la partie « conditions » du paquet.
- **Ce chiffrage dépend fortement du droit.** À droit constant, la priorité nationale ne rapporterait presque rien ;
  il faudrait une révision constitutionnelle et des renégociations européennes pour approcher 5 Md€.
- **Une partie des effets n'est pas représentée.** Les réactions des flux, le coût administratif complet et les
  effets sur les salaires des natifs peu qualifiés manquent ; certains joueraient dans un sens, d'autres dans
  l'autre.

**Conséquence pour les conclusions antérieures.** Dans le rapport 1.2, la mesure P03 apportait 15 Md€ (puis davantage)
au solde du programme du RN. Avec le module, son apport net vraisemblable est d'un **ordre de grandeur inférieur**.
Le solde du programme du RN est donc probablement **surestimé** dans les publications antérieures. La campagne
complète du programme avec le module intégré sera recalculée à l'étape d'intégration (priorité 5), après la
correction de la lacune MAC-03.

# Les retraites : plan du deuxième chantier

Le module de retraites (M9) représente l'âge d'ouverture des droits par génération, la durée d'assurance, les
carrières longues, l'activité des seniors (validée hors échantillon sur 2020-2025) et une masse des pensions par
génération. Ses limites ont été inscrites au registre.

- **RET-01** : une seule pension moyenne par génération, avec un coefficient de pension marginale de 0,55 calé sur
  deux chiffrages. Il n'y a ni carrières hétérogènes, ni régimes en points, ni minimum contributif. Cette limite
  empêche l'analyse des inégalités demandée.
- **RET-02** : l'interaction avec la démographie et l'immigration est absente. Le module des migrations fournit
  maintenant les cohortes ; les pensions qu'elles acquièrent restent à brancher sur M9.
- **MAC-03** : l'absorption des actifs seniors maintenus en emploi par une réforme d'âge passe par le même mécanisme
  défaillant. Sa correction conditionne donc aussi les résultats sur les retraites.

**Ordre de travail.**

1. Corriger MAC-03 sur une branche expérimentale, avec comme cible la variante Mésange.
2. Construire des carrières types : longues, incomplètes, cadres et non-cadres, femmes à carrière interrompue.
3. Confronter le modèle au COR 2026 sur la trajectoire de référence et les quatre mesures de redressement (cibles
   déjà collectées).
4. Simuler les réformes des trois candidats et des variantes générales (âge, durée, indexation, taux de
   cotisation), en distinguant effets directs et indirects.

# Prochaines étapes et blocages

1. *(Réglé)* Versions 1.1 et 1.2 intégrées au laboratoire ; référence = v1.2 (V12-01).
2. **MAC-03**, absorption des chocs d'offre de travail : priorité 1 du laboratoire.
3. **Migrations, version 0.3** : effets sur les salaires et l'emploi des natifs par qualification ; ventilation des
   prestations par nationalité à partir de la microsimulation (le recensement contient la nationalité) ; réactions
   des flux aux conditions d'accueil ; horizon étendu au-delà de 2047 pour les pensions.
4. **Retraites** (chapitre 5).
5. **Fonctionnement régulier** : le cycle hebdomadaire autonome est écrit (`labo/PLANIFICATION.md`) mais **pas encore
   activé** : la création de la tâche planifiée demande l'accord explicite de Jean. Une fois activé, il traitera chaque
   semaine la lacune prioritaire et produira une branche expérimentale avec son rapport du banc d'essai. Rien ne sera
   intégré sans décision.

# Annexe A — Registre des lacunes (extrait au 29 novembre 2026) {-}

\input{tab_registre.tex}

# Annexe B — Banc d'essai de la référence v1.2 {-}

\input{banc_reference.tex}

# Annexe C — Reproduction {-}

Code : branche `labo` du dépôt (laboratoire, v1.2 intégrée) ; versions antérieures : `audit-v1.2`, `phase43` (gel v1.0). Les commandes :

```
python3 phase5/construire_environnement.py p4 part_constante   # ≈ 50 min
python3 phase5/construire_environnement.py p4 historique       # ≈ 50 min
python3 labo/banc/banc.py --etiquette reference-v1.2 --version v12 --sortie labo/reference/indicateurs_v12.json
python3 labo/banc/banc.py --etiquette v1.0 --version v10    # reproduit la v1.0 dans le même code
python3 labo/fiches/IMM/rp2022_immigres.py && python3 labo/fiches/IMM/valider_rp2022.py
python3 labo/fiches/IMM/scenarios.py && python3 labo/fiches/IMM/borne_absorption.py
python3 labo/fiches/IMM/test_absorption.py && python3 labo/fiches/IMM/robustesse_fermeture.py
python3 -m pytest -q tests/test_labo_m29.py
python3 rapport_v20/figures.py && bash rapport_v20/compiler.sh
```
