# Le modèle : architecture, équations, données et validation {#sec:modele}

Ce chapitre présente le modèle de la façon la plus directe possible : ce qu'il contient, comment une année est
calculée, quelles équations comptent le plus pour les résultats, d'où viennent les données et les paramètres, et ce
que l'on sait de sa fiabilité. Les équations complètes sont en annexe \ref{sec:equations}, les paramètres en annexe
\ref{sec:annexe-a}.

## Vue d'ensemble

Le modèle est un **modèle macroéconométrique annuel** de l'économie française, du type de ceux qu'utilisent l'Insee
et la DG Trésor (Mésange), la Banque de France (FR-BDF) ou l'OFCE (e-mod.fr), mais plus petit et entièrement fondé sur
des données ouvertes. Il combine quatre éléments :

- un **cœur macroéconomique** à la keynésienne à court terme (la production suit la demande) et néoclassique à long
  terme (la demande rejoint un PIB potentiel déterminé par le capital, la population active et la productivité) ;
- une **structure productive** en 64 produits et 25 branches marchandes reliées par un tableau entrées-sorties : une
  demande de construction ne mobilise pas les mêmes branches ni les mêmes importations qu'une demande de services ;
- une **microsimulation des ménages** (OpenFisca-France, recensement 2022) pour l'impôt sur le revenu et les
  prestations, qui donne la répartition par décile des mesures socio-fiscales ;
- des **modules démographiques et de retraites** (projections de l'Insee 2026, âge de départ, durée d'assurance) qui
  déterminent la population active et la masse des pensions.

```{=latex}
\begin{figure}[H]
\centering
\begin{tikzpicture}[node distance=0.5cm and 0.5cm, every node/.style={font=\footnotesize\sffamily},
  b/.style={draw=bleu, rounded corners=2pt, align=center, minimum height=0.9cm, fill=bleuclair, text width=3.1cm},
  c/.style={draw=bleu, rounded corners=2pt, align=center, minimum height=1.3cm, fill=bleu!18, text width=4.4cm, font=\footnotesize\sffamily\bfseries},
  e/.style={draw=gris, rounded corners=2pt, align=center, minimum height=0.9cm, fill=grisclair, text width=3.1cm},
  f/.style={-{Stealth[length=2mm]}, thick, draw=gris}]
\node[c] (coeur) {Cœur macroéconomique (M8)\\[-1pt]\mdseries demande, production, prix, salaires, emploi, revenus};
\node[b, above left=0.7cm and -0.6cm of coeur] (demo) {Démographie et retraites\\(M1, M9)\\population active, pensions};
\node[b, above right=0.7cm and -0.6cm of coeur] (micro) {Ménages\\(M4, M10, M14, M15)\\impôts, prestations, déciles};
\node[b, left=0.6cm of coeur] (prod) {Structure productive\\(M5, M18, M21)\\branches, prix, sociétés};
\node[b, right=0.6cm of coeur] (apu) {Finances publiques\\(M8, M17)\\recettes, dépenses, dette};
\node[e, below left=0.8cm and -0.6cm of coeur] (euro) {Monnaie et Europe\\(M11, M24, M26)\\BCE, taux, prime, règles UE};
\node[e, below right=0.8cm and -0.6cm of coeur] (reg) {Régimes et programmes\\(M23, M25, M27)\\règle budgétaire, mesures};
\draw[f] (demo) -- (coeur); \draw[f] (micro) -- (coeur); \draw[f, <->] (prod) -- (coeur); \draw[f, <->] (apu) -- (coeur);
\draw[f] (euro) -- (coeur); \draw[f] (reg) -- (coeur);
\draw[f, dashed] (apu.south) |- ++(0,-0.35) -| (reg.north east);
\end{tikzpicture}
\caption{Architecture du modèle. Le cœur annuel (M8) résout simultanément la demande, la production, les prix et
l'emploi ; les modules périphériques lui fournissent la population active et les pensions, les montants des mesures
socio-fiscales, la structure par branche, les taux d'intérêt et les règles de politique économique.}
\end{figure}
```

## Une simulation : environnement, régime, programme

