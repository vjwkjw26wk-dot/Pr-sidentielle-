# D7 — Approfondissement de pE3 avant validation (13 déc. 2026)

Mandat de Jean (programmé le 13 déc., 2 h 05) : ρ = 0,20 central provisoire (0,10 et 0,35 en sensibilité) ;
décomposer la sensibilité à ρ ; comprendre le chômage de référence ; boucler la cohérence comptable, y compris dans
la référence ; avancer sur la position extérieure nette (PEN) et la décomposition de Z ; comparer programmes, R2, règle
d'or et chocs pour les trois ρ. pE3 n'est pas validée tant que les contrôles comptables et nominaux ne sont pas
satisfaisants. p13 et pC5 inchangées (non-régression p5 : 0,0).

Scripts : `d7_trajectoires.py` (grille de ρ), `d7_decomposition_rho.py`, `d7_chomage_reference.py`, `d7_comptes.py`.

## 1. Décomposition de la sensibilité à ρ (Mélenchon, pE3, R2, 2046)

### Régularité

Dette 2046 (écart à la référence, points de PIB) sur une grille fine :

| ρ | 0,10 | 0,125 | 0,15 | 0,175 | 0,20 | 0,25 | 0,30 | 0,35 |
|---|---|---|---|---|---|---|---|---|
| Mélenchon | +2,1 | +8,7 | +14,3 | +19,1 | +23,1 | +29,5 | +34,1 | +37,4 |
| Philippe | +6,9 | +4,2 | +1,9 | −0,1 | −1,8 | −4,6 | −6,6 | −8,2 |

La réponse est monotone et régulièrement concave (incréments de +6,6 à +3,3 par pas) : pas de seuil. Aucune borne
n'est atteinte sur la grille (taux de pénétration des importations jamais en butée, aucune baisse de salaire nominal,
donc le plancher nominal ne joue pas ; inflation minimale 1,3 % ; effort budgétaire imposé identique). La sensibilité
n'est pas un artefact de seuil.

### Décomposition (ρ 0,10 → 0,20 ; +20,9 points)

Ratio dette/PIB : écart = effet du numérateur (dette en euros, rapportée au PIB nominal de référence) + effet du
dénominateur (PIB nominal de la variante).

| Composante | ρ = 0,10 | ρ = 0,20 | Variation |
|---|---|---|---|
| **Écart de dette 2046** | **+2,1** | **+23,1** | **+20,9** |
| Effet du numérateur | +9,8 | +26,4 | +16,6 |
| — recettes cumulées 2027-2046 (signe : + = moins de recettes) | −79,8 | −61,2 | +18,6 |
| — dépenses primaires cumulées | +92,7 | +84,7 | −8,0 |
| — intérêts cumulés | −3,1 | +3,0 | +6,0 |
| — ajustements stock-flux | 0,0 | 0,0 | 0,0 |
| Effet du dénominateur | −7,7 | −3,4 | +4,3 |
| — dont PIB réel | +7,8 | +9,1 | +1,3 |
| — dont prix | −15,5 | −12,5 | +3,0 |

Variables nominales et réelles (écart à la référence en 2046) :

| | ρ = 0,10 | ρ = 0,20 |
|---|---|---|
| PIB réel | −3,6 % | −3,9 % |
| Déflateur du PIB | +7,2 % | +5,4 % |
| Prix à la consommation | +3,6 % | +2,4 % |
| Écart d'inflation moyen 2027-2046 | +0,18 pt/an | +0,12 pt/an |
| Taux apparent de la dette | −0,29 pt | −0,11 pt |
| Chômage | +1,7 pt | +2,1 pt |
| Z (écart, % PIB) | −4,4 | −5,6 |
| Z cumulé 2027-2046 (% PIB) | −60 | −91 |

Recettes (variation ρ 0,10 → 0,20, points de PIB cumulés) : cotisations +5,6 ; TVA et impôts sur les produits +4,8 ;
impôts des ménages +4,0 ; autres +2,4 ; IS +1,4. Dépenses : rémunérations publiques −2,3 ; consommation publique −1,5 ;
autres −4,5 ; allocations chômage +2,3 ; prestations +0,4 ; pensions +0,3.

