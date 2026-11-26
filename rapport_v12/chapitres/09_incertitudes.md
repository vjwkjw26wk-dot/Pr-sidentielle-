# Incertitudes, scénarios alternatifs et robustesse {#sec:incertitudes}

Un résultat de modèle n'a de valeur que si l'on sait ce qu'il devient quand on change les hypothèses dont il dépend.
Ce chapitre explique comment les fourchettes ont été construites, classe les résultats selon leur robustesse,
résume ce que l'audit a changé et liste les résultats que le modèle ne permet pas d'interpréter.

## Comment les fourchettes sont construites

Les fourchettes ne sont pas des intervalles de confiance : le modèle ne permet pas d'attribuer des probabilités à ses
hypothèses. Ce sont des **enveloppes** : pour chaque indicateur et chaque année, le minimum et le maximum de neuf
simulations où l'on change une hypothèse documentée à la fois. Les mêmes neuf variantes sont appliquées aux trois
programmes.

| Variante | Ce qui change | Pourquoi elle compte |
|---|---|---|
| OAT 3,82 % | taux long à sa moyenne de douze mois dès 2029 | coût de la dette, effet boule de neige |
| OAT → 4 % en 2036 | convergence en dix ans vers 2 % réel + 2 % d'inflation | idem, convention de long terme de la Commission européenne |
| Traduction défavorable | additionnalité de l'investissement hors budget 25 % en 5 ans ; érosion forte des recettes nouvelles ; réactions fortes des hauts revenus (M13) ; production peu sensible à la durée du travail (0,15) | mesures dont la traduction est la plus incertaine |
| Traduction favorable | additionnalité 100 % immédiate et effet d'offre du capital ; érosion faible ; réactions faibles ; élasticité de la production à la durée 0,7 | idem |
| Retour au potentiel lent / rapide | $\rho$ = 0,1 / 0,3 au lieu de 0,2 | durée des effets de demande |
| Anticipations peu / très ancrées | réactions des salaires et des prix doublées / divisées par deux | inflation, compétitivité, effet dénominateur |
| BCE réactive et prime de risque | règle de taux de la BCE, prime souveraine estimée | réaction des taux aux programmes |

Deux limites de cette méthode : (1) les variantes ne sont pas combinées (le cas où plusieurs hypothèses défavorables
se réalisent ensemble sort des fourchettes) ; (2) pour le RN, aucune mesure ne dépend des hypothèses de traduction
modifiées par l'audit : ses fourchettes ne reflètent donc que l'incertitude macroéconomique, alors que les montants
d'économies de ses mesures (immigration, État) sont eux aussi incertains. Les variantes européennes sont présentées à part
(chapitre \ref{sec:europe}), de même que les variantes propres à l'investissement hors budget de LFI (ci-dessous) et
la liste complète des simulations (annexe \ref{sec:annexe-tableaux}).

!!FIG:r_incertitude_10ans|À dix ans, les fourchettes de PIB et de chômage séparent nettement les trois programmes ; celles de la dette se recouvrent pour le RN et Horizons.|Valeur centrale (rond) et valeurs des neuf variantes (traits) à dix ans : PIB (%), chômage (points), dette (points de PIB), lecture A. Source : modèle.!!

## Classer les résultats selon leur robustesse

Chaque résultat (indicateur × candidat × horizon) est classé par une règle mécanique, la même pour tous :

- **robuste** : toutes les variantes ont le même signe et l'étendue de la fourchette est inférieure à la valeur
  centrale ;
- **sensible** : même signe, mais l'étendue dépasse la valeur centrale (le sens est fiable, pas l'ampleur) ;
- **signe incertain** : certaines variantes donnent un signe opposé ;
- **non interprétable** : le modèle sort de son domaine de validité (classement par jugement, signalé dans le texte).

**Résultats robustes.**

- Le RN réduit le PIB, le PIB potentiel, l'emploi et l'investissement à tous les horizons ; il réduit le chômage
  (par la population active).
- Horizons augmente le PIB et le PIB potentiel à vingt ans, et la population active ; il augmente le chômage pendant au
  moins dix ans.
- LFI réduit le chômage à cinq et dix ans, augmente le pouvoir d'achat moyen à tous les horizons, améliore le solde
  public à cinq ans et réduit la dette à cinq et dix ans par rapport à la référence.