Toute simulation combine trois objets. L'**environnement** contient les équations, leurs paramètres et une
trajectoire de référence calibrée de 2022 à 2047. Le **régime** décrit les règles de politique économique (règle
budgétaire, politique monétaire, paramètres fragiles). Le **programme** est la liste des mesures d'un candidat,
datées. L'effet d'un programme est la différence entre deux simulations qui ne diffèrent que par lui :

$$\text{Effet}(P \mid E, R) = Y(E, R, P) - Y(E, R, \varnothing).$$

Chaque année, le modèle cherche par itérations (point fixe) les valeurs de la production, des prix, des salaires et
de l'emploi qui satisfont simultanément toutes les équations, puis calcule le PIB potentiel, les comptes publics
(recettes, dépenses, charge d'intérêts par cohortes de titres, solde, dette) et le compte des sociétés.

## Les équations qui comptent le plus

Toutes les équations ne pèsent pas autant dans les résultats. Six blocs les déterminent pour l'essentiel.

**1. La consommation** suit le revenu disponible réel avec un ajustement progressif (modèle à correction d'erreur,
estimé sur 1997-2019) :

$$\Delta \ln C_t = 0{,}85\,\Delta \ln RDB^{r}_t - 0{,}22\,\big(\ln C_{t-1} - \ln RDB^{r}_{t-1} - \mu\big) + \dots$$

Le premier coefficient (élasticité de court terme, bien estimé) fait l'essentiel du multiplicateur des mesures sur
les ménages ; la force de rappel (−0,22) est imprécise (intervalle de −0,64 à +0,20), ce qui rend incertaine la
dynamique du taux d'épargne à moyen terme.

**2. L'investissement des entreprises** répond à la demande (« accélérateur », 1,9), au coût d'usage du capital
(élasticité de long terme −0,18) et à l'autofinancement.

**3. L'emploi** suit la production et le coût du travail avec un délai ; **les salaires** suivent les prix passés, la
productivité et la tension sur le marché du travail (courbe de Phillips) ; **les prix** de valeur ajoutée suivent les
coûts unitaires (frontière des prix des facteurs, configuration P4).

**4. Le commerce extérieur** : les importations suivent la demande intérieure (contenu en importations par produit,
tableau entrées-sorties) et la compétitivité-prix ; les exportations suivent la demande mondiale et les prix relatifs.

**5. La fermeture d'offre** ramène la production vers le potentiel ($\rho = 0{,}2$, anticipation $\theta = 0{,}75$ ;
chapitre \ref{sec:mecanismes}).

**6. Les finances publiques** : recettes proportionnelles à leurs assiettes (consommation pour la TVA, masse salariale
pour les cotisations, revenus des ménages et résultat des sociétés pour les impôts directs), dépenses par nature,
charge d'intérêts calculée titre par titre (cohortes d'émission, durée de vie moyenne de 7 ans, taux court pour les
titres de court terme), dette = dette passée − solde.

::: {.lecture titre="d'où viennent les paramètres"}
Chaque paramètre porte un statut : **[E]** estimé sur données françaises ; **[L]** repris de la littérature ;
**[C]** calibré pour reproduire un fait observé ; **[H]** hypothèse du projet ; **[D]** donnée ou droit positif.
Le registre complet (annexe \ref{sec:annexe-a}) donne pour chacun la valeur, la plage plausible, la source et les
résultats qu'il influence. Les paramètres [H] sont tous testés en variante.
:::

## La trajectoire de référence

La référence « à politique inchangée » est le point de comparaison commun. Elle est recalée sur les comptes observés
2023-2025, calée sur les prévisions du FMI d'octobre 2026 jusqu'en 2031 (croissance, chômage, inflation), puis sur les
hypothèses de long terme du Conseil d'orientation des retraites (productivité par tête +0,7 % par an, chômage vers
7 %). La consommation publique et les prestations hors pensions évoluent comme le PIB potentiel ; les pensions suivent
la législation actuelle et la démographie ; l'OAT à dix ans reste à son dernier niveau observé (4,89 %, octobre 2026).
La règle budgétaire R2 ajoute un effort de consolidation progressif plafonné à 0,5 point de PIB par an.