### Lecture

1. **Le canal principal est le PIB nominal pendant la transition.** Avec ρ = 0,20, Z retire plus vite la demande
   excédentaire créée par le programme alors que le chômage structurel a monté : le PIB nominal cumulé 2027-2046 est
   inférieur de 35 points de PIB (dont 17 de volume, 18 de prix). Les recettes suivent (−18,5 points cumulés, soit
   53 % de l'écart de PIB nominal, le taux de prélèvement moyen étant de 55 %).
2. **Les dépenses répondent moins** : elles sont fixées en volume et indexées sur les prix avec retard ; la
   baisse des prix ne les réduit que de 8 points, et les allocations chômage montent. C'est le fonctionnement normal
   des stabilisateurs automatiques, pas une asymétrie artificielle.
3. **Les intérêts** ajoutent 6 points (dette plus élevée, taux apparent moins réduit).
4. **Le dénominateur** ajoute 4,3 points, surtout par les prix : avec ρ = 0,10, le programme laisse un niveau de prix
   plus élevé (+7,2 % sur le déflateur) qui allège le ratio.
5. **Conclusion** : l'écart vient d'une question économique réelle — à quelle vitesse une économie dont le chômage
   structurel a monté retire-t-elle la demande excédentaire, et par quels prix ? — et non d'un défaut de code. Il est
   d'autant plus fort pour Mélenchon que le programme cumule une forte relance nominale et une hausse du chômage
   structurel.

## 2. Chômage de référence

| Régime (pE3, 2046) | Chômage | u* | Écart | Effort budgétaire cumulé (% PIB) | Z (% PIB) | Dette |
|---|---|---|---|---|---|---|
| R0 (aucune règle) | 6,9 % | 7,0 % | −0,1 | 0 | 0,2 | 253 % |
| R2 | 9,8 % | 7,0 % | +2,8 | 6,5 | 4,1 | 209 % |
| RD (règle d'or) | 14,0 % | 7,0 % | +7,0 | 15,2 | 8,8 | 169 % |

1. **Sans règle budgétaire, la référence est au chômage structurel** (7 %, hypothèse COR, cohérente avec le NAWRU de
   la Commission qui atteint 7,0 % en 2028). Le chômage de 9,8 % n'est pas celui de la référence de base mais celui de
   la référence soumise à R2.
2. **L'écart vient de l'effort budgétaire imposé par la règle**, qui croît chaque année (R2 : 0,5 % du PIB en 2027,
   6,5 % en 2046 ; RD : 15,2 %), parce que la référence sans règle est insoutenable (déficit de 17 % du PIB et dette de
   253 % en 2046 : vieillissement, charge d'intérêts, convention de dépense à part constante).
3. **Pourquoi l'écart ne se résorbe pas** : chaque année apporte un nouveau choc de demande négatif ; Z ne referme
   qu'une fraction ρ de l'écart par an. En régime de choc continu, l'écart de chômage se stabilise à un niveau
   proportionnel au rythme de l'effort divisé par ρ. Les mécanismes explicites de retour (politique monétaire de la
   BCE, qui ne réagit pas à la France seule ; prix relatifs ; salaires, courbe de Phillips non identifiée) sont
   faibles.
4. **Classement** :
   - problème de **fermeture** : vitesse de Z et absence de mécanisme explicite de retour (L2-E1) ;
   - problème de **référence** (paramètres structurels et conventions) : la référence sans règle est insoutenable, ce
     qui impose des efforts massifs aux règles ; c'est la cause première ;
   - **rupture historique** : non ; u* = 7 % est cohérent avec le NAWRU ; le chômage observé (7,7 % en 2025, 7,9 % au
     1er trimestre 2026) est légèrement au-dessus.
5. Ne pas forcer Z à 7 % : ce serait nier l'effet récessif d'une consolidation de 6,5 points de PIB. Le bon chantier
   est la référence (soutenabilité sans règle) et les mécanismes explicites de retour.
