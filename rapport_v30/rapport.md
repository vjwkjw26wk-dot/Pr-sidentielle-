---
title: "Programmes présidentiels 2027 : croissance, niveau de vie, générations et dette publique"
subtitle: "Rapport économique de référence — modèle macro-micro dynamique, version 3.0"
author: "Projet « Présidentielle » — modèle ouvert de l'économie française"
date: "30 novembre 2026 — configuration p5, moteur dynamique M32-M35 (branche moteur-dynamique)"
lang: fr-FR
documentclass: report
top-level-division: chapter
classoption: [11pt, a4paper]
geometry: [margin=2.3cm, top=2.4cm, bottom=2.4cm]
mainfont: "TeX Gyre Pagella"
mathfont: "Latin Modern Math"
sansfont: "TeX Gyre Heros"
monofont: "DejaVu Sans Mono"
linestretch: 1.1
toc: true
toc-depth: 2
numbersections: true
colorlinks: true
linkcolor: "blue!50!black"
urlcolor: "blue!50!black"
header-includes: |
  \input{entete.tex}
---

# Résumé exécutif {-}

**Ce que fait ce rapport.** Il compare les programmes économiques de Jean-Luc Mélenchon, Marine Le Pen et Édouard
Philippe, tels que chiffrés dans le corpus du projet (arrêté au 24 novembre 2026), à un scénario de référence « à
politique inchangée », sur cinq ans (2031) et dix ans (2036). Il s'appuie sur un modèle macroéconomique de l'économie
française couplé, pour la première fois, à une microsimulation **dynamique** : 86 600 personnes représentatives des
ménages ordinaires sont suivies année après année, vieillissent, changent d'emploi, partent à la retraite selon leur
carrière, forment ou quittent des ménages, et leurs impôts et prestations sont recalculés chaque année par OpenFisca.
Le rapport cherche à expliquer **pourquoi** chaque programme produit ses effets, pour **qui**, et **sous quelles
hypothèses**, plutôt qu'à décerner un classement.

**Cinq conclusions robustes** (elles tiennent dans toutes les variantes testées) :

1. **Le programme Mélenchon est le seul qui améliore nettement le niveau de vie réel moyen** (+3,6 % en 2031, +3,8 %
   en 2036, médiane +5 %), avec un profil fortement redistributif (premier décile +6 à +7 %, dernier décile −1 à
   −1,5 %) et une baisse de la pauvreté de 2 points. Il réduit la dette publique (−12 points de PIB en 2031,
   −18 points en 2036 par rapport à la référence) grâce à des hausses de prélèvements supérieures aux dépenses
   nouvelles. Mais l'activité recule à partir de 2032 (PIB −1,9 % en 2036), sous l'effet du coût du travail (SMIC
   +15 %, cotisations), de la retraite à 62 ans et d'une inflation plus forte (+4,8 % de niveau des prix en 2036).
2. **Le programme Le Pen dégrade à la fois l'activité, le niveau de vie et la dette** : PIB −2,1 % en 2031 et −2,3 % en 2036, niveau de vie −1,4 %, dette +3,8 puis +7,2 points. Le retour à 62 ans en est la cause principale
   (−620 000 emplois et +9 points de dette à lui seul en 2036) ; les économies sur les prestations, réparties sur les
   ménages qui les perçoivent, frappent d'abord les familles monoparentales, les chômeurs et le premier décile.
3. **Le programme Philippe a un effet presque nul sur le niveau de vie moyen à dix ans** (−0,3 % en 2031, +0,3 % en
   2036), avec une majorité de légers gagnants (66 %) par la baisse relative des prix, mais il **augmente la dette**
   (+4,8 puis +7,8 points) et le chômage (+3 points en 2031), surtout à cause de l'allongement à 37 heures traduit
   par le modèle et de la bascule impôts de production / cotisations, que le relèvement de l'âge à 65 ans ne compense
   qu'en partie.
4. **Les écarts entre générations sont l'apport le plus net du modèle dynamique.** Les générations nées entre 1955 et
   1964, déjà retraitées à l'entrée en vigueur des programmes, perdent avec Mélenchon (−1,3 à −2 %) et avec Le Pen
   (−2,4 à −2,6 %), par l'inflation et l'indexation décalée des pensions ou par les économies de prestations ; les
   générations nées après 1985 gagnent nettement avec Mélenchon (+5 %) ; les ménages avec de jeunes enfants sont les
   plus touchés par le programme Le Pen.
