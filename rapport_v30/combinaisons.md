## Question et méthode

**Question.** Quelles combinaisons de mesures, simulées dans le même cadre que les programmes, améliorent le plus le
niveau de vie réel, à cinq ou à dix ans, **sans dégrader la dette publique ni acheter le résultat par une dépense non
financée** ?

\begin{encadre}{Méthode en six étapes}
\textbf{1. Ensemble candidat} : 26 mesures élémentaires (dépenses, transferts, fiscalité des ménages, coût du travail,
fiscalité des entreprises, financements), chacune à une échelle de quelques milliards d'euros.
\textbf{2. Effets isolés} : chaque mesure est simulée seule dans le modèle macroéconomique (PIB, emploi, dette) et sur
les ménages en lecture hybride (niveau de vie médian, par décile, gagnants) — annexe D.
\textbf{3. Construction} : on retient les mesures au meilleur rapport « gain de niveau de vie médian / coût en dette »,
puis on leur adjoint des financements au plus faible coût en niveau de vie ; trois objectifs distincts donnent trois
combinaisons.
\textbf{4. Simulation complète} : chaque combinaison est simulée ensemble (interactions comprises) dans le moteur
dynamique avec boucle de consommation, à 5 et 10 ans.
\textbf{5. Robustesse} : configurations p5\_beta044 et p5x, productivité ±0,5 point, taux longs hauts.
\textbf{6. Comparaison} aux programmes et entre combinaisons ; liste des mesures qui contribuent et qui dégradent.
\end{encadre}

**Critères et contraintes, fixés avant simulation.**

| Combinaison | Objectif principal | Critères secondaires | Contrainte de dette (2036) |
|---|---|---|---|
| C1 « rapide » | niveau de vie médian réel en 2031 | premier tiers de la distribution, gagnants | écart ≤ +1 point de PIB |
| C2 « durable » | niveau de vie médian réel et emploi en 2036 | PIB, investissement | écart ≤ +1 point de PIB |
| C3 « équilibrée » | médian et premier tiers, aux deux horizons | gagnants, générations | écart ≤ 0 |
| C3b | comme C3, **sans droits de succession** | — | écart ≤ 0 |

Les mesures sont dimensionnées pour rester dans des ordres de grandeur ordinaires (quelques dixièmes de point de PIB
chacune), sans dépense nette non financée. Ce ne sont pas des propositions : ce sont des **tests** de ce que le modèle
juge efficace.

## Ce que dit le criblage des mesures isolées

![Mesures isolées : gain de niveau de vie médian à dix ans et coût en dette (lecture hybride).\label{fig:crible}](figures/f13_mesures_isolees.pdf){width=88%}

- **Les plus efficaces pour le niveau de vie médian** par point de dette : la **prime d'activité** (+0,8 % de niveau
  de vie médian pour 0,4 point de dette avec une hausse de 15 % du montant forfaitaire ; +68 000 emplois par l'incitation
  à l'activité), la **CSG sur les revenus d'activité** (−1 point : +0,8 % pour 2,7 points de dette) et la **première
  tranche de l'impôt sur le revenu** (8 % au lieu de 11 % : +0,9 % pour 3 points). Ces mesures augmentent directement le
  revenu des actifs modestes et moyens, qui consomment davantage.
- **Les dépenses de services** (éducation, santé, formation) créent des emplois (+78 000 pour 10 Md€) pour un faible coût
  net en dette (0,4 point), mais leur effet sur le **revenu disponible** est faible : leur bénéfice, en services rendus,
  n'est pas compté dans le niveau de vie monétaire. **Le critère retenu les désavantage par construction.**
- **L'investissement public et l'aide à la R&D** augmentent le PIB mais coûtent 3,6 à 3,8 points de dette à dix ans
  pour un effet nul sur le niveau de vie médian : leur rendement n'apparaît pas à l'horizon étudié dans le modèle.