**Résultats sensibles aux hypothèses.**

- L'ampleur de l'amélioration budgétaire de LFI (dette de −10 à −20 points à cinq ans, de −25 à −82 points à vingt
  ans) : elle dépend de l'additionnalité de l'investissement hors budget, de l'érosion des recettes nouvelles et de
  l'inflation.
- L'ampleur de la dégradation budgétaire de la lecture A d'Horizons (dette de +3 à +9 points à cinq ans).
- L'ampleur des effets sur les prix pour tous.

**Résultats très incertains (signe incertain).**

- Le PIB de LFI à dix et vingt ans (de −1,9 % à +5,2 % à vingt ans) : il dépend de la productivité de l'investissement
  hors budget.
- La dette de la lecture A du RN (de −18 à +5 points à vingt ans).
- L'emploi d'Horizons à vingt ans.

**Résultats qui ne peuvent pas être interprétés correctement avec le modèle actuel.**

- Les **niveaux** de dette à vingt ans, conditionnés par une référence qui suppose vingt ans d'inaction face à une
  dette qui double.
- La **lecture B** quand l'effort est porté par un seul instrument de dépense publique (effort plafonné, chômage
  supérieur de plus de 10 points) : le modèle n'a pas été estimé pour des consolidations de cette taille.
- Le **chômage à vingt ans** après les réformes des retraites (persistance excessive, voir ci-dessous).
- Les **effets de confiance et de prime de risque** d'un programme : seule la variante « tension » les approche, sans
  les prévoir.

## Les hypothèses qui pèsent le plus

**1. L'investissement hors budget de LFI.**

!!FIG:audit_lfi_hors_apu|L'investissement hors budget fait passer le PIB de LFI à vingt ans de −1,7 % (sans lui) à +5,2 % (intégralement additionnel et productif) ; un reclassement comptable du pôle et de ses opérations transformerait le gain de dette en coût.|LFI, lecture A : PIB et dette selon l'hypothèse sur l'investissement de 100 Md€ hors budget (écarts à la référence). Source : modèle.!!

Sans l'investissement hors budget, le programme de LFI produirait un PIB inférieur de 1,7 % à la référence à vingt
ans et une dette inférieure de 29 points ; avec l'hypothèse centrale (50 % additionnel, montée en trois ans), −1,4 % et
−45 points ; en borne haute (100 % immédiat, effet d'offre), +5,2 % et −39 points. Le risque comptable a deux formes
(audit B) : si la moitié des investissements additionnels était réalisée par des emprunteurs classés dans les
administrations (collectivités, hôpitaux), la dette du programme serait inférieure de 26 points à la référence à
vingt ans (l'effet propre de la mesure sur la dette serait nul) ; si tous les emprunteurs l'étaient **et** si le pôle
lui-même était classé dans les administrations (son encours de prêts, environ 31 points de PIB en 2046, s'ajoutant à
la dette brute), la dette serait **supérieure** de 24 points à la référence. **C'est la question qui conditionne le
plus le diagnostic budgétaire du programme de LFI, et elle ne peut pas être tranchée sans le schéma juridique et
financier du pôle public.** S'y ajoute une question de faisabilité : 100 Md€ par an représentent près de 80 % du flux
annuel de placements financiers des ménages (128 Md€ en 2025).

**2. La vitesse de retour au potentiel.** Avec $\rho = 0{,}1$, les effets de demande durent deux fois plus longtemps :
le PIB de LFI à dix ans passe de −0,8 % à +0,3 % ; la dette d'Horizons à vingt ans de +17 à +32 points.

**3. L'ancrage des anticipations**, par l'effet de l'inflation sur la dette (chapitre \ref{sec:resultats}) : dette de LFI à
vingt ans de −25 à −82 points, d'Horizons de +2 à +48 points.

**4. L'hypothèse de taux de la référence.** Elle change beaucoup les **niveaux** (dette de référence de 194 % à 225 %
en 2046) et la **lecture B**, mais très peu les **écarts** de la lecture A à cinq et dix ans (moins d'un point de
dette). Les comparaisons entre programmes de la lecture A ne dépendent donc presque pas de l'hypothèse sur l'OAT.

## Trois propriétés du modèle à connaître

**La référence se dégrade malgré la règle budgétaire.** La règle R2 cumule un effort de 6,5 points de PIB en 2046,
mais le solde primaire de la référence ne s'améliore que de 2,5 points par rapport à une référence sans règle : le
reste est absorbé par l'activité plus faible (PIB −2 %, chômage +2,5 points) qu'entraîne la consolidation elle-même,
l'écart de production restant bloqué au seuil de la clause de sauvegarde (−1,5 %). Cette propriété, cohérente avec un
modèle sans baisse des taux en réponse à la consolidation, rend la référence très pessimiste et la lecture B très
coûteuse.

**Le chômage s'ajuste lentement après un choc d'offre de travail.** Vingt ans après le retour à 62 ans, l'emploi n'a
absorbé que les deux tiers de la baisse de la population active (−720 000 emplois pour −1,1 million d'actifs dans
la simulation de cette seule mesure pour LFI). Les écarts de chômage de long terme des trois programmes sont donc
probablement surestimés en valeur absolue.

**La dépense publique s'autofinance beaucoup à court terme** (environ 70 % la première année pour la consommation
publique). Cela favorise les programmes de dépense dans la lecture A et pénalise les consolidations dans la lecture B.

