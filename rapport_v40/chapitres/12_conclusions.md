# Conclusions
\label{ch:conclusions}

Ce chapitre répond aux questions posées au simulateur, sans classement d'ensemble. Les programmes poursuivent des
objectifs différents, et le « meilleur » dépend du poids donné au pouvoir d'achat immédiat, à l'emploi, à la
redistribution et à la dette. Chaque résultat est donné avec son indicateur, son horizon et sa configuration ; sauf
mention contraire, il s'agit de la lecture centrale (p5, règle budgétaire figée, moteur dynamique avec boucle).

## Réponses aux questions

**1. Quels programmes améliorent le pouvoir d'achat ?** [SIM]

- *Mélenchon* : le seul qui augmente nettement le niveau de vie réel moyen, de +2,3 % en 2031 et +2,1 % en 2036. Sa
  médiane gagne +4,2 %, le premier décile +4,6 % et le dernier décile perd 2,9 %.
- *Philippe* : proche de la neutralité (−0,2 % puis 0,0 %), avec deux tiers de légers gagnants.
- *Le Pen* : légère baisse (−0,6 % puis −0,8 %).

Le signe de ces effets tient dans toutes les variantes testées et dans les trois méthodes de calcul. L'ampleur du
gain de Mélenchon a été révisée de près de moitié par l'audit (v3.0 : +3,8 % en 2036). Elle repose aux deux tiers sur
des prix relatifs (chapitre \ref{ch:pouvoir}).

**2. Quels effets sur l'activité et l'emploi ?**

- *Mélenchon* : l'activité recule dès 2032 (PIB −2,8 % en 2036, −3,8 % en 2046).
- *Le Pen* : l'activité recule dès 2028 (−2,5 % en 2036, −3,1 % en 2046).
- *Philippe* : un coût à court terme (chômage +3,4 points), puis un PIB supérieur à la référence à dix et vingt ans
  (+0,9 % et +2,1 %).

L'ampleur de ces écarts dépend de la configuration du modèle, du simple au quintuple pour Mélenchon. Leur signe à
dix ans n'en dépend pas pour Mélenchon et Le Pen.

**3. Quels effets sur les finances publiques ?** Il faut distinguer trois questions.

- *Le ratio de dette.* Il baisse avec Mélenchon (−16 points en 2036) et monte avec Le Pen (+9,5) et Philippe (+11).
  Aucun programme ne stabilise la dette, et la référence elle-même dérive (164 % du PIB en 2036 sans effort).
- *Le solde budgétaire.* Mélenchon a un solde proche de la référence après 2033 : ses recettes nouvelles (+87 Md€
  ex ante en 2036) financent la plus grande partie de ses dépenses (+131 Md€), et les recettes induites par
  l'inflation font le reste. Sa baisse du ratio vient pour 70 % du PIB nominal. Le Pen et Philippe creusent le déficit
  d'environ 1 point de PIB par an.
- *La robustesse.* Aucun des trois écarts de dette n'est robuste :
  - Mélenchon : de −16 à −1 point selon le classement de l'investissement hors APU ;
  - Le Pen : de +9,5 à −1,6 point selon l'emploi des seniors ;
  - Philippe : à 40 % dû à une traduction des 37 heures que le modèle ne sait pas bien représenter.

**4. Que change la règle d'or D ?** (chapitre \ref{ch:regle})

- La règle est saturée dans tous les mondes, référence comprise. Elle exigerait un effort croissant (15 points de PIB
  en 2046) sans stabiliser la dette, parce que la référence combine des taux élevés et une croissance faible.
- Elle met au jour des incompatibilités différentes :
  - Mélenchon dépasse d'abord le plafond européen de dépenses ;
  - Le Pen et Philippe dépassent d'abord la règle d'or nette.
- Comme sa clause de récession protège davantage les programmes qui dégradent l'activité, les écarts « sous règle »
  sont moins informatifs que les écarts aux contraintes.

**5. Qui gagne, qui perd ?**

