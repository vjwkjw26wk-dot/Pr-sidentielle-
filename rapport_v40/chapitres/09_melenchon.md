# Le programme Mélenchon : comment le modèle produit ses résultats
\label{ch:melenchon}

Selon le modèle, le programme Mélenchon augmente le revenu réel des ménages, accroît fortement les dépenses publiques
et réduit le ratio de dette. Ce chapitre reconstitue la chaîne causale qui produit ces trois résultats. Il montre aussi
les hypothèses dont ils dépendent, et ce qu'il faut modifier pour les faire disparaître. Il s'agit d'une explication
économique du fonctionnement du modèle, pas d'une évaluation politique du programme.

## Chaîne causale par bloc de mesures

Chaque bloc est simulé seul, sans boucle de consommation, contre la même référence. Le tableau
\ref{tab:melblocs} donne ses effets à un an, cinq ans et dix ans.

{{TABLE:t20_melenchon_blocs}}

*Écarts à la référence ; dépenses et recettes publiques en Md€ courants, après effets de bouclage ; dette en points de
PIB et en Md€ de 2024.* \label{tab:melblocs}

**1. SMIC +15 % et point d'indice +10 % : la source du pouvoir d'achat.**

- *Mesure → mécanisme* : le salaire minimum relève directement le salaire d'environ 17 % des salariés et, en partie,
  celui des salariés jusqu'à deux SMIC. Le point d'indice relève la rémunération des 5,7 millions d'agents publics.
- *Ménages et entreprises* : les salaires réels augmentent de 2,5 % dès 2027. Le coût du travail plus élevé est en
  grande partie répercuté dans les prix de production (+1,6 % en 2027, +3,5 % en 2036). Les marges baissent peu. La
  compétitivité-prix se dégrade : les exportations reculent et les importations gagnent des parts.
- *Finances publiques* : la masse salariale publique augmente les dépenses de 73 Md€ en 2027. Les cotisations, l'impôt
  sur le revenu et la TVA sur des revenus plus élevés en récupèrent environ 70 %.
- *Activité et emploi* : la demande soutient d'abord l'activité (PIB +0,7 %, +67 000 emplois en 2027). À dix ans, le coût
  du travail l'emporte : le chômage structurel augmente et l'emploi recule de 347 000. Le PIB baisse de 1,3 %.
- *Dette* : le ratio baisse d'abord (−4,7 points en 2027, effet de la hausse des prix sur le PIB nominal), puis augmente
  de 2,7 points en 2036. En euros de 2024, la dette augmente de 370 Md€ dès 2036.

**2. Fiscalité des ménages, du patrimoine, des entreprises et de la finance : la source de l'amélioration du solde.**
Ces prélèvements rapportent 77 Md€ en 2027 et 74 Md€ en 2036, nets de l'érosion des assiettes. Ils pèsent sur les
ménages aisés, dont la propension à consommer est faible, et sur les profits : leur effet sur l'activité est très
faible (−0,2 % de PIB). Ils réduisent la dette de 21 points en 2036, soit près de 700 Md€ de 2024. **C'est le seul
bloc qui finance réellement le programme.**

**3. Dépenses et investissement publics.** Ils créent beaucoup d'emplois (+340 000 en 2027, +415 000 en 2036), y compris
publics. Ils sont aux trois quarts financés par les recettes induites. Ils comprennent le pôle public d'investissement
(100 Md€ par an hors administrations publiques), qui n'a aucun coût budgétaire dans la convention retenue.

**4. Retraite à 62 ans.** Elle retire 475 000 emplois en 2036. Elle augmente la dette de 8,4 points en 2036 et de
21 points en 2046 : c'est le principal frein de long terme du programme.

**5. Transferts et cotisations** : ils redistribuent au premier tour et pèsent peu au total.

## Comment le programme peut-il à la fois augmenter les revenus réels, les dépenses et réduire la dette ?

Trois mécanismes se cumulent ; le troisième est le plus fragile.

**a) Un transfert de revenu des entreprises et des hauts patrimoines vers les autres ménages.** Les prélèvements portent
sur des agents qui consomment peu. Les dépenses et les salaires vont à des ménages qui consomment beaucoup. Le revenu
disponible des ménages augmente plus vite que le PIB.

**b) Des recettes induites importantes.** En 2036, les mesures sont **déficitaires ex ante** :

- 87 Md€ de prélèvements nouveaux, nets de l'érosion ;
- 131 Md€ de dépenses nouvelles.

Leurs effets sur les salaires, les prix et les assiettes produisent 170 Md€ de recettes induites, contre 140 Md€ de
dépenses induites (indexation, chômage, dépenses proportionnelles au PIB nominal). Le solde public est quasi inchangé en
2036 (−5 Md€).

**c) Un effet de dénominateur.** La baisse du ratio de dette de 16,2 points en 2036 se décompose ainsi :

| Composante (2036) | Points de PIB |
|---|---|
| Dette nominale plus faible (−192 Md€) | −4,9 |
| PIB nominal plus élevé : prix (déflateur du PIB +10,6 %) | −11,3 (avec le volume) |
| dont volume (PIB réel −2,8 %) | (+) |
| **Total** | **−16,2** |

**Environ 70 % de la baisse du ratio de dette vient de la hausse des prix intérieurs, pas d'un excédent budgétaire.**

Cette érosion par l'inflation suppose que les taux d'intérêt ne réagissent pas à l'inflation propre à la France. C'est
l'hypothèse centrale du modèle, car la politique monétaire est européenne. Si les taux réagissaient (borne de Fisher),
le gain de ratio serait réduit d'un quart environ [audit V7-D04].

## Effets de premier tour et effets de bouclage

{{MEL_TOURS}}

## Ce qui fait disparaître ces résultats

| Hypothèse modifiée | Niveau de vie réel 2036 | Dette 2036 (écart, points de PIB) |
|---|---|---|
| Central | {{MEL_CENTRAL}} |
{{MEL_ROBUSTESSE}}

{{MEL_LECTURE}}