!!FIG:ref_trajectoire|La trajectoire de référence se dégrade continûment : avec l'OAT maintenue à 4,89 %, la dette dépasse 220 % du PIB en 2046 malgré la règle budgétaire ; avec une OAT qui reflue, la dérive est plus lente mais reste forte.|Trajectoire de référence (politique inchangée, règle R2) selon l'hypothèse de taux. Zone grisée : années observées. Source : modèle, campagne phase8.!!

!!TEXTE_REFERENCE!!

## Données

Toutes les données sont **ouvertes**, sans accès sécurisé ni convention : comptes nationaux annuels de l'Insee
(base 2020, publiés en mai 2026), comptes des secteurs institutionnels et tableaux entrées-sorties (Eurostat), comptes
des administrations publiques, projections démographiques de l'Insee 2026, recensement 2022 (fichier détail),
tableaux fiscaux de la DGFiP, taux d'intérêt (Eurostat, BCE), prévisions du FMI (Perspectives de l'économie mondiale),
statistiques des retraites (DREES, CNAV). Chaque fichier est enregistré avec son adresse et son empreinte SHA-256 ;
leur re-téléchargement est automatique. La liste complète figure en annexe \ref{sec:donnees}.

## Ce que l'on sait de la fiabilité du modèle

La validation d'un modèle macroéconomique se fait à plusieurs niveaux, qu'il ne faut pas confondre.

| Niveau | Question posée | Résultat |
|---|---|---|
| 1. Cohérence comptable | Les identités (emplois = ressources, dette = dette passée − solde, comptes des secteurs) sont-elles respectées ? | oui, à la précision numérique |
| 2. Tests logiciels | Le code fait-il ce qu'il est censé faire ? Les versions antérieures sont-elles reproduites ? | oui (environ 190 tests et contrôles, dont 9 nouveaux en version 1.1 et 11 en version 1.2) |
| 3. Validation empirique | Simulé sur le passé avec les exogènes observées, le modèle reproduit-il l'économie observée ? | correct pour la croissance, médiocre pour les prix (2022-2024) et l'investissement des sociétés |
| 4. Capacité prédictive | Utilisé comme à l'époque, prévoit-il mieux que des références ? | mieux que le FMI sur la croissance (erreur absolue moyenne 0,39 point à un an contre 0,59), moins bien sur l'inflation (0,72 contre 0,43) |
| 5. Choc identifié | Reproduit-il l'effet mesuré d'une politique passée ? | CICE : 71 000 à 86 000 emplois contre environ 100 000 à 160 000 dans les évaluations : bon ordre de grandeur, plutôt en dessous |

**Erreurs de rétrosimulation par variable** (configuration P4, écart simulé − observé en dernière année, exogènes
observées) :

!!TAB_BACKTEST!!

::: {.attention titre="ce que prouvent les tests"}
Le nombre de tests ne prouve pas la validité économique. Les tests garantissent la cohérence comptable et l'absence
de régression ; ils ne disent rien de la justesse des multiplicateurs, des élasticités ou de la vitesse de retour au
potentiel. Seules les rétrosimulations, les prévisions ex ante et les chocs identifiés confrontent le modèle à la
réalité, et leurs résultats sont mitigés : bons sur la croissance, moins bons sur les prix, l'investissement et la
dette à cinq ans (biais de +10,6 points de dette à cinq ans en prévision ex ante, parce que la convention de
politique inchangée ignore les corrections que les gouvernements finissent toujours par faire).
:::

**Variables pour lesquelles le modèle est peu fiable ou insuffisamment documenté :** niveau de l'investissement des
sociétés (erreur de +11 % en 2024 en simulation hors échantillon de l'équation) ; prix lors de chocs inflationnistes
importants ; chômage lors de grands chocs d'offre de travail (population active en partie exogène, ajustement lent
de l'emploi) ; prime de risque souveraine (aucune équation ne prévoit une crise de confiance) ; productivité à long
terme (exogène, sauf canaux spécifiques) ; distribution des revenus au-delà de l'effet statique (pas de
microsimulation dynamique).
