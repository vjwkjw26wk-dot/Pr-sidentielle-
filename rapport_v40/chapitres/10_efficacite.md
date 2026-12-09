# Efficacité économique des mesures
\label{ch:efficacite}

## Quatre efficacités à ne pas confondre

Une mesure peut être évaluée selon quatre critères, qui ne coïncident pas :

1. **l'efficacité budgétaire** : ce qu'elle coûte réellement aux finances publiques une fois ses effets en retour pris
   en compte (recettes induites, dépenses évitées) ;
2. **l'efficacité sur le niveau de vie monétaire** : le gain de revenu disponible réel des ménages, médian et par
   décile, par euro de dette ;
3. **l'efficacité macroéconomique** : son effet sur le PIB et l'emploi par euro de dette ;
4. **les bénéfices non captés par le modèle** : qualité des services publics, capital humain et santé, effets de très
   long terme, externalités environnementales.

**Un effet monétaire faible ne fait pas d'une mesure une mesure inefficace.** Une dépense d'éducation ou de santé
améliore surtout le bien-être par les services rendus, qui n'entrent pas dans le revenu disponible. Elle peut améliorer
la productivité au-delà de l'horizon étudié. Le modèle ne mesure ni l'un ni l'autre.

## Les 26 mesures isolées

Chaque mesure, d'une taille de quelques milliards d'euros, est simulée seule dans le modèle macroéconomique (référence
R2, règle figée). Son effet sur le niveau de vie est lu en lecture hybride : ménages de 2024, effets
macroéconomiques reportés. **Depuis la v4.0, son coût en dette est publié en euros de 2024**, et non en points de PIB.
Le ratio en points de PIB avantageait les mesures inflationnistes, dont le PIB nominal plus élevé réduit
mécaniquement le ratio de dette [audit V7-02].

![Mesures isolées : gain de niveau de vie médian à dix ans et coût en dette, en euros de 2024 (lecture hybride). La prime d'activité à +50 % (223 Md€, +5,8 %) est hors du cadre.\label{fig:crible}](figures/f13_mesures_isolees.pdf){width=90%}

{{TABLE:t19_efficacite}}

*Coût en dette : dette supplémentaire cumulée en 2036, en Md€ de 2024. Pour les mesures de financement (coût
négatif), le ratio se lit comme la perte de niveau de vie médian par 100 Md€ de dette évitée. Lecture hybride du niveau
de vie, non fiable pour les mesures de retraite.*

## Ce qui est efficace, ce qui est incertain, ce qui coûte cher

**Efficace sur le niveau de vie monétaire, à coût maîtrisé.** Les transferts ciblés sur les actifs modestes et les
familles produisent le plus de niveau de vie médian par euro :

- prime d'activité, environ 2,2 % de niveau de vie médian pour 100 Md€ de dette ;
- allocations familiales, 1,8 % ;
- CSG sur les revenus d'activité, 1,3 %.

Ils vont à des ménages qui consomment, et la prime d'activité incite à l'emploi (+68 000 emplois pour +15 %). Le RSA
est le levier le plus efficace pour le premier décile (+6 % pour +20 %), mais pas pour la médiane.

**Efficace sur l'emploi.** Les allègements de cotisations patronales (+218 000 emplois pour 10 Md€) et la CSG sur
l'activité (+167 000) créent le plus d'emplois par euro. Pour un allègement non ciblé, l'effet est probablement
surestimé : environ 22 000 emplois par Md€, contre 5 000 à 8 000 dans les évaluations du CICE [audit V7-14]. Les
dépenses de services publics créent aussi des emplois, en partie publics (+85 000 pour 10 Md€).

**Effet monétaire faible, mais bénéfices non captés.** Éducation et santé (+0,2 % de niveau de vie médian), formation,
logements sociaux. Leur effet monétaire est faible parce que le modèle ne compte ni la valeur des services rendus, ni le
capital humain. **Le modèle ne permet pas de conclure à leur inefficacité.**

**Résultats contre-intuitifs : investissement public et R&D.** Ces deux mesures augmentent le PIB (+0,25 % et +0,13 %)
mais réduisent l'emploi (−48 000 et −40 000) et coûtent autant en dette que leur montant brut. Trois causes :

- *un artefact de mécanisme* : le gain de productivité qu'elles apportent réduit l'emploi à demande donnée, et le
  modèle réabsorbe lentement les gains d'offre (encadré) ;
- *une fuite en importations probablement excessive* : 53 % de l'investissement public supplémentaire est importé
  dans le modèle, contre 15 à 25 % pour les travaux publics ;
- *un horizon trop court* pour le rendement du capital public.

À absorption complète de l'offre, l'investissement public de 10 Md€ aurait un effet nul à légèrement positif sur
l'emploi et coûterait 70 à 80 Md€ de dette en 2036. **Ces deux résultats ne doivent pas être lus comme une preuve
d'inefficacité.** La v4.0 a corrigé le rendement de la R&D, qui impliquait 100 % de rendement brut par an.

**Coût élevé pour un effet faible.**

- La baisse des impôts de production (115 Md€ de dette en 2036 pour un effet quasi nul sur l'activité) n'a, dans le
  modèle, pas de canal d'investissement ni d'effet en cascade. Ce sont pourtant les arguments en sa faveur
  [CAE 2019] ; son inefficacité est donc en partie construite par le modèle.
- La baisse de la TVA (68 Md€ pour +0,18 %) et celle de la première tranche de l'IR (121 Md€ pour +0,9 %) sont coûteuses
  par point de niveau de vie, car elles bénéficient à toute la distribution.

**Financements.** Les droits de succession sont le financement le moins coûteux en niveau de vie : 76 Md€ de dette
évitée en 2036, sans effet sur le revenu disponible. C'est cependant une convention : les transmissions n'entrent pas
dans le revenu. Leur rendement, désormais net d'une érosion de 25 %, reste incertain (encadré du chapitre
\ref{ch:combinaisons}). Suivent :

- l'ISF, 0,2 % de niveau de vie médian par 100 Md€ ;
- l'IS, 0,16 % ;
- les économies de fonctionnement, 0,8 % ;
- la sous-indexation des pensions, 1,05 %, concentrée sur les retraités ;
- la TVA, 1,1 %, qui est le financement le plus coûteux pour le niveau de vie.

\begin{encadre}{Pourquoi le modèle réabsorbe mal les gains d'offre}
Le modèle détermine la production par la demande à court terme. Il la ramène vers son potentiel par une « fermeture »
lente (environ 10 \% de l'écart par an). Un gain de productivité ou d'heures de travail réduit donc l'emploi à demande
donnée, et la demande ne rattrape l'offre qu'en une dizaine d'années.

Cette propriété est raisonnable pour un choc de demande, mais pénalise toutes les mesures d'offre :
\begin{itemize}
\item investissement public ;
\item R\&D ;
\item 37 heures ;
\item baisse de l'immigration (population active moindre).
\end{itemize}
Pour ces mesures, le rapport publie l'effet sur la production et signale que l'effet sur l'emploi est une borne basse
[audit V7-07]. Une correction exigerait de revoir la fermeture du modèle et la dimension « heures », chantier
identifié pour la suite.
\end{encadre}
