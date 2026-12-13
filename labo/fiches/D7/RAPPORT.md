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

## 3. Cohérence comptable

### Constat de départ (pE3)

Identité vérifiée : capacités de financement des ménages + sociétés non financières (S11) + sociétés financières (S12,
intérêts supplémentaires) + APU = solde extérieur. Trois défauts :

1. **Erreur de signe dans l'outil de contrôle** (`c_commun.residu_s12`, 11 déc.) : le terme S12 était soustrait au lieu
   d'être ajouté. Les résidus publiés dans `D4/SYNTHESE_E.md` (−1,2 et 5,9 points) étaient faux ; les bons chiffres
   pE3 sont +3,6 (R2) et +8,7 (RD) en 2046, soit, ancrés sur 2025, +4,4 et +9,5. Corrigé.
2. **La demande de fermeture Z n'est rattachée à aucun secteur** dans la référence : le résidu suit Z presque point
   pour point (R2 : Z 4,1 % du PIB, résidu +4,4 ; RD : 8,8 et +9,5 ; R0 : 0,2 et +0,6).
3. **Le solde extérieur de base est surestimé d'environ 3 points de PIB** : le modèle ignore les revenus secondaires
   nets versés au reste du monde (B6G − B5G : −1,7 % du PIB en 2023-2025) et garde le niveau 2022 des revenus primaires
   (3,1 % contre 1,7-2,2 % observés en 2023-2025). Simulé 2025 : +2,7 % ; observé (capacité de financement de la nation,
   Eurostat) : −0,3 %.

### Corrections

| Configuration | Contenu |
|---|---|
| pE5 | pE3 + toute la fermeture attribuée aux secteurs (60 % consommation, 40 % FBCF, référence comprise) + comptes extérieurs v2 |
| **pE6** | comme pE5, mais toute la fermeture en consommation des ménages |

`comptes_exterieurs = "v2"` : revenus secondaires (−1,73 % du PIB) et correction du niveau des revenus primaires
(−1,21 point), constants en part du PIB, mesurés sur 2023-2025 [D, Eurostat nasa_10_nf_tr]. Comptabilité seulement : ces
flux n'entrent dans aucune équation.

**pE5 est écartée** : la part FBCF de Z crée du capital productif, donc du potentiel, donc davantage de Z (Z de
référence R2 2046 : 6,5 % du PIB contre 4,1 %) ; l'attribution modifie la trajectoire réelle, ce qui n'est pas le but.
pE6 attribue Z à la consommation (financée par l'épargne des ménages) : trajectoire réelle identique à pE3.

### Résultat (pE6, résidu ancré sur 2025, points de PIB)

| | 2027 | 2030 | 2036 | 2040 | 2046 |
|---|---|---|---|---|---|
| R0 | 0,9 | 0,8 | 0,8 | 0,6 | 0,3 |
| R2 | 0,9 | 0,9 | 0,7 | 0,3 | −0,1 |
| RD | 0,9 | 1,0 | 0,8 | 0,4 | −0,5 |
| Mélenchon (R2) | 1,0 | 3,1 | 3,5 | 3,3 | 2,8 |

Écarts statistiques de base (modèle − observé, moyenne 2023-2025, % du PIB) : ménages −0,8 ; S11 +1,3 ; S12 +1,2 ;
APU 0,0 ; nation +0,3 (pE6). Ils sont tenus constants (convention [A]) ; le saut d'environ 0,9 point entre 2025 et 2027
correspond à la fin du calage sur les années observées.

**Bouclage obtenu pour la référence** (résidu < 1 point sur toute la période, R0, R2 et RD). **Reste un écart propre au
programme Mélenchon** (≈ +3 points de PIB de 2030 à 2046) : une partie des flux de ses mesures n'a pas de contrepartie
sectorielle complète. Il était auparavant masqué par Z non attribué (de signe opposé). À tracer mesure par mesure
(L2-D7c).

### Ce que la réconciliation révèle

Attribuer Z aux ménages rend visible ce que la référence suppose : sous R2, la capacité de financement des ménages
passe de +4,7 % du PIB (2027) à −0,4 % (2046) ; sous RD, à −6,0 %. La règle d'or n'est tenable, dans le modèle, qu'avec
une demande privée inexpliquée équivalente à 8,8 % du PIB financée par désépargne. Cette référence RD n'est pas
crédible en l'état : c'est un résultat, pas un défaut à masquer.

### Stocks et flux

- Dette publique : la variation de la dette égale le besoin de financement à 0,0 point près chaque année.
- Dette des sociétés (S11) : écart constant de 1,3 à 2,6 points de PIB par an entre la variation de dette et le besoin
  de financement (financement par actions et autres passifs non modélisés) ; à documenter, pas de dérive.
- PEN : ancrée à −29,6 % du PIB fin 2025 (Banque de France, rapport 2025), cumul du solde extérieur corrigé, sans effets
  de valorisation. pE6 R2 : −36 % (2030), −63 % (2036), −112 % (2046). Hors dette publique détenue par les non-résidents
  (50 %), la position passe de +30 % à −6 %.
- **Lacune** : les revenus primaires ne tiennent compte que des intérêts de la dette publique détenue à l'étranger ;
  la dégradation de la position hors dette publique (−36 points de PIB) n'a pas de coût en revenus (≈ −1 point de PIB
  en 2046 à 3 %). Les flux extérieurs n'entrant dans aucune équation, l'effet porterait sur la comptabilité, pas sur
  les résultats des programmes (L2-E3, ouvert).