- *Mélenchon* redistribue fortement : déciles 1 à 7 gagnants, dernier décile perdant, pauvreté −2 points.
- *Le Pen* pèse sur l'ensemble de la distribution, un peu plus sur les ménages aisés en fin de période. Pour les
  ménages qui la perçoivent, la baisse des prestations touche d'abord les ménages étrangers et les familles.
- *Philippe* est presque uniforme.
- *Par génération* : les générations déjà retraitées perdent avec Mélenchon et Le Pen par l'inflation et le décalage
  d'indexation, et les générations qui atteignent l'âge de la retraite pendant le mandat sont les plus touchées par
  les réformes d'âge (chapitre \ref{ch:niveau}).

**6. Quelles mesures déterminent les résultats ?** (chapitre \ref{ch:blocs})

- *Mélenchon* :
  - les hausses du SMIC et du point d'indice portent le gain de pouvoir d'achat et l'inflation ;
  - la fiscalité du patrimoine et des hauts revenus porte les recettes ;
  - la retraite à 62 ans et le coût du travail portent la baisse d'activité.
- *Le Pen* : la retraite à 62 ans fait l'essentiel des pertes d'emploi et de la hausse de la dette.
- *Philippe* : les 37 heures (dette, emploi) et la bascule impôts de production / cotisations (emploi) pèsent, tandis
  que la retraite à 65 ans améliore à la fois l'emploi et la dette.

**7. Quelles mesures sont efficaces ?** (chapitre \ref{ch:efficacite})

- *Efficaces pour le niveau de vie médian par euro de dette* : prime d'activité, allocations familiales, CSG sur
  l'activité.
- *Coûteuses pour un effet faible* : baisses de TVA et de la première tranche de l'IR, qui bénéficient à toute la
  distribution, et baisse des impôts de production.
- *Hors de portée du modèle pour leurs bénéfices principaux* : éducation, santé, investissement public et R&D.

**8. Quelles combinaisons ?** (chapitre \ref{ch:combinaisons}) {{COMBI_CONCLUSION}}

## Ce que l'audit a établi

- **Le modèle produisait des résultats biaisés sur quatre points**, désormais corrigés :
  - un double compte du point d'indice, qui surestimait le pouvoir d'achat de Mélenchon ;
  - un « coût de l'immigration » compté sans ses conséquences démographiques, qui flattait la dette de Le Pen ;
  - des 37 heures traduites en baisse de dépense publique et en hausse de productivité, au profit de la dette de
    Philippe ;
  - un traitement des impôts sur les produits qui surestimait les recettes induites par la consommation.
- **Aucun double comptage** de recettes, de cotisations ou de transferts ne subsiste dans les programmes après
  correction (chapitre \ref{ch:dette}).
- **Les résultats contre-intuitifs** sur l'investissement public et la R&D viennent pour partie d'une limite de
  mécanisme : l'absorption lente des chocs d'offre. Ce ne sont pas des erreurs de code ; ils sont publiés comme tels.

## Limites principales

1. **Le modèle ne prévoit pas mieux la croissance de long terme qu'un prolongement naïf.** Les écarts à dix et vingt
   ans reposent sur des mécanismes calibrés, non validés.
2. **Les taux d'intérêt sont exogènes.** Une prime de risque non linéaire ou une réaction des taux à l'inflation
   française changerait les écarts de dette (de −16 à −10 points pour Mélenchon avec la borne de Fisher).
3. **La durée du travail, le patrimoine individuel, les comportements d'évitement fiscal et les effets de confiance**
   ne sont pas modélisés, ou le sont de façon fruste.
4. **La traduction des programmes** comporte une part d'interprétation, documentée mesure par mesure (chapitre
   \ref{ch:traduction}).
5. **Le niveau de vie monétaire n'est pas le bien-être** : ni les services publics, ni le temps libre, ni la santé n'y
   figurent.

## Suite

L'interface publique de simulation pourra s'appuyer sur la version 4.0 du modèle. Trois améliorations restent
prioritaires avant elle :

- des taux d'intérêt endogènes (prime de risque, réaction à l'inflation) ;
- une représentation de la durée du travail ;
- l'absorption des chocs d'offre, c'est-à-dire la fermeture de long terme.
