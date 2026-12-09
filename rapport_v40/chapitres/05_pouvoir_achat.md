# Pouvoir d'achat et inflation : vérification approfondie (programme Mélenchon)
\label{ch:pouvoir}

Le programme Mélenchon augmente le niveau de vie réel tout en réduisant l'activité et l'emploi à dix ans. Ce résultat
est contre-intuitif. Ce chapitre vérifie qu'il ne repose ni sur une erreur de mesure (déflation partielle, double
compte), ni sur une hypothèse cachée. Il le décompose ensuite, et en mesure l'incertitude.

## Ce qui a été vérifié

**1. Le niveau de vie publié est bien réel.** Dans chaque monde, le revenu disponible de chaque ménage est divisé par
l'indice des prix à la consommation **de ce monde**. Le contrôle euro par euro ne montre aucune déflation partielle :
l'écart maximal est de 0 €. Les barèmes de l'impôt et des prestations sont indexés sur les prix de chaque monde
(législation « à politique inchangée »). Une hausse des prix ne crée donc pas de gain fiscal artificiel, en dehors de la
progressivité à froid réelle (salaires réels plus élevés).

**2. Les salaires, les pensions et les transferts sont exprimés en réel.**

- Les salaires de la microsimulation suivent la masse salariale par salarié du modèle macroéconomique. Depuis la v4.0,
  il s'agit de la masse totale, marchande et publique (correction du double compte du point d'indice).
- Les pensions liquidées sont revalorisées sur les prix de l'année précédente.
- Les transferts sans équivalent dans OpenFisca sont indexés sur le PIB nominal du monde.

**3. Un niveau de vie en hausse avec un PIB en baisse est comptablement cohérent.** Le revenu disponible réel macro se
décompose exactement en trois termes :

- le volume du PIB ;
- la part du revenu des ménages dans le PIB nominal ;
- l'écart entre le déflateur du PIB et les prix à la consommation.

Les mesures déplacent du revenu des entreprises et des hauts patrimoines vers les ménages (deuxième terme). Le prix de la
valeur ajoutée produite en France monte plus vite que celui du panier de consommation (troisième terme). Ce dernier
terme rassemble les importations, aux prix mondiaux exogènes, et les loyers, indexés sur les prix passés.

**4. Indice de prix unique.** Tous les ménages subissent la même inflation. L'écart entre les paniers de consommation
des déciles est faible dans ce scénario : les prix relatifs qui bougent le plus sont ceux des services intensifs en
travail, consommés par tous. Il est estimé à ±0,1 point aux extrémités de la distribution [E, audit V7-PA-07].

## La chaîne : revenus nominaux → prix → revenu réel → niveau de vie

{{PA_CHAINE}}

## Effets directs, indirects et de bouclage

{{PA_EFFETS}}

## Plausibilité et incertitude

{{PA_PLAUSIBILITE}}
