# À quoi sert ce guide

Le rapport *Comparer les programmes présidentiels de 2027* présente les résultats d'un modèle macroéconométrique de
la France. Ce guide de quelques pages permet d'en lire les résultats sans contresens. Il présente l'architecture du
modèle en une page, les mécanismes qu'il faut avoir en tête, la façon de lire les graphiques et les tableaux, et les
limites à ne jamais oublier.

# Le modèle en une page

**Ce que c'est.** Un modèle macroéconométrique annuel de l'économie française : des équations estimées sur les
données de 1997 à 2019 (consommation, investissement, emploi, salaires, prix, commerce extérieur), un tableau
entrées-sorties à 25 branches, une microsimulation des ménages (OpenFisca), un module de retraites et de démographie,
et un bloc complet de finances publiques. Toutes les données sont publiques.

**Comment il raisonne.** À court terme, la production suit la demande : une dépense supplémentaire crée de l'activité
(effet multiplicateur), une économie en détruit. À long terme, la production rejoint son **potentiel**, déterminé par
le capital, la population active et la productivité : seules les mesures qui changent l'offre ont des effets
durables. Entre les deux, les prix, les salaires et le retour progressif au potentiel (20 % de l'écart résorbé par
an) font la transition.

**Ce qu'il calcule.** Pour chaque programme, la différence entre deux trajectoires 2027-2046 qui ne diffèrent que par
le programme : avec, et sans (la **référence**, à politique inchangée). Tous les résultats sont des **écarts à la
référence**, sauf mention « niveau ».

**Les trois objets d'une simulation.**

| Objet | Contenu | Exemple |
|---|---|---|
| Environnement | équations, paramètres, référence calibrée | OAT à 4,89 %, productivité +0,7 %/an après 2031 |
| Régime | règles de politique économique | règle budgétaire R2, taux exogènes ou BCE réactive |
| Programme | mesures datées du candidat | SMIC à 1 700 € en 2027, retraite à 62 ans en 2028 |

# Les mécanismes à avoir en tête

1. **Multiplicateur.** 1 Md€ de dépense publique produit environ 1,2 Md€ de PIB la première année, 0,75 à cinq ans,
   presque rien à vingt ans. Un transfert aux ménages produit moins (0,5) : une partie est épargnée.
2. **Autofinancement.** Une dépense crée des recettes (impôts et cotisations sur les revenus créés). Dans ce modèle,
   une dépense de fonctionnement s'autofinance à environ 70 % la première année : c'est plutôt haut. Symétriquement,
   une économie budgétaire améliore peu le solde à court terme.
3. **Offre et demande.** Une mesure de demande (dépense, transfert) a un effet temporaire. Une mesure d'offre (âge de
   la retraite, durée du travail, investissement productif) a un effet durable sur le PIB potentiel.
4. **Chômage et emploi ne disent pas la même chose.** Avancer l'âge de la retraite fait baisser le chômage parce que
   la population active diminue, alors que l'emploi baisse aussi. Retarder l'âge fait monter le chômage pendant
   plusieurs années, alors que l'emploi augmente à terme. Lisez toujours ensemble emploi, population active et
   chômage.
5. **Boule de neige.** Quand le taux d'intérêt dépasse la croissance nominale, la dette augmente d'elle-même ; un
   point de PIB de déficit en plus ou en moins se cumule et grossit avec le temps. C'est pourquoi les écarts de dette
   à vingt ans sont grands.
6. **Effet dénominateur.** La dette est rapportée au PIB **nominal** : un programme qui fait monter les prix réduit
   mécaniquement son ratio de dette. Avec des taux qui ne réagissent pas (régime principal), cet effet est un gain
   apparent.
7. **Érosion des recettes.** Un impôt nouveau rapporte moins que son rendement statique : optimisation, évasion,
   départs, baisse des volumes. Le modèle retire 15 à 35 % selon l'assiette, avec des fourchettes larges.

# Comment lire les graphiques

- **Trait plein, tireté, mixte** : scénario central de chaque candidat. Les styles de trait permettent de distinguer
  les candidats sans la couleur.
- **Bande colorée** : **fourchette**, c'est-à-dire l'enveloppe des neuf variantes principales (taux longs, traduction
  défavorable ou favorable des mesures incertaines, vitesse de retour au potentiel, ancrage des anticipations,
  politique monétaire et prime de risque). Ce n'est pas un intervalle de probabilité : c'est l'étendue des résultats
  quand on change une hypothèse documentée à la fois.