## 4. Z dans la référence

- R0 : Z ≈ 0,2-0,3 % du PIB ; la référence sans règle est calée sur le FMI puis sur la croissance potentielle et le
  chômage structurel (7 %), Z n'y joue presque aucun rôle.
- R2 et RD : Z compense une part croissante de l'effet récessif de l'effort budgétaire (R2 2046 : Z 4,1 % pour un
  effort de 6,5 % ; RD : 8,8 % pour 15,2 %, soit environ 60 %). Empiriquement, une consolidation est en partie
  compensée par la baisse des taux (prime souveraine, modélisée), le change et la confiance (non modélisés) ;
  Z représente ces derniers canaux et leur excès éventuel.
- Décomposition plus fine : à faire en remplaçant progressivement Z par ces canaux explicites (L2-E1).

## 5. Comparaison pour les trois vitesses de rappel (pE6)

pE6 = pE3 + comptes bouclés (fermeture attribuée à la consommation des ménages, comptes extérieurs v2). L'attribution
n'est pas neutre : la consommation de fermeture réduit le patrimoine financier des ménages (m42), donc, par l'effet de
richesse, la consommation future ; dette de référence R2 2046 : 211,6 % (pE6) contre 208,5 % (pE3). Effet sur les
programmes : ≤ 3,4 points de dette.

Dette, écart à la référence (points de PIB). Entre parenthèses : 2036.

| | ρ 0,10 | **ρ 0,20** | ρ 0,35 | sans Z |
|---|---|---|---|---|
| Mélenchon R2 | −0,1 (−10,9) | **+19,7 (−1,7)** | +33,4 (+8,4) | −39,2 (−22,4) |
| Mélenchon RD | +0,5 | **+20,1** | +33,8 | −37,5 |
| Le Pen R2 | +20,8 (+9,1) | **+25,0 (+9,9)** | +28,8 (+11,0) | +14,5 (+8,3) |
| Le Pen RD | +20,6 | **+24,5** | +28,0 | +14,8 |
| Philippe R2 | +7,7 (+6,7) | **−0,7 (+3,8)** | −6,8 (+0,4) | +23,4 (+10,2) |
| Philippe RD | +7,5 | **−0,5** | −6,5 | +22,3 |
| Philippe alternative R2 | −7,5 | **−17,6** | −24,9 | +12,0 |
| Conso. publique +1 pt PIB | +11,0 | **+15,1** | +17,7 | +2,8 |
| Demande mondiale +1 % | −3,5 | **−2,5** | −1,7 | −5,1 |
| Productivité +1 % | +0,1 | **−2,2** | −3,8 | +4,7 |
| Population active −1 % | −0,6 | **+4,7** | +7,7 | −11,4 |

PIB 2046 (ρ 0,10 / 0,20 / 0,35) : Mélenchon −3,4 / −3,6 / −3,2 % ; Le Pen −4,1 / −4,5 / −4,7 % ; Philippe +2,5 / +2,8 /
+2,6 %. Prix à la consommation : Mélenchon +3,7 / +2,5 / +1,9 % ; Philippe −0,8 / −0,2 / +0,2 %. Chômage : Mélenchon
+1,6 / +2,0 / +1,8 pt ; Le Pen −0,6 / −0,4 / −0,2 ; Philippe +1,2 / +0,9 / +0,9.

Lecture des incertitudes :
- Le **classement** des programmes sur la dette 2046 change avec ρ : à ρ 0,10, Mélenchon (−0,1) est devant Philippe
  (+7,7) ; à ρ 0,20 et 0,35, l'ordre s'inverse. Le Pen est le plus coûteux pour la dette dans les trois cas sauf sans Z.
- Les effets en **PIB réel** sont peu sensibles à ρ (±0,4 point) ; la sensibilité porte sur les prix et la dette.
- En **2036**, les écarts sont plus faibles et l'ordre Mélenchon / Philippe ne s'inverse qu'à ρ 0,35.
- R2 et RD donnent des résultats très proches (< 1 point).

## 6. Statut de pE3 / pE6

**Non validée.** Contrôles satisfaits : régularité en ρ (pas de seuil), identité de la dette publique, bouclage de la
référence (< 1 point), niveau du solde extérieur de base. Contrôles non satisfaits :

1. écart comptable propre au programme Mélenchon (≈ +3 points de PIB, L2-D7c) ;
2. revenus de la PEN hors dette publique absents (L2-E3) ;
3. référence RD reposant sur une désépargne des ménages de 6 % du PIB en 2046 (Z) ;
4. ρ non identifié de façon unique (L2-E1) : il gouverne le signe relatif des résultats Mélenchon / Philippe.
