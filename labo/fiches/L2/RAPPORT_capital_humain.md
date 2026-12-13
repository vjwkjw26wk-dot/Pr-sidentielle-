# Lot 2 — Capital humain branché au cœur (13 déc. 2026)

Mandat de Jean (13 déc., 12 h 05) : reprendre la feuille de route (lots 2 à 7), avancer en corrigeant, intégrer chaque
développement aux identités et mécanismes du modèle. Point de départ : `doc/REVUE_MECANISMES.md`, mécanisme 7
« capital humain : M36 composition + rendement ; non branché au cœur » (score 12).

## Ce qui est branché

1. **Productivité relative des seniors** (réformes de l'âge de départ). La valeur ajoutée des seniors maintenus ou
   sortis de l'emploi était comptée à la productivité moyenne [H, 1]. Par leur composition d'éducation (recensement
   2022, salaires relatifs EU KLEMS), les actifs occupés de 60-66 ans ont une qualité relative de **0,96** [D]
   (55-59 ans 0,94 ; 62-66 ans 0,97). Configuration **pF1** = pE8 + 0,96. Effet (2046, R2) : PIB Le Pen −4,45 → −4,40 %,
   Philippe +2,65 → +2,61 % ; dette ±0,3 point.
2. **Composition du travail dans la référence.** La contribution de l'éducation à la productivité (renouvellement des
   générations, structure d'éducation des jeunes générations figée à celle de 2022 [H]) passe de 0,17 pt/an (2025) à
   0,15 (2030), 0,09 (2035), 0,05 (2040), 0,02 (2046). La productivité de long terme du COR (0,7 %/an) est une
   hypothèse constante qui inclut implicitement cet effet. Variante **pF1_hc** : productivité de référence diminuée du
   ralentissement de l'effet de composition (écart cumulé ≈ 1,7 % en 2046). Résultat (R2, 2046) : PIB −0,4 %, chômage
   −0,2 pt, Z −0,3 point de PIB, dette −1,6 point ; programmes inchangés à ±0,3 point.
   **Lecture** : le PIB baisse bien moins que la productivité, car la référence R2 reste contrainte par la demande
   (chômage 9,6-9,8 % contre 7 % structurel) : moins de productivité, c'est plus d'emploi pour la même production. Ce
   résultat dépend de la fermeture (Z) et de l'écart persistant de la référence R2 (L2-D7d).

## Ce qui reste en forfaits de traduction (hypothèses provisoires)

Capital public (élasticité 0,08, Bom et Ligthart 2014), R&D (stock, délai), formation : effets de productivité calculés
dans la traduction des mesures en euros de 2025 (`simulateur/executer.py`), non recalculés par le moteur. Endogénéiser
ces stocks (accumulation à partir des flux simulés, y compris les coupes induites par les règles budgétaires) est le
prochain jalon du lot 2 (registre L2-F1).

## Tests

Non-régression p5 : 0,0. Identités comptables inchangées (résidus des variantes identiques à pE8 à 0,01 point près).

---

# L2-F1 — Capital productif endogène (M44, configuration pF2 ; 13 déc. 2026, après-midi)

Module `src/m44_capital.py`, mécanisme « capital_v1 » de M8 (crochet de fin d'année). Paramètres et sources en tête
du module. Trois stocks accumulés par le moteur, dans la référence et dans les variantes :

| Stock | Flux (moteur) | Délai | Dépréciation | Rendement | Remplace |
|---|---|---|---|---|---|
| Capital public | FBCF des APU : base 4,3 % du PIB × croissance des autres investissements + investissement public des mesures − coupes imposées par une règle | 2 ans | 4 %/an | élasticité 0,08 [L] ; congestion c = 0 (variante c = 1) | forfait de la traduction (retiré, m25) |
| R&D | 1,45 % du PIB de l'année (endogène à l'activité) + R&D additionnelle des mesures | 2 ans | 15 %/an | élasticité de la PGF 0,04 [L] | — (nouveau) |
| Enseignement | 18,8 % de la consommation publique en volume | 10 ans (scolarisation → emploi) | 1/40 par an | 0,3 [L, H transposition] | — (nouveau) |

L'écart de niveau de productivité à la référence entre dans `Exogenes.productivite` l'année suivante : il agit par le
moteur sur le potentiel, l'emploi, les salaires, les prix et, par le PIB, sur les recettes. Distinction courant /
investissement : seule la FBCF publique entre au stock de capital public ; la dépense d'enseignement est une dépense
courante qui forme un stock de capital humain. Interactions vérifiées : salaires réels, emploi et chômage réagissent
(tableaux ci-dessous). Effets de diffusion internationale de la R&D non représentés (hypothèse prudente).

Nouvel instrument de règle budgétaire : `investissement_public` (M23), coupe de la FBCF publique, pour tester les
restrictions d'investissement imposées par une règle.

## Résultats (R2, 2046 ; pF1 = forfaits, pF2 = stocks endogènes, pF2_cong = avec congestion)

| | PIB pF1 | PIB pF2 | PIB pF2_cong | Dette pF1 | Dette pF2 | Dette pF2_cong |
|---|---|---|---|---|---|---|
| Mélenchon | −3,42 % | −3,59 % | −3,33 % | +34,5 | +35,1 | +34,4 |
| Le Pen | −4,40 % | −4,59 % | −4,35 % | +22,8 | +22,8 | +22,0 |
| Philippe | +2,61 % | +2,58 % | +2,42 % | −5,2 | −5,1 | −5,0 |
| Conso. publique +1 pt | +0,53 % | +0,66 % | +0,64 % | +18,2 | +18,4 | +18,7 |

Décomposition Mélenchon (2046) : capital public +4,6 % (10 Md€/an d'investissement public) → +0,37 % de productivité ;
R&D −3,6 % (activité plus faible) → −0,14 % ; enseignement (stock d'il y a 10 ans) +0,8 % → +0,24 % ; total +0,46 %,
contre +0,65 % pour l'ancien forfait du seul investissement public. Le Pen : la baisse d'activité réduit la R&D et la
baisse de consommation publique réduit le capital éducatif : PIB −0,2 point de plus. Les effets sur la dette restent
inférieurs à 1 point : à l'horizon 2047, les stocks n'ont pas le temps de produire de gros écarts (délais, dépréciation).

## Restrictions d'investissement imposées par une règle budgétaire (pF2)

Même économie sous R2, l'effort porté par la consommation publique (30 % de l'effort) étant reporté sur
l'investissement public (nouvel instrument), simulée en variante de R2 (`l2f1b_regle_investissement_variante.py`) :

| | 2030 | 2036 | 2046 |
|---|---|---|---|
| Capital public | −1,5 % | −11,8 % | −44,0 % |
| Productivité (niveau) | −0,12 % | −0,93 % | −3,34 % |
| PIB | +0,31 % | −0,06 % | −0,95 % |
| Chômage | −0,27 pt | −0,40 pt | −0,86 pt |
| Prix | +0,07 % | +0,66 % | +1,79 % |
| Dette | +0,4 pt | +3,9 pts | **+18,4 pts** |

Couper l'investissement plutôt que la consommation publique ménage la demande à court terme (multiplicateur plus
faible, contenu en importations plus élevé), mais l'effort exigé par la règle passe de 6,5 à 7,5 points de PIB et la
perte de capital public (coupe de l'ordre de la moitié de la FBCF des APU en fin de période) réduit la productivité de
3,3 % en 2046 : la dette finit 18 points plus haute. Le chômage baisse parce que la production reste contrainte par la
demande (moins de productivité, plus d'emplois pour la même production) : effet de la fermeture, à lire avec L2-E1.
Avec les forfaits (pF1), la même coupe n'avait aucun effet sur la productivité.
