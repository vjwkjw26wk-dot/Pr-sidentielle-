# Combinaisons de mesures favorables au niveau de vie
\label{ch:combinaisons}

## Question et méthode

**Question.** Quelles combinaisons de mesures, simulées dans le même cadre que les programmes, améliorent le plus le
niveau de vie réel à cinq ou à dix ans, **sans dégrader la dette publique ni acheter le résultat par une dépense non
financée** ?

\begin{encadre}{Méthode}
\textbf{1. Ensemble candidat} : 26 mesures élémentaires (dépenses, transferts, fiscalité des ménages, coût du travail,
fiscalité des entreprises, financements), chacune de quelques milliards d'euros.
\textbf{2. Effets isolés} : chaque mesure est simulée seule (chapitre \ref{ch:efficacite}).
\textbf{3. Construction} : les mesures au meilleur rapport « gain de niveau de vie médian / coût en dette » sont
retenues, puis complétées par les financements au plus faible coût en niveau de vie. Trois objectifs donnent trois
combinaisons, plus une variante sans droits de succession.
\textbf{4. Simulation complète} : chaque combinaison est simulée d'un bloc (interactions comprises) dans le moteur
dynamique avec boucle de consommation.
\textbf{5. Robustesse} : configurations du modèle, productivité, taux, puis hypothèses de l'audit (érosion des droits de
succession, additionnalité des logements sociaux).
\end{encadre}

La composition des combinaisons est celle de la v3.0 : **elle n'a pas été réoptimisée après les corrections**, pour que
l'effet des corrections soit lisible. Les critères et contraintes ont été fixés avant simulation.

| Combinaison | Objectif principal | Contrainte de dette (2036) |
|---|---|---|
| C1 « rapide » | niveau de vie médian réel en 2031 | écart ≤ +1 point de PIB |
| C2 « durable » | niveau de vie médian réel et emploi en 2036 | écart ≤ +1 point de PIB |
| C3 « équilibrée » | médiane et premier tiers de la distribution, aux deux horizons | écart ≤ 0 |
| C3b | comme C3, **sans droits de succession** | écart ≤ 0 |

| | Mesures favorables | Financement |
|---|---|---|
| C1 | prime d'activité +15 %, RSA +10 %, allocations familiales +20 %, 1re tranche de l'IR −1 point, CSG activité −0,5 point | successions +50 %, ISF 0,5 % |
| C2 | éducation +8 Md€, formation +3 Md€, 50 000 logements sociaux, investissement public +5 Md€, cotisations patronales −8 Md€, prime d'activité +10 % | successions +50 %, ISF 0,5 %, fonctionnement −6 Md€ |
| C3 | prime d'activité +10 %, RSA +10 %, éducation +5 Md€, 30 000 logements sociaux, formation +3 Md€, CSG activité −0,5 point, 1re tranche de l'IR −1 point | successions +60 %, ISF 0,5 %, fonctionnement −4 Md€ |
| C3b | comme C3 | IS 25,8 → 28,8 %, fonctionnement −8 Md€, TVA +0,5 point |

Ce ne sont pas des propositions : ce sont des **tests** de ce que le modèle juge efficace.

## Vérification de l'audit

L'audit (V3 de la mission) a vérifié quatre points.

1. **Additivité.** La somme des effets isolés est proche de l'effet combiné : PIB 2036 C1 0,31 contre 0,40 %, C2 0,62
   contre 0,62 %, C3 0,38 contre 0,42 %. Il n'y a pas d'interaction cachée.
2. **Robustesse publiée en v3.0.** Les variantes de productivité étaient fausses dans le fichier brut ; le rapport v3.0
   utilisait la version corrigée. La cause, la transmission de la productivité en valeur, est corrigée (V7-13).
3. **Contraintes de dette.** En v3.0, elles n'étaient testées que contre des hypothèses qui comptent peu. Les trois
   hypothèses qui comptent (impôts sur les produits, érosion des droits de succession, additionnalité des logements
   sociaux) sont désormais corrigées dans le modèle ou testées.