## Ce que l'audit a changé

!!FIG:audit_avant_apres|Les corrections de la version 1.1 réduisent l'amélioration budgétaire et le surcroît d'activité de court terme de LFI ; celles de la version 1.2 réduisent encore son PIB et sa baisse du chômage (SMIC) mais augmentent sa baisse de dette par l'inflation ; le RN est inchangé, Horizons presque.|Lecture A, versions 1.0 (rond vide), 1.1 (losange vide) et 1.2 (rond plein) : PIB, chômage, solde et dette à 5, 10 et 20 ans. Source : campagnes phase7, phase8 et phase9, même environnement et même régime.!!

!!TAB_AVANT_APRES_A!!

Pour **LFI**, les corrections réduisent le surcroît de PIB à cinq ans (de +1,8 % à +1,0 %), la baisse du chômage (de
−4,5 à −3,7 points), l'amélioration du solde (de +3,3 à +2,1 points) et la baisse de la dette (de −20 à −14 points à
cinq ans, de −74 à −45 points à vingt ans). La révision du PIB vient presque entièrement de l'investissement hors
budget ; celle de la dette, pour environ les deux tiers à cinq ans et un peu plus de la moitié à vingt ans, le reste
venant de l'érosion des recettes nouvelles. Pour le **RN**, aucun résultat ne change (sa seule recette « neutre », la
contribution européenne, l'est réellement). Pour **Horizons**, la correction des heures supplémentaires réduit la
baisse des prix (de −2,1 % à −1,3 % à cinq ans) et augmente un peu la dette (+17 points à vingt ans au lieu de +13),
du fait de l'exonération de cotisations désormais comptée.

**Version 1.2.** Pour **LFI**, la nouvelle représentation du SMIC réduit le PIB (−1,6 % à dix ans au lieu de −0,8 %)
et la baisse du chômage (−1,5 point au lieu de −2,35 à dix ans, −0,2 au lieu de −1,15 à vingt ans) ; elle augmente
les prix et, par eux, les recettes et le PIB nominal : la baisse de la dette passe de −25 à −31 points à dix ans. Le
barème de l'impôt sur le revenu (+2 Md€ nets) et l'érosion des successions (variantes) changent peu les résultats.
Pour **Horizons**, la traduction du RSA par les effectifs augmente un peu le PIB (+2,7 % au lieu de +2,5 % à dix ans)
et réduit un peu le chômage (+2,5 au lieu de +2,7 points). Le **RN** n'est concerné par aucune correction : ses
résultats sont identiques au millième près, ce qui sert de test de non-régression.

Les classements entre programmes ne sont pas modifiés : LFI reste le seul à améliorer nettement le solde de la
lecture A, le RN celui qui réduit le plus le PIB, Horizons celui qui l'augmente le plus à long terme. Le volume séparé
*Audit scientifique du modèle* détaille chaque anomalie, sa gravité, sa correction ou les raisons de ne pas la
corriger.