- **Les allègements de cotisations patronales** créent des emplois (+148 000 pour 10 Md€) sans hausse du niveau de vie
  médian (l'effet passe par les marges et les prix) ; la baisse des **impôts de production** n'a d'effet mesurable que
  sur la dette.
- **Les financements les moins coûteux en niveau de vie** : droits de succession (−3,1 points de dette pour +50 %,
  sans effet sur le niveau de vie *par convention* — voir l'encadré), impôt sur la fortune (−0,6 point), économies de
  fonctionnement (−0,4 point, −0,25 % de niveau de vie médian), IS (−2,2 points, −0,13 %). **Les plus coûteux** : la TVA
  (+1 point : −0,36 %) et la sous-indexation des pensions (−0,1 % en moyenne, mais concentrée sur les retraités).
- **SMIC +5 %** : +0,4 % de niveau de vie médian, mais −110 000 emplois et −0,35 % de PIB.

\begin{hypothese}{Droits de succession : un financement « gratuit » par convention}
Les transmissions de patrimoine ne font pas partie du revenu disponible (définition de l'Insee et des comptes
nationaux). Une hausse des droits de succession réduit la dette sans baisser le niveau de vie mesuré : son coût
porte sur le patrimoine des héritiers, pas sur leur revenu. Le modèle n'a pas de patrimoine individuel ; il ne
représente ni l'optimisation des donations, ni l'expatriation, ni la baisse de l'épargne qu'une telle hausse peut
provoquer. Le rendement retenu, proportionnel au produit actuel, est donc probablement un majorant. La combinaison C3b
montre ce que donnent les mêmes mesures sans ce financement.
\end{hypothese}

## Les combinaisons et leurs résultats

| | C1 « rapide » | C2 « durable » | C3 « équilibrée » | C3b (sans successions) |
|---|---|---|---|---|
| Mesures favorables | prime d'activité +15 %, RSA +10 %, allocations familiales +20 %, 1re tranche de l'IR −1 pt, CSG activité −0,5 pt | éducation +8 Md€, formation +3 Md€, 50 000 logements sociaux, investissement public +5 Md€, cotisations patronales −8 Md€, prime d'activité +10 % | prime d'activité +10 %, RSA +10 %, éducation +5 Md€, 30 000 logements sociaux, formation +3 Md€, CSG activité −0,5 pt, 1re tranche de l'IR −1 pt | comme C3 |
| Financement | successions +50 %, ISF 0,5 % | successions +50 %, ISF 0,5 %, fonctionnement −6 Md€ | successions +60 %, ISF 0,5 %, fonctionnement −4 Md€ | IS 25,8 → 28,8 %, fonctionnement −8 Md€, TVA +0,5 pt |

{{TABLE:t13_combinaisons}}

*Lecture dynamique (moteur M32-M35, boucle de consommation). Écarts à la référence. Déciles de niveau de vie de 2024.*

![Programmes et combinaisons : niveau de vie médian et dette en 2036 ; profil par décile des combinaisons.\label{fig:combi}](figures/f14_combinaisons.pdf){width=100%}

**C1 « rapide »** obtient le gain le plus élevé : niveau de vie médian +2,2 % en 2031 et +2,6 % en 2036, 77 à 80 %
de gagnants et 2 à 3 % de perdants, un gain décroissant du premier décile (+3 à +3,5 %) au dernier (+0,5 %), une
pauvreté en baisse de 1,4 à 1,6 point, toutes les générations gagnantes, +130 000 emplois et une dette légèrement
inférieure à la référence (−0,3 point). Le mécanisme est simple : un supplément de revenu ciblé sur les actifs
modestes (prime d'activité, CSG, première tranche) et les familles, consommé en grande partie, qui soutient l'emploi
sans pousser les prix ; il est financé par le patrimoine (successions, ISF), qui pèse peu sur la consommation.

**C2 « durable »** crée le plus d'emplois (+210 000 à +230 000) et de PIB (+0,6 à +0,8 %), sans effet notable sur
les prix (−0,4 %), mais améliore peu le niveau de vie monétaire (+0,7 % pour la médiane ; un quart de gagnants) : les
dépenses d'éducation, de formation et de logement produisent des services et du capital, non comptés dans le revenu
disponible, et l'allègement de cotisations passe d'abord par les marges. La dette est à la limite de la contrainte
(+0,9 point en 2036 en lecture dynamique, +1,0 en lecture macroéconomique seule).

**C3 « équilibrée »** donne un gain intermédiaire (médiane +1,5 à +1,6 %, premier décile +2 à +2,5 %, 74 à 77 % de
gagnants, +160 000 emplois) et **réduit la dette** (−1 à −1,6 point), parce qu'elle combine les leviers de revenu de
C1 à des dépenses de services plus modestes que C2 et à des économies de fonctionnement.

**C3b**, sans droits de succession (financement par l'IS, des économies de fonctionnement plus fortes et +0,5 point
de TVA), conserve l'essentiel du résultat : médiane +1,3 %, 68 à 72 % de gagnants, dette −0,8 à −0,9 point. Le gain
est inférieur d'un cinquième environ, et l'emploi d'un tiers (+90 000 à +100 000), car la TVA réduit le pouvoir
d'achat et l'IS l'investissement. **Le résultat ne dépend donc pas du seul financement par les successions**, mais
celui-ci l'améliore.

**Comparaison aux programmes.** Aucune combinaison n'atteint le gain de niveau de vie médian du programme Mélenchon
(+5 %) : celui-ci redistribue des montants dix fois plus élevés (plus de 200 Md€ de dépenses et de recettes en 2036).
Mais les combinaisons y parviennent sans recul de l'activité, sans inflation, avec 2 à 5 % de perdants au lieu de 17 %
et sans perte pour les générations retraitées. Elles montrent qu'un gain de 1 à 2,5 % du niveau de vie médian est
accessible à dette inchangée ; au-delà, le modèle indique qu'il faut accepter soit des pertes concentrées sur le haut
de la distribution et les retraités, soit une dette plus élevée.

## Robustesse

{{TABLE:t14_combinaisons_robustesse}}

*Modèle macroéconomique sans la boucle de consommation. RDB réel : revenu disponible réel des ménages (comptes
nationaux), en % ; dette en points de PIB. Productivité : résultats corrigés (v405).*

Les quatre combinaisons sont **robustes** aux hypothèses testées : le gain de revenu disponible réel varie de moins
de 0,1 point ; l'écart de dette varie de moins de 0,7 point. Seule C2 dépasse légèrement la contrainte de +1 point
dans deux variantes (productivité +0,5 : +1,4 point ; taux hauts : +1,1 point). La conclusion la plus fragile n'est pas
macroéconomique : elle tient à la mesure du niveau de vie, qui ignore les services publics, et au rendement des droits
de succession.

## Mesures qui contribuent, mesures qui dégradent

**Contribuent** au niveau de vie médian à faible coût budgétaire : la prime d'activité (premier levier dans toutes les
combinaisons), la première tranche de l'impôt sur le revenu, la CSG des revenus d'activité, le RSA et les allocations
familiales pour le premier décile. **Contribuent à l'emploi** : la prime d'activité, les dépenses d'éducation et de
formation, les allègements de cotisations. **Dégradent** le niveau de vie à dix ans ou l'emploi : la hausse de la TVA,
la sous-indexation des pensions, un SMIC fortement relevé, les économies de fonctionnement au-delà de quelques
milliards (elles réduisent l'emploi public). **Dégradent la dette sans bénéfice visible dans le niveau de vie à dix ans** :
l'investissement public et l'aide à la R&D, dont le rendement, s'il existe, est plus lent ou non monétaire.

## Ce que ces combinaisons ne sont pas

Elles ne sont pas « optimales » au sens mathématique : l'espace des combinaisons n'a pas été exploré de façon
exhaustive, et chaque simulation dynamique prend une demi-heure. Elles montrent quels **types** de leviers le modèle
juge efficaces et quels arbitrages ils imposent. Elles ne remplacent pas les programmes : elles ignorent leurs autres
objectifs (souveraineté, écologie, sécurité, services publics) et les comparent sur le seul niveau de vie monétaire.
