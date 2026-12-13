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
