# Audit C — audit complémentaire et version 1.2

## Objet et règles

L'audit complémentaire porte sur six mécanismes de la version 1.1 : la hausse du SMIC (LFI), la fiscalité de LFI
(successions, barème de l'impôt sur le revenu à quatorze tranches), l'usage des 100 Md€ de LFI, le RSA et la reprise
d'emploi (Horizons), les réformes des retraites (trois candidats) et la fin des 35 heures (Horizons). Il ajoute
l'étude d'un ménage type. Les règles sont celles de l'audit principal : version témoin conservée (`phase8`,
`rapport_v11`), aucune modification pour obtenir un résultat plus intuitif, correction seulement en cas d'erreur, de
biais ou d'amélioration méthodologique argumentée, comparaison avant/après.

## Diagnostic et classement

| N° | Mécanisme | Constat | Type | Gravité | Effet sur les résultats | Décision |
|:--|:--|:--|:--|:--|:--|:--|
| C-01 | SMIC à 1 700 € (L24) | choc agrégé de 1,65 % du salaire moyen, sans ancrage permanent ; emploi affecté par le seul coût moyen : chômage +0,13 point | simplification | **majeure** | chômage ×7 (+0,9 point à 10 ans), PIB −0,7 % | **corrigé** : 5 groupes de salaire, diffusion décroissante, ancre permanente au SMIC, emploi selon le coût relatif (élasticité 0,3/0,6/1,0) |
| C-02 | Successions (L04) | érosion fixe de 10 % pour un doublement du produit | hypothèse discutable | modérée | rendement net de 18 à 10 Md€ ; dette du programme −31 → −28 points | **variantes** 25/40/50 % ; central conservé faute de dispositif détaillé |
| C-03 | IR à 14 tranches (L05) | mesure annoncée non simulée | omission | modérée | +2 Md€ nets (−3 à +9 selon le barème) | **ajoutée** : trois barèmes hypothétiques, microsimulés |
| C-04 | 100 Md€ (L33) | une seule forme possible (pôle bancaire hors budget) | limite d'analyse | majeure pour l'interprétation | aucun effet sur le central ; éclairage par comparaison | **scénarios** C1, C2a-c, C3 (trois élasticités), taux exogènes et réactifs |
| C-05 | RSA (H08) | « −30 % d'allocataires » traduit par « −30 % du montant » | erreur de traduction | modérée | emploi +94 000 à 10 ans au lieu de +24 000 ; PIB Horizons +0,2 point | **corrigé** : canal par les effectifs, sorties vers l'emploi (1/6, 1/3, 1/2) avec prime d'activité |
| C-06 | Retraites (L34, P08, H05) | chaîne âge → actifs → emploi → pensions → cotisations → consommation → solde | vérification | — | aucun | **aucune correction** ; décomposition publiée |
| C-07 | 35 heures (H06) | heures rémunérées, production par tête selon une élasticité | vérification | — | aucun | **aucune correction** ; variantes publiées |
| C-08 | Implémentation de C-01 | première version : hausse divisée deux fois par cent (effet cent fois trop faible) | **erreur de code** | majeure (avant publication) | — | **corrigée** avant la campagne ; détectée par un test d'ordre de grandeur |
| C-09 | Taux et ménage | taux souverain, bancaire et accessible non distingués | simplification | mineure | — | **ajouté** pour le ménage type (OAT du régime « BCE et prime », marge constante, retard d'un an) |

## Un résultat du modèle à signaler : la dette baisse avec l'inflation

Les scénarios C montrent qu'une dépense de fonctionnement de 100 Md€ par an **réduit** le ratio de dette de 7 points
à dix ans alors que la dette augmente de 235 Md€ en euros courants : le PIB nominal augmente de 8,5 % parce que les
prix montent de 4,2 %, avec des taux inchangés. Le même mécanisme explique qu'en version 1.2 la meilleure
représentation du SMIC, plus inflationniste, **améliore** le ratio de dette du programme de LFI (−31 points à dix ans
au lieu de −25). Ce n'est pas une erreur de code (l'identité de la dette est vérifiée) ; c'est la conséquence d'une
hypothèse — taux exogènes et prix qui réagissent fortement à la demande — déjà signalée (anomalie A-05). Le régime
« BCE et prime » l'atténue peu, parce que la prime y réagit à la dette en points de PIB, elle-même réduite par
l'inflation. **Recommandation** : présenter les écarts de dette en points de PIB **et** en euros courants pour les
programmes inflationnistes ; à terme, faire réagir la prime à l'inflation anticipée.

## Comparaison avant / après

| Candidat | Indicateur | v1.1, 5 ans | v1.2, 5 ans | v1.1, 10 ans | v1.2, 10 ans | v1.1, 20 ans | v1.2, 20 ans |
|:--|:--|--:|--:|--:|--:|--:|--:|
| LFI | PIB (%) | +1,0 | +0,4 | −0,8 | −1,6 | −1,4 | −2,2 |
| LFI | Chômage (pt) | −3,7 | −3,2 | −2,4 | −1,5 | −1,1 | −0,2 |
| LFI | Solde (pt PIB) | +2,1 | +2,5 | +2,2 | +2,6 | +3,3 | +4,3 |
| LFI | Dette (pt PIB) | −14,0 | −17,6 | −25,1 | −31,0 | −45,2 | −57,1 |
| RN | tous indicateurs | identiques | | | | | |
| Horizons | PIB (%) | +1,0 | +1,2 | +2,5 | +2,7 | +4,1 | +4,4 |
| Horizons | Chômage (pt) | +2,7 | +2,5 | +2,7 | +2,5 | +2,0 | +1,8 |
| Horizons | Dette (pt PIB) | +4,6 | +4,6 | +9,0 | +9,0 | +16,9 | +16,8 |

Les simulations `A_v11` et `B_v11` de la campagne 1.2 reproduisent exactement (écart maximal nul) les résultats de
la campagne 1.1 : les écarts du tableau viennent des seules corrections C-01, C-03 et C-05. Décomposition pour LFI à
dix ans : la correction du SMIC explique l'essentiel de la révision du PIB (−0,7 point pour la mesure seule contre
+0,02 en v1.1) et du chômage ; le barème IR ajoute −0,6 point de dette ; les interactions (l'inflation plus forte
augmente le rendement des autres recettes) font le reste.

## Les axes d'amélioration évalués

La segmentation du marché du travail a été retenue là où elle change les résultats (SMIC) ; la microsimulation
dynamique a été écartée (coût disproportionné), au profit de cas types OpenFisca pour le RSA et le ménage type ; la
modélisation des taux reste celle du régime de robustesse « BCE et prime », utilisée pour les scénarios C et le
ménage type ; la segmentation de l'investissement est faite par scénarios ; onze tests ont été ajoutés
(`tests/test_v12.py`), qui passent tous, comme ceux de la version 1.1.

## Décision

La version 1.2 remplace la version 1.1 comme version de référence. Les corrections C-01, C-03 et C-05 modifient les
résultats centraux ; les autres sont des variantes ou des vérifications. Aucune hypothèse nouvelle n'est présentée
comme un engagement des candidats : le barème à quatorze tranches et la part des sorties du RSA vers l'emploi sont
des hypothèses du modèle, signalées [H].