4. **Lecture de C2.** Le libellé « capital humain » n'était pas étayé : l'éducation y est compensée par les économies de
   fonctionnement, et ses effets viennent surtout des cotisations, de l'investissement et des logements sociaux.

\begin{hypothese}{Droits de succession : rendement, anticipation, évitement}
Les transmissions de patrimoine ne font pas partie du revenu disponible, au sens de l'Insee comme des comptes
nationaux. Une hausse des droits réduit la dette sans baisser le niveau de vie mesuré : son coût porte sur le
patrimoine des héritiers.

Le modèle n'a pas de patrimoine individuel. Depuis la v4.0, il représente les comportements de façon agrégée :
\begin{itemize}
\item \textbf{érosion} de la base de 25 \% en central (10 \% pour une réforme d'assiette, 40 \% pour une hausse
concentrée sur les gros patrimoines) : optimisation par l'assurance vie, le démembrement et le pacte Dutreil
(Goupille-Lebret et Infante 2018), élasticité des patrimoines transmis (Kopczuk et Slemrod 2001) ;
\item \textbf{anticipation} : montée en charge sur deux ans, les donations avancées réduisant le rendement des
premières années.
\end{itemize}
Une hausse de +50 \% du rendement par les seuls taux impliquerait des taux marginaux de 60 à 67 \% sur les grosses
successions, hors du champ des élasticités observées. Le rendement reste donc l'hypothèse la plus incertaine des
combinaisons C1 à C3. La combinaison C3b montre ce que donnent les mêmes mesures sans ce financement.
\end{hypothesis}

## Résultats

\petit
{{TABLE:t13_combinaisons}}
\finpetit

*Lecture dynamique (moteur M32-M35, boucle de consommation), version 4.0. Écarts à la référence. Déciles de niveau de
vie de 2024.*

![Programmes et combinaisons : niveau de vie médian et dette en 2036 ; profil par décile des combinaisons.\label{fig:combi}](figures/f14_combinaisons.pdf){width=100%}

{{COMBI_RESULTATS}}

## Robustesse

\petit
{{TABLE:t14_combinaisons_robustesse}}
\finpetit

*Modèle macroéconomique sans la boucle de consommation. RDB réel : revenu disponible réel des ménages (comptes
nationaux), en % ; dette en points de PIB.*

{{COMBI_ROBUSTESSE}}

## Mesures qui contribuent, mesures qui dégradent

- **Contribuent au niveau de vie médian à faible coût budgétaire** : la prime d'activité (premier levier de toutes les
  combinaisons), la CSG sur les revenus d'activité, le RSA et les allocations familiales pour le premier décile.
- **Contribuent à l'emploi** : la prime d'activité, les dépenses d'éducation et de formation, les allègements de
  cotisations. L'effet de ces derniers est probablement surestimé (chapitre \ref{ch:efficacite}).
- **Dégradent le niveau de vie ou l'emploi** :
  - la hausse de la TVA ;
  - la sous-indexation des pensions ;
  - un SMIC fortement relevé ;
  - les économies de fonctionnement au-delà de quelques milliards, qui réduisent l'emploi public.
- **Pèsent sur la dette sans bénéfice visible dans le niveau de vie à dix ans** : l'investissement public et l'aide à
  la R&D. Ce résultat tient en partie à la façon dont le modèle absorbe les chocs d'offre ; il ne prouve pas leur
  inefficacité.

## Ce que ces combinaisons ne sont pas

- **Elles ne sont pas optimales au sens mathématique** : l'espace des combinaisons n'a pas été exploré de façon
  exhaustive, et chaque simulation dynamique prend une demi-heure. Elles montrent quels **types** de leviers le modèle
  juge efficaces et quels arbitrages ils imposent.
- **Elles ne remplacent pas les programmes** : elles ignorent leurs autres objectifs (souveraineté, écologie,
  sécurité, services publics) et ne les comparent que sur le niveau de vie monétaire.