- **Lignes verticales pointillées** : horizons de 5 ans (2031), 10 ans (2036) et 20 ans (2046). Les points marqués
  sur les courbes sont les valeurs citées dans les tableaux.
- **Axe vertical** : toujours un **écart à la référence** (en % ou en points), sauf les graphiques « niveau ». Un
  écart de dette de −10 points signifie que la dette est inférieure de 10 points de PIB à ce qu'elle serait sans le
  programme, pas qu'elle baisse.
- **Graphiques en cascade** : chaque barre est l'effet d'une mesure simulée seule ; la barre grise « interactions »
  est la différence entre le programme complet et la somme des mesures isolées.
- **Décomposition de la dette** : la variation de l'écart de dette est répartie entre le solde primaire (dépenses et
  recettes hors intérêts), les intérêts, la croissance réelle et l'inflation (effet dénominateur).

# Comment lire les tableaux

Chaque cellule des tableaux de synthèse donne le **scénario central** suivi de la **fourchette** entre crochets :
« +1,0 [+0,4 ; +2,4] ». La colonne « robustesse » classe chaque résultat :

| Classement | Règle | Lecture |
|---|---|---|
| robuste | toutes les variantes ont le même signe et l'écart entre les extrêmes est inférieur à la valeur centrale | on peut s'appuyer sur le sens et l'ordre de grandeur |
| sensible | même signe, mais l'étendue dépasse la valeur centrale | le sens est fiable, pas l'ampleur |
| signe incertain | certaines variantes donnent un signe opposé | ne pas conclure |
| ≈ 0 | toutes les variantes proches de zéro | effet négligeable |

Ce classement ne tient compte que des variantes testées ; il ne couvre pas les mécanismes absents du modèle.

# Lecture A et lecture B

- **Lecture A** : les mesures documentées du programme, rien de plus. Fidèle aux textes, mais incomplète pour le RN
  et Horizons, dont l'essentiel des économies n'est pas ventilé.
- **Lecture B** : la lecture A plus l'effort budgétaire nécessaire pour atteindre l'objectif de solde annoncé. C'est
  une **mesure de l'effort que l'objectif implique**, pas une prévision. Sa composition est une hypothèse ; son
  ampleur dépend surtout de la dérive de la référence et des taux.

# Les limites à garder en tête

1. **Les niveaux à vingt ans sont conditionnels.** La référence suppose une OAT maintenue à 4,89 % et aucune mesure
   de redressement au-delà d'une règle budgétaire modeste : la dette de référence dépasse 220 % du PIB en 2046. Aucun
   gouvernement ne laisserait cette trajectoire se réaliser. Comparez les programmes par leurs écarts, pas par les
   niveaux.
2. **Les taux ne réagissent pas aux programmes** dans le scénario central : ni prime de risque pour les programmes
   qui creusent la dette, ni gain pour ceux qui la réduisent.
3. **Le chômage est peu fiable pour les grandes réformes des retraites** : l'ajustement de l'emploi à la population
   active est lent dans le modèle.
4. **Les recettes nouvelles sont très incertaines**, surtout les prélèvements sans précédent (taxe sur les patrimoines
   de plus de 100 M€, taxe universelle sur les multinationales).
5. **L'investissement de 100 Md€ hors budget (LFI)** : son effet dépend d'une additionnalité et d'un classement
   comptable qu'on ne peut pas connaître avant son schéma juridique.
6. **Pas d'effets de confiance, de crédibilité ni d'incertitude politique**, qui peuvent dominer à court terme.
7. **Programmes provisoires** : LFI et Horizons ont annoncé des compléments pour début 2027.
8. **La distribution est statique** et ne couvre que les mesures microsimulées (impôts et prestations des ménages).
9. **Le modèle ne dit pas quel programme est préférable** : il ne mesure ni le bien-être, ni l'environnement, ni la
   qualité des services publics.
10. **Une dette qui baisse en points de PIB n'est pas toujours une dette qui baisse** : avec des taux inchangés, un
    programme qui fait monter les prix augmente le PIB nominal et réduit le ratio, même si la dette augmente en
    euros (version 1.2, chapitre « Six mécanismes réexaminés »).
11. **Les hypothèses du modèle ne sont pas des engagements des candidats** : le barème à quatorze tranches de LFI, la
    part des sorties du RSA vers l'emploi ou la diffusion du SMIC dans la grille des salaires sont des choix de
    modélisation, signalés [H] et testés en variantes.
12. **Le ménage type n'est pas représentatif** : il illustre les canaux par lesquels un programme atteint un ménage,
    pas la situation des autres ménages.