5. **La dette ne pèse sur le niveau de vie que lorsqu'il faut la financer.** Dans la lecture centrale (règle
   budgétaire figée), une dette plus élevée n'a qu'un effet direct modeste sur les ménages (+0,3 point de PIB de
   charge d'intérêts pour Le Pen en 2036). Si l'on impose aux programmes de garder le déficit de la référence, le financement retirerait encore 1,9 à 2,4 points de revenu disponible réel en 2036 avec Le Pen, et 0,9 à 3,4 points avec Philippe selon l'horizon ; à l'inverse,
   l'excédent dégagé par Mélenchon pourrait être redistribué. **La soutenabilité est un arbitrage entre niveau de vie
   immédiat et futur, pas un coût caché déjà inclus dans les chiffres centraux.**

**Combinaisons favorables au niveau de vie.** À partir de 26 mesures simulées isolément, quatre combinaisons
cohérentes et financées ont été simulées dans le moteur dynamique (chapitre \ref{ch:combinaisons}). Les meilleures
reposent sur la prime d'activité, la première tranche de l'impôt sur le revenu, la CSG des revenus d'activité, le RSA
et les prestations familiales. Elles augmentent le niveau de vie médian de 1,3 à 2,6 % à dix ans, avec 70 à 80 % de
gagnants et moins de 5 % de perdants, sans inflation ni recul de l'activité, et réduisent légèrement la dette. Elles
restent loin du gain du programme Mélenchon, qui redistribue des montants dix fois plus élevés, mais sans ses coûts
(activité, prix, retraités). Leur financement par les droits de succession paraît « gratuit » pour le niveau de vie
parce que les transmissions n'entrent pas dans le revenu disponible ; financée autrement (IS, fonctionnement, TVA), la
combinaison équilibrée garde 80 % de son gain. **Ces combinaisons sont des tests, pas des propositions.**

**Ce qui reste incertain.** L'ampleur des effets à dix ans dépend fortement de trois hypothèses : la pente de la
courbe de salaire et le mode de retour au plein emploi (configurations p5x et β = 0,044), et la transmission de l'âge légal à l'âge effectif de départ. Avec une fermeture explicite (p5x), l'effet du programme Mélenchon sur le PIB à dix ans s'annule presque (−0,1 % au lieu de −1,9 %) ; avec une transmission complète de l'âge légal, la dette du programme Le Pen augmente de 12,8 points au lieu de 7. Le classement Le Pen / Philippe sur la dette change selon ces hypothèses ; celui de Mélenchon, non. La croissance de la productivité, qui semblait décisive dans une première version des calculs, ne l'est pas : l'écart venait d'un défaut de la variante, corrigé (annexe B).

\clearpage

# Guide de lecture {-}

**Écarts à une référence.** Tous les résultats sont des **écarts** entre un monde « avec programme » et un monde de
référence à politique inchangée, construits avec les mêmes hypothèses. Le niveau de la référence (croissance, dette)
n'est pas une prévision : il sert d'étalon commun.

**Statut des nombres.** Chaque grandeur est rattachée à une catégorie :

| Étiquette | Signification | Exemple |
|---|---|---|
| **[OBS]** donnée observée | statistique publiée | population au 1er janvier, pension moyenne DREES |
| **[L]** valeur de la littérature | reprise d'une étude publiée | écart de mortalité par niveau de vie |
| **[EST]** paramètre estimé | économétrie sur données ouvertes | élasticité des exportations −0,59 |
| **[CAL]** paramètre calibré | choisi pour reproduire une grandeur | part des départs avec décote |
| **[HYP]** hypothèse | convention ou jugement | législation indexée sur les prix |
| **[SIM]** résultat simulé | produit par le modèle | effet d'un programme sur la dette |

Une calibration n'est **jamais** une validation : un paramètre calibré reproduit sa cible par construction.

**Horizons.** Les programmes entrent en vigueur en 2027 (2028 pour certaines mesures de retraite) : « 5 ans » désigne
2031, « 10 ans » 2036.

**Niveau de vie.** Revenu disponible du ménage (revenus d'activité et de remplacement, revenus du patrimoine, moins
l'impôt sur le revenu, plus les prestations simulées) divisé par le nombre d'unités de consommation, en euros
constants (déflaté par l'indice des prix de chaque monde). Les variations sont mesurées sur les mêmes ménages dans les
deux mondes.

**Lectures du niveau de vie.** **S** statique (mesures appliquées aux ménages de 2024) ; **H** hybride (ménages de
2024 figés, effets macroéconomiques reportés — méthode de la version 1.2) ; **D** dynamique (ménages suivis douze ans,
boucle de consommation — méthode de ce rapport).


# Le simulateur et ses hypothèses

## Fonctionnement général

Le simulateur relie trois blocs (figure \ref{fig:schema}).

\begin{figure}[H]\centering
\begin{tikzpicture}[node distance=7mm and 9mm, every node/.style={font=\small},
  b/.style={draw, rounded corners, fill=blue!6, align=center, minimum height=10mm, text width=38mm},
  m/.style={draw, rounded corners, fill=orange!8, align=center, minimum height=10mm, text width=38mm},
  g/.style={draw, rounded corners, fill=green!7, align=center, minimum height=10mm, text width=38mm}]
\node[b] (macro) {\textbf{Modèle macroéconomique}\\production par branche, emploi, salaires, prix, commerce, finances publiques, dette};
\node[m, right=of macro] (micro) {\textbf{Microsimulation dynamique}\\86 600 personnes suivies 2024-2036 : démographie, carrières, retraites};
\node[g, below=of micro] (of) {\textbf{OpenFisca}\\impôt sur le revenu, RSA, prime d'activité, allocations familiales, aides au logement};
\node[b, below=of macro] (prog) {\textbf{Programme}\\mesures traduites en leviers (dépenses, impôts, transferts, règles)};
\draw[-{Stealth}] (prog) -- (macro);
\draw[-{Stealth}] (prog) -- (of);
\draw[-{Stealth}] (macro.north east) to[bend left=15] node[above, font=\scriptsize]{emploi, salaires, prix, pensions} (micro.north west);
\draw[-{Stealth}] (micro) -- (of);
\draw[-{Stealth}] (of.west) to[bend left=10] node[below, font=\scriptsize, pos=0.6]{revenus par décile → consommation} (macro.south east);
\end{tikzpicture}
\caption{Architecture du simulateur. La boucle macro-micro passe par la consommation des ménages.}\label{fig:schema}
\end{figure}

1. **Le modèle macroéconomique** (64 produits, 17 branches marchandes, équations estimées sur 1996-2019) calcule la
   production, l'emploi, les salaires, les prix, le commerce extérieur, les comptes des sociétés et des
   administrations publiques. Le chômage d'équilibre dépend du coin socio-fiscal et du SMIC ; une « fermeture »
   ramène progressivement l'économie vers ce chômage d'équilibre.
2. **La microsimulation dynamique** part de 41 000 ménages du recensement 2022, aux revenus calés sur les données
   fiscales 2024. Chaque année, elle applique décès, naissances, formation et séparation des couples, départs du
   foyer parental, migrations, puis les transitions sur le marché du travail et les départs à la retraite. Les
   effectifs sont alignés sur la démographie de l'Insee et sur l'emploi du modèle macroéconomique.
3. **OpenFisca**, le moteur de calcul socio-fiscal public, recalcule chaque année l'impôt et les prestations de chaque
   ménage, avec la législation de 2024 indexée sur les prix, réformée par les mesures du programme.
4. **La boucle** : la variation du revenu disponible par décile corrige la consommation agrégée du modèle
   macroéconomique (les ménages modestes consomment une plus grande part d'un supplément de revenu), et la macro est
   relancée jusqu'à cohérence.

**Règle budgétaire.** Dans la lecture centrale, la règle de la référence est figée : l'État ne réagit pas au
supplément de déficit ou d'excédent créé par un programme. Cette convention isole l'effet propre des mesures ; elle
n'est pas réaliste à long terme et le chapitre \ref{ch:dette} examine ce que coûterait le financement.

## Ce que change le passage du statique au dynamique

La version 1.2 décrivait l'effet d'un programme sur une **photographie de 2024** : les ménages ne vieillissaient pas,
personne ne partait à la retraite ni ne trouvait d'emploi, l'impôt et les prestations n'étaient calculés qu'une fois.
La version 3.0 suit des **trajectoires** :

| | Statique (M10) | Hybride (v1.2, M16) | Dynamique (v3.0, M32-M35) |
|---|---|---|---|
| Population | 2024, figée | 2024, figée | renouvelée chaque année, calée sur l'Insee |
| Statuts | 2024 | inchangés, emploi « en espérance » | transitions annuelles alignées sur la macro |
| Impôt, prestations | une fois (2024) | montant de 2024 indexé | OpenFisca chaque année |
| Retraite | — | canal moyen des seniors | carrière, durée validée, décote, surcote |
| Génération | âge à l'horizon | âge à l'horizon | année de naissance, suivie |
| Consommation | terme fixe | terme fixe | correction annuelle, point fixe |

Trois mécanismes économiques deviennent visibles :

- **le calendrier des effets par génération** : un relèvement de l'âge légal touche une génération l'année où elle
  aurait dû partir, puis lui verse une pension plus élevée ; un retour à 62 ans fait l'inverse ;
- **l'inflation et l'indexation** : une hausse des prix érode d'abord les revenus revalorisés avec retard (pensions,
  prestations) et les patrimoines ;
- **la progressivité à froid** : à barème indexé sur les prix, une hausse des salaires réels augmente l'impôt plus
  que proportionnellement et réduit les prestations sous condition de ressources.

**Ce que cela change dans les résultats** (figure \ref{fig:methodes}). Le **signe** et l'**ordre** des effets
moyens ne dépendent pas de la méthode ; leur **ampleur** et surtout leur **répartition** en dépendent. La lecture
hybride surestimait la perte du programme Le Pen (−1,7 % contre −1,4 % en 2036), parce qu'elle traitait le retour à
62 ans comme une perte d'emploi répartie sur tous les ménages, sans verser les pensions correspondantes ; elle
surestimait le gain du premier décile chez Mélenchon (+11 % contre +6 %) ; elle sous-estimait la part de gagnants chez
Philippe (32 % contre 66 %).

![Niveau de vie réel moyen selon la méthode : statique (mesures sur les ménages de 2024), hybride (v1.2) et dynamique (v3.0). La lecture statique ne dépend pas de l'horizon.\label{fig:methodes}](figures/f03_niveau_de_vie_methodes.pdf){width=100%}

## Hypothèses économiques et démographiques principales

| Domaine | Hypothèse centrale | Statut | Effet sur les résultats |
|---|---|---|---|
| Croissance de référence | FMI jusqu'en 2031, puis productivité de long terme et population active | [OBS]/[HYP] | faible sur les écarts, forte sur la dette en niveau |
| Taux d'intérêt | OAT à 4,89 % (octobre 2026) maintenue, taux apparent convergeant au rythme de 1/8 par an | [OBS]/[HYP] | charge d'intérêts de référence |
| Courbe de salaire | pente β = 0,018 (Mésange), chômage d'équilibre dépendant du coin socio-fiscal et du SMIC | [CAL] | forte sur les mesures de coût du travail |
| Retour à l'équilibre | fermeture de demande calibrée sur Mésange (ρ = 0,10) | [CAL] | forte à 10 ans |
| Commerce extérieur | exportations −0,59 [EST], importations 0,35 (Mésange) | [EST]/[CAL] | moyenne |
| Âge légal | 62 % des actifs seniors supplémentaires restent en emploi ; transmission à l'âge effectif 0,6 | [EST]/[CAL] | **la plus forte** pour Le Pen |
| Consommation | propensions à consommer par décile de 0,90 (D1) à 0,40 (D10) | [CAL]/[L] | boucle de consommation |
| Démographie | projection centrale Insee 2026 ; mortalité plus élevée en bas de l'échelle des revenus | [OBS]/[L] | générations |
| Législation | barèmes et prestations indexés sur les prix (politique inchangée) | [HYP] | progressivité à froid |
| Règle budgétaire | figée (aucune réaction au déficit créé par le programme) | [HYP] | dette ; voir chapitre \ref{ch:dette} |

## Carrières individuelles et retraites (étape V3-02)

**Pourquoi il fallait reconstituer des carrières.** Le recensement ne dit rien du passé professionnel des personnes,
et les données individuelles de carrière (échantillon interrégimes) ne sont pas ouvertes. La version précédente
calculait une pension égale à 72 % du dernier salaire, sans durée d'assurance ni décote : elle ne pouvait pas
distinguer une carrière complète d'une carrière hachée, ni mesurer correctement l'effet d'une réforme de la durée
requise.

**Méthode.** Les carrières sont **imputées** de façon statistique, puis **prolongées** par la simulation.

- *Imputation* [CAL] : âge de début de validation selon la catégorie sociale (cadres 21 ans, employés et ouvriers
  17,5 ans, avec une dispersion de ±2 ans) ; part des années validées, périodes assimilées comprises (hommes 1,00,
  femmes 0,95, réduite pour les personnes inactives), avec une hétérogénéité individuelle de ±15 % ; majoration de
  8 trimestres par enfant pour les mères, le nombre d'enfants étant tiré dans la distribution de la descendance
  finale [OBS Insee] ; salaire annuel moyen de référence égal à 90 % du dernier salaire [HYP].
- *Prolongation* [OBS règles, simplifiées] : 4 trimestres par année d'emploi, 4 puis 2 par année de chômage,
  4 trimestres d'assurance vieillesse des parents au foyer pour une mère inactive d'un enfant de moins de 3 ans,
  8 trimestres par naissance ; le salaire de référence se relève quand une année est meilleure.
- *Liquidation* : âge d'ouverture des droits et durée requise de chaque génération, selon la législation ou la règle
  du programme ; carrières longues dès deux ans avant l'âge légal ; pension = taux × salaire de référence × prorata
  de durée × (1 − 1,25 % par trimestre manquant + 1,25 % par trimestre de surcote), plafonnée à 20 trimestres de
  décote et annulée à 67 ans ; pour les inactifs sans taux plein, 70 % liquident au titre de l'inaptitude ou de
  l'invalidité [CAL]. Les sorties d'activité après 55 ans sont cinq fois plus probables pour une personne au taux
  plein [CAL]. Le taux est calé pour conserver la masse des pensions de la version précédente : V3-02 modifie la
  **répartition** des pensions, pas leur total.

![Validation des carrières reconstituées (monde de référence) : durée validée à la liquidation, part des départs avec décote et surcote, âge moyen de liquidation. Pointillés : valeurs observées (DREES, éd. 2025).\label{fig:carrieres}](figures/f08_carrieres.pdf){width=100%}

**Confrontation aux données** (figure \ref{fig:carrieres}) :

- en 2025, 10,7 % des liquidants partent avec décote (DREES : 11 % pour la génération 1953) et 754 000 personnes
  liquident (781 000 primo-liquidants en 2023) ;
- l'âge moyen de liquidation se situe vers 63,9 ans pour les femmes et 64,4 ans pour les hommes à partir de 2027
  (DREES 2023 : 63 ans 1 mois et 62 ans 4 mois, avant la montée de l'âge légal à 64 ans) ;
- **écarts publiés** : la surcote est trop fréquente (16 à 36 % contre 15 %), la décote monte à 16-29 % pour les
  générations dont la durée requise augmente, les femmes liquident plus tôt que les hommes alors que c'est l'inverse
  dans les données, et l'écart de pension entre femmes et hommes est sous-estimé (pension des femmes inférieure de
  15 à 25 % selon les années, contre 28 % observé). La durée médiane à la liquidation est de 171 trimestres
  (10 % en dessous de 134).

**Ce que V3-02 change dans les résultats** (tableau ci-dessous). L'effet moyen des programmes bouge peu (au plus
0,15 point), mais la **répartition entre générations** change : les générations qui partent sous la nouvelle règle
(1965-1974) gagnent moins avec le retour à 62 ans de Mélenchon (+1,5 % au lieu de +2,7 % en 2036), parce que les
nouveaux retraités ont désormais des pensions proratisées et parfois décotées au lieu de 72 % de leur salaire ; la
génération 1955-1964 perd davantage avec Le Pen (−2,6 % au lieu de −1,4 %).

*Effet de V3-02 sur les résultats (niveau de vie réel, %, écart à la référence).*

{{TABLE:t05_v302_changements}}

## Calibration, validation et cohérence (étape V4)

**Cohérence interne** [SIM, contrôles automatiques : 29 tests réussis, 2 non applicables] :

- **comptes macroéconomiques** : identités des comptes des sociétés exactes ; la dette suit le solde aux ajustements
  conventionnels près ;
- **démographie** : avant calage, décès simulés entre 95 et 103 % de l'Insee et naissances entre 96 et 105 % ;
  l'écart maximal d'une cellule âge × sexe atteint 33 % (cellules minces des grands âges), corrigé par le calage ;
- **marché du travail** : chômage de l'échantillon égal au chômage macroéconomique plus un écart constant (concept
  déclaré du recensement contre concept du BIT), à 0,3 point près ; emploi à 1,5 % près sur douze ans ;
- **revenus** : à l'année de base, le moteur reproduit le niveau de vie de la microsimulation statique (écart moyen
  0,02 %) ; sur douze ans, le revenu des ménages simulés croît de 3,4 % de moins que le revenu disponible macroéconomique (2,7 % avant V3-02 ; dérive publiée, seuil de contrôle porté de 3 à 4 %) ;
- **micro-macro par programme** : écart entre le revenu disponible réel des ménages simulés et celui de la macro
  inférieur à 1 point (Mélenchon −0,9, Le Pen +0,1, Philippe −0,4 point en 2036) ;
- **boucle de consommation** : convergence en une itération (écart de 30 à 150 M€ par an) ;
- **non-régression** : versions 1.2 et refonte v2 reproduites à l'identique (24 tests).

**Validation historique et empirique** (travaux antérieurs, non refaits) :

- rétrosimulations hors échantillon : le modèle bat le prolongement naïf pour l'investissement, les importations,
  l'emploi et les prix, **mais pas pour la croissance du PIB** ; il ne représente ni la crise sanitaire ni l'épisode
  inflationniste 2022-2024 ;
- prévision ex ante (origines 2010-2016) : erreur moyenne sur la croissance de 0,39 point à 1 an, inférieure à celle
  du FMI du même millésime ; moins bonne que le FMI sur l'inflation ;
- choc identifié du CICE : 71 000 emplois en 2016 contre environ 100 000 dans les évaluations ex post ;
- âge légal : +307 000 emplois pour un an d'âge légal à long terme contre 210 000 à 230 000 pour les trois modèles du
  COR (2026) — le modèle est dans le haut de la fourchette ;
- démographie : réplique des 29 scénarios de l'Insee à moins de 0,1 %.

**Fourchettes d'incertitude.** Elles proviennent de sensibilités une à une sur les paramètres qui comptent (annexe B) et de configurations alternatives du modèle. Ce ne sont pas des intervalles de confiance
statistiques.

## Limites persistantes

- **La croissance à long terme** n'est pas mieux prévue par le modèle que par un prolongement naïf ; les écarts à dix
  ans reposent sur des mécanismes calibrés (courbe de salaire, fermeture), pas validés empiriquement.
- **La traduction des programmes** (corpus de novembre 2026) est une étape d'interprétation : des mesures non
  chiffrées par les candidats ont reçu des montants [HYP], et certaines mesures sont représentées de façon fruste
  (temps de travail, réindustrialisation, « coût de l'immigration »).
- **La microsimulation** surestime la fragmentation des ménages (taille moyenne 2,15 → 1,97 en douze ans), n'a pas
  de patrimoine individuel (revenus du capital indexés en bloc) et reconstitue les carrières sans données
  individuelles.
- **Les effets démographiques des programmes** (immigration, natalité) ne sont pas chiffrés par le corpus ; une
  variante montre le mécanisme mais ne peut être interprétée (chapitre \ref{ch:dette}, encadré).
- **Les comportements** non modélisés : offre de travail individuelle hors prestations, épargne de précaution
  individuelle, réactions des entreprises au niveau microéconomique, effets de confiance.

# La trajectoire de référence

La référence prolonge la législation de fin 2026 sans mesure nouvelle. Elle n'est pas une prévision : elle sert
d'étalon. Elle est néanmoins préoccupante, et cela conditionne la lecture de tous les programmes : la croissance
reste faible (0,6 à 1,2 % par an), le chômage monte de 7,1 % à 9,3 %, et la dette passe de 113 % à 154 % du PIB en
2036, parce que le taux apparent de la dette (de 2,7 % à 4,3 %) dépasse la croissance nominale (2 à 3 %) : la
charge d'intérêts atteint 6,3 % du PIB et **11,3 % des recettes publiques en 2036, contre 4 % en 2024**.

![Trajectoire de référence : croissance, chômage, dette et solde publics.\label{fig:ref}](figures/f01_reference.pdf){width=100%}

{{TABLE:t01_reference}}

# Effets macroéconomiques des programmes

![Effets macroéconomiques des programmes (écarts à la référence).\label{fig:macro}](figures/f02_macro_programmes.pdf){width=100%}

\petit
{{TABLE:t02_macro_programmes}}

\small *Écarts à la référence. Le PIB par habitant évolue comme le PIB : la population est la même dans tous les
mondes (aucun programme ne chiffre d'effet démographique). RDB : revenu disponible brut des ménages (comptes
nationaux).*
\finpetit

**Mélenchon : une relance par les revenus qui s'essouffle.** La hausse du SMIC (+15 %), du point d'indice (+10 %), des
transferts et des dépenses publiques soutient la demande : le PIB gagne 1,2 % la première année, l'emploi 200 000,
le chômage baisse de 1,4 point. Mais le coût du travail augmente, les prix aussi (+1,3 % dès 2027, +4,8 % en 2036), la
compétitivité se dégrade, et la retraite à 62 ans retire des actifs : à partir de 2032, le PIB passe sous la
référence (−1,9 % en 2036) et l'emploi recule (−490 000). Le revenu disponible réel reste pourtant supérieur de 2,4 %,
car les salaires et les transferts augmentent plus que les prix. Les hausses de prélèvements (patrimoine, revenus
élevés, entreprises) dépassent les dépenses nouvelles : le solde s'améliore de 1,2 point de PIB et la dette baisse de
18 points en 2036.

**Le Pen : moins d'actifs, moins de production, plus de dette.** Le retour à 62 ans (avec 168 trimestres) réduit
l'offre de travail : −620 000 emplois et −2,1 % de PIB à lui seul en 2036. Les économies sur les prestations (« coût de
l'immigration », 15 Md€ réparties sur les bénéficiaires de prestations) et sur le fonctionnement de l'État réduisent
la demande. La baisse de TVA sur l'énergie abaisse les prix (−0,9 % en 2036) sans compenser. Le revenu disponible
réel recule de 1,2 %, la dette monte de 7 points.

**Philippe : un choc d'offre ambigu.** La hausse de la durée du travail à 37 heures (telle que traduite) et la
bascule impôts de production / cotisations font d'abord monter le chômage (+3 points en 2031) ; le relèvement de
l'âge à 65 ans et l'investissement public soutiennent ensuite le PIB (+1,4 % en 2036). Mais les recettes baissent
(−36 Md€ en 2036) plus que les dépenses (−12 Md€) : la dette augmente de 8 points.

# Niveau de vie, inégalités et générations

## Effets moyens et distributifs

{{TABLE:t03_distribution}}

*Moyen : niveau de vie réel moyen ; Médian : médiane de la population ; gagnants/perdants : personnes dont le niveau
de vie varie de plus de ±0,5 % ; D1, D5, D10 : déciles de niveau de vie de 2024 ; pauvreté : taux à 60 % de la
médiane de la référence ; Gini en centièmes.*

![Effet sur le niveau de vie réel par décile de niveau de vie de 2024 (lecture dynamique en 2031 et 2036, lecture hybride en pointillés).\label{fig:deciles}](figures/f04_deciles.pdf){width=100%}

**Mélenchon** améliore le niveau de vie de 75 % des personnes ; le gain décroît avec le revenu, du premier décile
(+6 à +7 %) au neuvième (+3 %), et le dernier décile perd (−1 à −1,6 %), sous l'effet de la fiscalité du patrimoine et
des hauts revenus. La pauvreté baisse de 2 à 2,5 points et le coefficient de Gini d'un point.

**Le Pen** fait 46 à 49 % de perdants pour 8 à 13 % de gagnants. Le premier décile perd le plus (−3 %), puis la perte
se stabilise vers −1 % : les économies de prestations sont concentrées en bas, la perte d'emploi et de salaires
touche toute la distribution. La pauvreté augmente d'un point.

**Philippe** a un effet faible et assez uniforme : 65 % de légers gagnants (baisse relative des prix), 11 à 13 % de
perdants, concentrés en 2031 dans le premier décile (−1,4 %), pendant la montée du chômage.

![Gagnants et perdants (% des personnes, écart de niveau de vie réel supérieur à ±0,5 %).\label{fig:gp}](figures/f06_gagnants_perdants.pdf){width=75%}

## Générations

![Effet sur le niveau de vie réel par génération de naissance de la personne de référence du ménage.\label{fig:gen}](figures/f05_generations.pdf){width=100%}

Le modèle dynamique permet de suivre les **mêmes générations** dans le temps. Trois constats :

1. **Les générations déjà retraitées en 2027 (nées avant 1965) ne profitent pas des mesures d'âge et subissent les
   effets de prix.** Avec Mélenchon, la génération 1955-1964 perd 1,3 % en 2031 et 2 % en 2036 : ses pensions sont
   revalorisées avec un an de retard dans un environnement plus inflationniste, et ses patrimoines sont davantage
   taxés. Avec Le Pen, elle perd 2,4 à 2,6 % (économies de prestations, moindres revenus du patrimoine).
2. **Les générations en âge de travailler et leurs enfants gagnent avec Mélenchon** (+3 à +4 % pour 1975-1984, +5 % pour 1985-1994, +8 à +12 % pour les ménages les plus jeunes), par les salaires, le SMIC et les transferts.
3. **Les ménages des jeunes enfants (nés après 2010) perdent le plus avec Le Pen** (−7 % en 2031, −3,4 % en 2036), par
   les économies de prestations familiales et sociales ; la perte se réduit avec le temps parce que les enfants
   grandissent et que la composition des ménages change.

{{TABLE:t04_groupes}}

*Effet sur le niveau de vie réel en 2036 (%), selon la situation de la personne de référence du ménage.*

## Retraites et transferts sociaux

- **Mélenchon** : la retraite à 62 ans (avec la durée de la loi de 2014) avance les départs ; les nouveaux retraités
  y gagnent du temps de retraite mais une pension souvent proratisée ; les retraités déjà partis perdent du pouvoir
  d'achat (−1,4 % pour les ménages de retraités en 2036). Les transferts et l'assurance chômage plus généreux profitent
  aux chômeurs (+7,5 %) et aux familles monoparentales (+7,8 %). Les ménages dont la personne de référence est inactive gagnent le plus (+15 %) : ce petit groupe concentre les minima sociaux revalorisés et les départs anticipés en retraite.
- **Le Pen** : la retraite à 62 ans pour les carrières commencées tôt (168 trimestres) augmente la masse des
  pensions (+15 Md€ de dépenses en 2036) mais réduit l'emploi ; les familles nombreuses et monoparentales perdent 2 à
  3 % par les économies de prestations.
- **Philippe** : la retraite à 65 ans réduit les dépenses (−3 Md€ en 2036) et augmente l'emploi des seniors
  (+260 000) ; les générations qui partent pendant la montée en charge (1965-1974) y perdent en 2031, puis le gain
  d'activité et la baisse des prix l'emportent.

# Les mesures structurantes et leur propagation

## Méthode

Chaque programme est découpé en blocs de mesures économiquement homogènes. Chaque bloc est simulé **seul** ; on suit
sa chaîne de transmission : coût ou économie budgétaire → demande et offre → emploi et salaires → prix et revenus →
consommation → recettes publiques → dette et niveau de vie. La somme des blocs est comparée au programme complet :
les interactions sont faibles sur le PIB (la somme des blocs diffère du total de 0 à 0,2 point en 2036), ce qui autorise une lecture par bloc, mais elles ne sont pas nulles sur la dette (jusqu'à 3 points pour Mélenchon, par les effets de prix et de dénominateur). Les blocs sont simulés sans boucle de consommation : le total diffère donc légèrement de la lecture dynamique (Le Pen : dette +6,5 au lieu de +7,2 points).

![Contribution des blocs de mesures au PIB et au revenu disponible réel en 2036 (chaque bloc simulé seul).\label{fig:blocs}](figures/f12_blocs.pdf){width=100%}

\petit
\small
{{TABLE:t10_blocs_2036}}

*Effets en 2036, écarts à la référence ; dépenses et recettes publiques en Md€ courants (ex post, y compris les effets
de bouclage).*
\finpetit

## Mélenchon

**SMIC +15 % et point d'indice +10 %** — le bloc le plus puissant.

- *Effet direct* : les salaires réels montent de 2,7 % dès 2027 et de 3,1 % en 2036 ; le revenu disponible réel
  augmente de 2,8 %, la consommation de 2,4 %.
- *Effets indirects* : le coût du travail plus élevé est répercuté dans les prix (+1 % en 2027, +2,7 % en 2036) ; la
  compétitivité se dégrade ; le chômage d'équilibre augmente avec le SMIC.
- *Effets induits* : la demande soutient d'abord l'emploi (+74 000), qui devient négatif à long terme (−200 000).
- *Financement* : la masse salariale publique augmente les dépenses (+59 Md€ en 2027, +134 Md€ en 2036 avec les
  prix) ; les cotisations, la TVA et l'impôt sur des salaires plus élevés en récupèrent les deux tiers ; la dette
  augmente de 2,8 points.

**Fiscalité des ménages et du patrimoine** (barème de l'IR à 14 tranches, PFU, ISF, successions) : +45 à +51 Md€ de
recettes, effet très faible sur l'activité (−0,1 % de PIB), perte de revenu concentrée sur le dernier décile ; c'est
la principale source de réduction de la dette (−13 points en 2036).

**Retraite à 62 ans** : elle réduit l'emploi de 475 000 en 2036, le PIB de 1,6 %, et augmente la dette de 7,5 points :
c'est le principal frein de long terme du programme.

**Dépenses et investissement publics** : +1,0 à +1,3 % de PIB, +310 000 à +400 000 emplois, investissement total
+10 % en 2036, financés aux quatre cinquièmes par les recettes induites.

## Le Pen

**Retraite à 62 ans (carrières longues, 168 trimestres)** — l'essentiel du bilan.

- *Mécanisme* : moins d'actifs seniors (−620 000 emplois en 2036), moins de production (−2,1 %), plus de pensions
  (+15 Md€) et moins de cotisations et d'impôts (−28 Md€).
- *Niveau de vie* : les nouveaux retraités partent plus tôt avec une pension plus faible que leur salaire ; l'effet
  macroéconomique (salaires, emploi) touche tous les ménages actifs : −0,8 % de revenu disponible réel.
- *Dette* : +9 points en 2036.
- *Incertitude* : avec une transmission complète de l'âge légal à l'âge effectif, la dette augmenterait de 12,8 points ;
  avec 0,5, de 5 points.

**Économies (immigration, contribution à l'UE, État)** : −32 Md€ de dépenses en 2027, −67 Md€ en 2036 ; elles
réduisent la dette (−6,6 points) mais aussi la demande (PIB −1,2 % en 2027) et le revenu disponible (−1 %). La
réduction de prestations est répartie, faute de précision du programme, au prorata des prestations perçues [HYP] :
elle frappe les ménages modestes et les familles.

**TVA sur l'énergie** : baisse des prix de 0,5 %, coût de 24 Md€ de recettes en 2036, effet faible sur l'activité.

## Philippe

**Durée du travail à 37 heures** — telle que traduite (gain de productivité horaire, hausse du temps de travail sans
compensation intégrale) : PIB +1,4 % en 2036 mais emploi −380 000 et recettes −50 Md€ ; la dette augmente de
9 points. **Ce bloc est celui dont la traduction est la plus fragile** : l'effet d'une hausse de la durée légale sur
la durée effective et les salaires n'est pas estimé dans le modèle.

**Retraite à 65 ans (180 trimestres, progressive)** : +260 000 emplois, PIB +0,9 %, dette −2,9 points en 2036 ; la
génération qui atteint 62-64 ans pendant la montée en charge perd de 0,4 à 1 % de niveau de vie en 2031.

**Bascule impôts de production / cotisations** (−25 Md€ d'impôts de production, +25 Md€ de cotisations employeurs) :
renchérit le travail au profit du capital ; −366 000 emplois, PIB −1 %.

**Emploi public (−250 000)** : −22 Md€ de dépenses, −14 Md€ de recettes induites, −130 000 emplois nets.

## Interactions

Les effets ne s'additionnent pas mécaniquement : les hausses de prix du bloc salarial de Mélenchon augmentent
automatiquement les recettes et les dépenses indexées des autres blocs ; la baisse de population active du bloc
retraites réduit l'effet emploi des dépenses publiques. Sur la dette, la somme des blocs diffère du programme complet
de 0 à 3 points selon les programmes, par l'effet du dénominateur (PIB nominal) et des intérêts.

# Dette publique et niveau de vie
\label{ch:dette}

## Indicateurs

Le ratio dette/PIB ne suffit pas. Le rapport suit, pour chaque monde, la dette en euros et en points de PIB, sa
variation annuelle, le solde total et le solde primaire (hors intérêts), la charge d'intérêts rapportée au PIB et aux
recettes, et deux indicateurs par ménage proposés dans la note du projet sur le poids de la dette :

- **I1, coût réel de la dette par ménage** : intérêts versés moins l'érosion de la dette par l'inflation, en euros
  constants par ménage — ce que la dette coûte réellement chaque année ;
- **I2, effort de stabilisation par ménage** : ajustement annuel du solde primaire qui stabiliserait le ratio de
  dette, décomposé en **dette héritée** (effet « boule de neige » : écart entre taux d'intérêt et croissance) et
  **déficit primaire** de l'année.

{{TABLE:t07_dette_reference}}

*Référence. Euros constants de 2024 par ménage ordinaire (31 à 34 millions de ménages).*

**Dans la référence, la charge d'intérêts devient une contrainte significative vers 2028-2031.** Le taux apparent de
la dette dépasse la croissance nominale à partir de 2027 : la composante « dette héritée » d'I2, négative en 2026
(−590 €), devient positive en 2028 (+550 €) et atteint 3 050 € par ménage en 2036. Les intérêts passent de 4 % des
recettes publiques en 2024 à 8,7 % en 2031 et 11,3 % en 2036 : chaque euro de recette nouvelle est de plus en plus
absorbé par la charge de la dette.

![Dette, intérêts et effort de stabilisation par ménage : référence et programmes.\label{fig:dette}](figures/f09_dette_indicateurs.pdf){width=100%}

## Décomposition de la dynamique de dette

L'écart de ratio de dette entre un programme et la référence se décompose exactement en : solde primaire, charge
d'intérêts, effet de dénominateur (croissance du PIB nominal) et ajustements résiduels.

![Écart de dette cumulé 2027-2036 entre chaque programme et la référence, et ses contributions.\label{fig:decomp}](figures/f10_dette_decomposition.pdf){width=85%}

{{TABLE:t06_dette}}

*Écarts à la référence. I1 et I2 en euros constants de 2024 par ménage.*

- **Mélenchon** réduit la dette surtout par le **solde primaire** (excédent de prélèvements) et par la baisse des
  intérêts qui en résulte (−0,7 point de PIB en 2036) ; l'**effet de dénominateur** joue en sens inverse après 2032,
  quand la croissance réelle ralentit, mais l'inflation plus forte gonfle le PIB nominal. La dette nominale baisse
  aussi (−380 Md€ en 2036) : la baisse du ratio n'est pas un simple effet de prix.
- **Le Pen** : déficit primaire (moindres recettes liées à l'âge légal) puis intérêts (+0,3 point de PIB en 2036).
- **Philippe** : déficit primaire et, avant 2032, dénominateur (croissance nominale plus faible, prix en baisse
  relative) ; la reprise de la croissance réelle après 2032 réduit ensuite l'effet de dénominateur.

## Transmission au niveau de vie

**1. Le coût financier.** Il passe par la charge d'intérêts : +0,3 point de PIB pour Le Pen et Philippe en 2036, soit
environ 100 € (Le Pen) à 280 € (Philippe) de coût réel supplémentaire par ménage et par an en 2036 (I1). Dans la
lecture centrale, ce coût est **payé par davantage de dette**, pas par les ménages : il n'apparaît dans leur niveau de
vie que si l'État ajuste ses prélèvements ou ses dépenses.

**2. Le canal budgétaire : que coûterait le financement ?** Le modèle ne permet pas d'isoler un « effet de la
dette » sur le niveau de vie à partir d'une corrélation. Il permet en revanche de **construire un contrefactuel** :
le même programme, contraint de garder le déficit public de la référence, l'écart étant comblé soit par des dépenses
(moitié consommation publique, moitié prestations), soit par des impôts des ménages.

{{TABLE:t08_financement}}

- Pour **Le Pen**, financer le programme coûterait 1,9 à 2,4 points supplémentaires de revenu disponible réel et
  150 000 à 450 000 emplois en 2036, selon l'instrument.
- Pour **Philippe**, 0,9 à 1,8 point en 2036 (2,5 à 3,4 points en 2031) : le programme ne serait plus neutre pour le
  niveau de vie, mais négatif.
- Pour **Mélenchon**, la contrainte joue à l'envers : garder le déficit de la référence signifierait **dépenser
  l'excédent** dégagé, ce qui porterait le gain de revenu disponible réel de 2,4 % à 5-8 %.

**Cette mesure répond à la question « quelle part du niveau de vie est associée au financement ? »** : dans la lecture
centrale, aucune, par construction ; dans une lecture « déficit inchangé », le financement ferait plus que doubler la perte de revenu du programme Le Pen et rendrait nettement négatif celui du programme Philippe.

**3. Le canal macroéconomique.** Une dette plus élevée n'a, dans le modèle central, d'effet sur l'activité qu'à travers
les taux si la prime de risque souveraine réagit (variante « BCE et prime ») : l'effet est faible (au plus 1,3 point de dette en 2036, et la réaction de la banque centrale l'atténue plutôt qu'elle ne l'amplifie). Le modèle ne contient ni effet de confiance, ni éviction
de l'investissement privé par les taux au-delà de ce canal : **le canal macroéconomique de la dette est probablement
sous-estimé** dans les scénarios de dérive (référence à 154 % du PIB).

**Qui est exposé ?** Les ménages sont exposés selon l'instrument du financement : un ajustement par les prestations
pèse sur les déciles inférieurs et les familles ; un ajustement par les impôts des ménages, sur les déciles moyens et
supérieurs ; un ajustement par l'inflation (non modélisé comme instrument), sur les retraités et les détenteurs
d'épargne nominale. Les **générations futures** portent la composante « dette héritée » de l'effort : dans la
référence, elle passe de 550 € à 3 050 € par ménage entre 2028 et 2036.

**Quand une dette plus élevée peut-elle accompagner un meilleur niveau de vie ?** Quand elle finance de
l'investissement dont le rendement en croissance dépasse le coût d'intérêt (dans le modèle, l'investissement public
de 10 Md€ augmente le PIB de 0,25 % pour 3,6 points de dette en dix ans : le rendement budgétaire est insuffisant au
taux actuel), ou quand l'écart taux-croissance redevient négatif. Avec un taux apparent de 4,3 % contre une
croissance nominale de 2 % en 2036, la référence n'est pas dans ce cas.

\begin{encadre}{Variante démographique (exploratoire) : un solde migratoire réduit}
Aucun programme ne chiffre ses effets sur les flux migratoires. À titre d'illustration, le programme Le Pen a été
simulé avec un solde migratoire ramené à +70 000 par an dès 2028 (hypothèse basse de l'Insee), soit 632 000 habitants
de moins en 2036. Les ménages résidents présents dans les deux mondes ont un niveau de vie supérieur de 0,6 % (2031) à
1 % (2036) au programme central, mais la trajectoire macroéconomique de la variante n'est pas interprétable en l'état
(le PIB y est moins dégradé qu'au central alors que le chômage monte) : elle combine une lacune connue (absorption
partielle des chocs de population active) et une interaction non testée avec la règle d'âge. Ce calcul date de la
version antérieure aux carrières (V3-02).
\end{encadre}

# Combinaisons de mesures favorables au niveau de vie
\label{ch:combinaisons}

{{COMBINAISONS}}

# Conclusions

{{CONCLUSIONS}}

\appendix

# Paramètres principaux et statut

| Paramètre | Valeur centrale | Fourchette | Statut | Source |
|---|---|---|---|---|
| Pente de la courbe de salaire β | 0,018 | 0,018-0,044 | [CAL] | Mésange (2017) ; v1.2 |
| Fermeture de demande ρ | 0,10 | p5x : fermeture explicite | [CAL] | Mésange |
| Élasticité-prix des exportations | −0,59 | — | [EST] | données annuelles ouvertes |
| Élasticité des importations au prix | 0,35 | — | [CAL] | Mésange (2017) |
| Emploi maintenu par actif senior supplémentaire | 0,62 | 0,53-0,73 | [EST] | Rabaté et Rochut (2016), Dubois et Koubi (2017) |
| Transmission âge légal → âge effectif | 0,6 | 0,5-1,0 | [CAL] | COR (2026) |
| Propensions à consommer (D1 → D10) | 0,90 → 0,40 | plat / accentué | [CAL] | Insee Focus 338 ; littérature |
| Mortalité D1/D10 | ×2,6 (hommes), ×2,0 (femmes) | — | [L] | Blanpain (2018) |
| Persistance annuelle de l'emploi | 95 % | — | [CAL] | enquête Emploi |
| Taux de validation des années (hommes / femmes) | 1,00 / 0,95 | ±15 % | [CAL] | DREES (décote) |
| Décote / surcote par trimestre | 1,25 % | — | [OBS] | Code de la sécurité sociale |
| Part liquidant pour inaptitude ou invalidité (inactifs sans taux plein) | 70 % | — | [CAL] | DREES fiche 17 |
| Taux de remplacement moyen à la liquidation | 72 % | — | [CAL] | DREES |
| OAT 10 ans | 4,89 % | 3,82-5,9 % | [OBS]/[HYP] | Eurostat |

# Sensibilités

Chaque ligne modifie une hypothèse dans la référence **et** dans le programme ; le tableau donne l'effet du programme en 2036 sous cette hypothèse (modèle macroéconomique sans la boucle de consommation : la valeur centrale diffère donc légèrement des chapitres précédents).

\petit
\small
{{TABLE:t09_sensibilites}}
\finpetit

![Sensibilité de l'effet des programmes sur la dette en 2036 (écart à la valeur centrale).\label{fig:sensi}](figures/f11_sensibilites_dette.pdf){width=100%}

**Lecture.**

- **Hypothèses sans effet matériel** : comportements de consommation (PSI), anticipations, base de l'IS, inflation
  importée, taux d'intérêt (±0,5 point de dette).
- **Hypothèses qui changent l'ampleur** :
  - pente de la courbe de salaire (β = 0,044 : effet de Mélenchon sur la dette −23 au lieu de −18 points) ;
  - fermeture explicite (p5x : PIB de Mélenchon −0,1 % au lieu de −1,9 % ; dette de Philippe +12 au lieu de +7) ;
  - transmission de l'âge légal (Le Pen : +5 à +12,8 points de dette).
- **Productivité (±0,5 point par an)** : effet modeste sur les écarts (au plus 1,5 point de dette pour Mélenchon, 0,6 point pour Philippe), alors qu'elle change fortement le niveau de la référence. Une première version des calculs donnait des écarts de −11 à +26 points de dette pour Philippe : les traductions de Mélenchon et de Philippe fixent la série de productivité en niveau, ce qui effaçait le choc dans le monde « programme » mais pas dans la référence. Le choc est désormais appliqué après le programme dans les deux mondes (script v405) ; c'est ce résultat corrigé qui figure ici.
- **Hypothèse qui change le signe** : sans maintien des seniors en emploi (p5abs, le recul de l'âge de départ ne crée pas d'emploi), le programme Le Pen ne dégrade plus la dette (−4 points au lieu de +6,5) : ce résultat central dépend de l'hypothèse sur l'emploi des seniors, qui est estimée mais discutée.

# Propagation des blocs de mesures à un an (2027)

\petit
\small
{{TABLE:t11_blocs_2027}}
\finpetit

# Mesures isolées (criblage)

\petit
\small
{{TABLE:t12_mesures_isolees}}

*Lecture hybride du niveau de vie (ménages de 2024, effets macroéconomiques reportés), utilisée pour le seul criblage ;
non fiable pour les mesures de retraite. Prime d'activité : la hausse porte sur le montant forfaitaire, qui étend
fortement l'éligibilité (coût statique de 32 Md€ pour +50 %, 9 Md€ pour +15 %).*
\finpetit

# Validation des carrières

{{TABLE:t15_liquidants}}

*Nouveaux retraités de moins de 75 ans, monde de référence. Âges en années ; parts en fraction ; trimestres validés.*

# Sources

- DREES, *Les retraités et les retraites*, édition 2025 (fiches 2, 7, 15, 16, 17).
- Insee, *Projections de population 2026* ; recensement de la population 2022 (fichier détail individus) ;
  Blanpain N. (2018), « L'espérance de vie par niveau de vie », *Insee Première* n° 1687 ; *Insee Focus* n° 338.
- Eurostat, flux trimestriels sur le marché du travail (`lfsi_long_q`), comptes nationaux et financiers.
- DGFiP, IRCOM et déciles de l'impôt sur le revenu (revenus 2024).
- OpenFisca-France, version 177.
- DG Trésor, Insee, modèle Mésange (document de travail G2017/04).
- COR, documents de séance 2026 (effets de l'âge légal, trois modèles).
- Rabaté S., Rochut J. (2016), COR doc. 11 ; Dubois Y., Koubi M. (2017), *Insee Analyses* n° 30.
- FMI, *World Economic Outlook*, octobre 2026.
- Projet « Présidentielle » : documents 21, 33 à 37, registre des lacunes, corpus des programmes (document 25).
