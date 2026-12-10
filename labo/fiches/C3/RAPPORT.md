# Chantier C3 — Commerce extérieur et compétitivité (mécanisme « commerce_v1 », configuration pC3)

Consolidation C, étape 3 (11 déc. 2026). Mécanisme branché sur le cœur M8 par les crochets `dX` et `dM`
(`src/m40_commerce.py`) ; pC3 = pC1 + commerce_v1. Aucune modification de `m8_modele.py`, `m8_reference.py` ni
`m23_regimes.py`. Décision de Jean appliquée : le commerce extérieur dépend des exportations, des importations, de la
demande mondiale, des prix relatifs, de la compétitivité et des dépendances sectorielles ; il ne sert pas de variable
d'ajustement. Ce dernier point n'est **pas encore atteint dans la référence** : le calage de m8_reference ajuste encore
les exportations (§5.3, C3-04).

## 1. Résumé

1. **Exportations** : équation à correction d'erreur sur les parts de marché, avec une élasticité de long terme unitaire
   à la demande mondiale et une élasticité de −0,73 au prix relatif (Mésange 2017). Aucune relation de long terme n'est
   identifiable sur les données annuelles 1997-2019 : λ n'est jamais significatif, et le signe de η varie d'une
   spécification à l'autre. λ et η sont donc imposés ([H] et [L]) ; la dynamique et la tendance sont estimées
   conditionnellement [E]. En rétrosimulation 2000-2019, la RMSE passe de 5,0 % (cœur) à 3,9 %.
2. **Importations** : élasticité de long terme à la demande pondérée κ = 1 (au lieu de 1,37 : croissance équilibrée),
   élasticité-prix −0,35 [L Mésange]. L'estimation donne −0,27 (0,14), mais le résidu de long terme n'est pas stationnaire.
   La tendance de pénétration (1,35 %/an [E]) est amortie au-delà de 2025, avec une demi-vie de 10 ans [H]. En
   rétrosimulation, l'équation est **un peu moins bonne** que celle du cœur (RMSE 1,8 % contre 0,9 % sur 2000-2019).
3. **Référence** (pC3 calibrée sur ses propres équations, R0) : M/PIB en volume en 2046 passe de 0,75 (pC1) à 0,46,
   φ de 3,88 à 1,57, et le nombre de produits saturés par φ de 22 à 13. **Ce n'est pas zéro** : la saturation par produit
   demande un crochet dans `_leontief` (proposition P2). Le solde des biens et services de 2046 reste à −9,3 % du PIB,
   presque comme en pC1 (−9,2 %). Le cœur continue en effet de caler les exportations et l'investissement pour atteindre
   la croissance cible (+3,5 %/an chacun en moyenne sur 2032-2047), et c'est ce calage qui creusait M/PIB en pC1
   (Z2-05), plus que la tendance de pénétration.
4. **Chocs comparés à Mésange 2017** : pour la dépréciation, le profil des exportations est très proche de Mésange
   jusqu'à 5 ans. Pour la demande mondiale, le PIB réagit plus que dans pC1 mais deux fois moins que dans Mésange, et
   l'éviction par les prix reste trop faible. Pour la productivité, le PIB à 10 ans vaut +0,67 % (Mésange +0,61 %).
   Mais la balance commerciale réagit avec le **mauvais signe** (−0,3 pt contre +0,15 à +0,22 pt) : les importations
   suivent la demande que la fermeture Z ajoute.
5. **Programmes** (2046, R2) : Le Pen et Philippe changent peu. Mélenchon passe de −4,5 % à −5,4 % de PIB et de +13 à
   +29 pts de dette, sous l'effet de la perte de compétitivité-prix, désormais durable (prix +3 à +5 %).
   La part de Zdev dans l'effet sur le PIB en 2046 baisse pour Mélenchon (68 % → 56 %) et monte pour Philippe (33 % → 40 %).
6. **Bogue de cache signalé (bloquant pour toutes les pC\*)** : la clé de la référence calibrée ignore `mecanismes`.
   pC1 à pC5 réutilisent donc la calibration de p13. Un correctif local est appliqué dans les scripts C3 ; le correctif
   général est proposé dans `labo/propositions/C3_crochets.md` (P1).

## 2. Équations et paramètres

**Exportations** (crochet `dX`, remplace la forme en différences de M7) :

Δln X_t = a_x + β_x Δln DM_t + γ_x Δln RP_t + ecm(λ_x [ln X − ln DM − η_x ln RP]_{t−1}) + c_x h(t) + calage_x

avec RP = px / pw (prix des exportations / prix des importations de l'UE) et DM = importations de l'UE en volume (même
variable que le cœur). `ecm` est la fonction du cœur : l'écart à l'équilibre constaté fin 2025 est traité comme
durable (ancrage), comme pour toutes les équations à correction d'erreur de M8.

**Importations** (crochet `dM`, remplace l'équation agrégée du cœur ; la répartition par produit reste celle de M8 :
facteur commun φ sur les produits concurrents) :

Δln M_t = a_m + β_m Δln D_t + ε_m Δln(pm/p)_t + ecm(λ_m [ln M − ln D − η_m ln(pm/p)]_{t−1}) + c_m h(t) + calage_m + μ Δécart

D est la demande pondérée par les contenus en importations des emplois finals (M7.CONTENU_IMPORT, TES 2019 : C 0,13 ;
G 0,06 ; FBC 0,23 ; X 0,33), déjà calculée par le cœur.

**Tendances amorties** [H] : h(t) = t − 2010 jusqu'à T0 = 2025 (ancrage), puis h(t) = (T0 − 2010) + Σ_{k=1..t−T0} δ^k
avec δ = 0,5^(1/10). La vitesse de pénétration (et celle de la perte de parts de marché) est divisée par 2 tous les
10 ans, et le cumul est borné par τ δ/(1 − δ) ≈ 14,9 τ.

| Paramètre | Valeur | Étiquette | Source / méthode | Fourchette |
|---|---|---|---|---|
| η_x (prix, LT, exportations) | −0,73 | [L] | Mésange 2017, G2017/04 p. 78 (élasticités des exportations du secteur marchand : 0,05 / 0,27 / 0,47 / 0,66 / 0,73 en T, 1, 2, 5 ans, LT) | −0,56 [E, forme en différences] à −1,27 [L, FR-BDF tab. 4.6.20] |
| élasticité LT à DM | 1 | [L] | homogénéité statique (Mésange 2017 p. 77 ; FR-BDF éq. 70) | — |
| λ_x | −0,25 | [H] | non identifiée en annuel (t < 1,5, §3) ; forme libre −0,19 (t = −1,5) ; FR-BDF −0,15 par trimestre ≈ −0,48 par an | −0,15 à −0,48 |
| β_x, γ_x, a_x, c_x | 0,83 (0,09) ; −0,39 (0,18) ; −0,493 ; −0,0036 (0,0005) | [E cond.] | MCO 1997-2019, n = 23, σ = 2,0 %, à λ et η imposés ; tendance LT des parts de marché −1,44 %/an | — |
| κ (LT à D) | 1 | [L] | croissance équilibrée (Mésange 2017 p. 84 : 1,00 à LT ; FR-BDF éq. 74) ; le cœur estimait 1,37 | — |
| η_m (prix, LT, importations) | −0,35 | [L] | Mésange 2017 p. 84 (0,00 / −0,06 / −0,20 / −0,32 / −0,35) ; estimation κ = 1 1983-2019 : −0,27 (0,14), non cointégrée | −0,16 [E, M7] à −1,11 [L, FR-BDF hors énergie] |
| λ_m, β_m, ε_m, a_m, c_m | −0,176 (t = −2,8) ; 1,48 ; −0,14 ; 0,040 ; 0,0024 | [E cond.] | MCO 1983-2019, n = 37, σ = 1,1 %, à κ = 1 et η_m = −0,35 ; τ = 1,35 %/an | — |
| demi-vie des tendances | 10 ans | [H] | pénétration M/D : +2,3 %/an (1983-2000), +1,2 %/an (2000-2019), −0,3 %/an (2019-2024) [D] | 5 à 20 ans ; aucune (variante) |

Mésange 2017 (Insee G2017/04, https://www.insee.fr/fr/statistiques/2848300) et FR-BDF (Lemoine et al., 2019, Banque de
France WP 736) ont été relus dans cette session, et les valeurs ci-dessus en sont tirées.

## 3. Estimations (labo/fiches/C3/c3_estimation.py → resultats/c3_estimation.md, .json)

Données : comptes nationaux annuels de l'Insee (base 2020, `m7_series.macro`). Demande mondiale : importations de
l'UE en volume (1995-) ou demande mondiale adressée du FMI (1982-, `m7_series.demande_mondiale_adressee`). Prix des
concurrents : prix des importations de l'UE (1995-). Variante longue : prix des importations françaises. Les comptes
trimestriels ne sont pas dans le dépôt et n'ont pas été téléchargés (budget de temps), d'où des échantillons courts.

- **Exportations, ECM libre** (X1-X7) : λ est compris entre −0,11 et +0,14 et n'est jamais significatif (|t| < 1,5) ;
  η de long terme prend toutes les valeurs (de −1,4 à +3,1). Avec η imposé (−0,4 à −1,0, trois échantillons), λ reste
  entre −0,02 et −0,06 (|t| < 0,6). **Conclusion : la relation de long terme n'est pas identifiée sur données annuelles.**
  L'élasticité de court terme au prix est robuste (−0,47 à −0,65, t = −2,2 à −3,1), tout comme l'élasticité de court
  terme à la demande (0,69 à 0,81).
- **Importations** : la spécification du cœur (κ libre) donne κ = 1,37, η = −0,16 et τ = 0,58 %/an. Avec κ = 1 :
  sur 1983-2019, λ = −0,20 (t = −3,0), η = −0,27 (0,14), τ = 1,45 %/an ; sur 1997-2019, η = −0,53 (0,41) ; sur
  1983-2024 (avec indicatrices 2020-2021), η = −0,68 (0,48). Le résidu de long terme n'est jamais stationnaire (ADF > −1,3).
  **L'estimation est jugée non concluante**, d'où −0,35 [L], qui se situe à l'intérieur de l'intervalle estimé.

## 4. Rétrosimulation dynamique hors cœur (c3_rétrosimulation.py → resultats/c3_retrosimulation.md)

Simulation dynamique à demande, prix et demande mondiale observés, sans terme de calage.

| Période | Équations | X : RMSE / écart final | M : RMSE / écart final |
|---|---|---|---|
| 2000-2019 | commerce_v1 | 3,9 % / −1,6 % | 1,8 % / +1,7 % |
| 2000-2019 | cœur M7 | 5,0 % / +5,3 % | 0,9 % / +1,9 % |
| 2010-2019 | commerce_v1 | 2,7 % / −2,0 % | 1,1 % / +2,1 % |
| 2010-2019 | cœur M7 | 4,0 % / −3,0 % | 1,0 % / +1,9 % |

Hors échantillon (2022-2024, départ 2021) : X −0,4 / −3,8 / −5,8 % ; M −1,1 / +2,4 / +6,0 %. La pénétration a reculé
depuis 2019, ce que la tendance (même amortie) ne reproduit pas. **Les importations rétrosimulées sont moins bonnes
que celles du cœur** : c'est le coût des contraintes κ = 1 et η = −0,35.

## 5. Effets sur la référence (c3_reference.py → resultats/c3_reference.md)

pC1 et pC3 sont chacune calibrées sur leurs propres équations (correctif de cache local, §9). Les années 2023-2025
sont reproduites (2025 : M/PIB 0,340 et X/PIB 0,348 dans les deux cas).

| R0 | M/PIB vol. 2036 / 2046 | X/PIB vol. 2046 | solde B&S % PIB 2046 | solde extérieur % PIB 2046 | φ 2046 | produits saturés par φ 2046 |
|---|---|---|---|---|---|---|
| pC1 | 0,47 / 0,75 | 0,72 | −9,2 | −12,0 | 3,88 | 22 |
| pC3 | 0,44 / 0,46 | 0,42 | −9,3 | −12,0 | 1,57 | 13 |
| pC3, demi-vie 5 ans | 0,42 / 0,42 | 0,39 | −6,9 | −9,6 | 1,31 | 10 |
| pC3, demi-vie 20 ans | 0,45 / 0,51 | 0,44 | −11,7 | −14,5 | 1,89 | 15 |
| pC3, sans amortissement (extrapolation linéaire) | 0,47 / 0,60 | 0,50 | −16,5 | −19,3 | 2,57 | 20 |

(R2 : M/PIB 0,47 en 2046, φ 1,60, solde extérieur −10,3 %.) M/PIB observé : 0,24 (2000), 0,34 (2019). La tendance
2000-2019 prolongée donne environ 0,48 en 2046 ; le critère de Z2 était ≤ 0,45. **pC3 est dans la zone plausible
(0,46-0,47) sans être sous le seuil de 0,45** ; c'est la variante à demi-vie de 5 ans qui y passe (0,42).

### 5.1 Ce qui faisait monter M/PIB à 0,67-0,75 (Z2-05)

Ce n'était pas d'abord la tendance de pénétration. Le calage de la référence (`m8_reference.caler`, après 2025)
ajoute +1,6 × l'écart de croissance du PIB aux taux de croissance des exportations **et** de l'investissement, soit
+0,58 en log cumulé sur 2032-2047 (+3,5 %/an) dans pC1 comme dans pC3. Dans la forme en différences du cœur, ce terme
se cumule : X/PIB passe de 0,35 à 0,72 et, avec un contenu en importations de 0,33, porte M/PIB. Dans pC3, la
correction d'erreur ramène les exportations vers leur part de marché d'équilibre (X/PIB 0,42), et le calage ne
déplace plus qu'un écart stationnaire (≈ 3,5 % / 0,25 = 14 % au-dessus de l'équilibre).

### 5.2 Solde extérieur

Le solde des biens et services (px X − pm M) passe de −0,3 % du PIB (2025) à −9,3 % (2046) en pC3 (pC1 : −9,2 %).
Les revenus primaires passent de +3,0 % à −2,7 % du PIB (intérêts de la dette publique versés aux non-résidents, C1).
Le déficit commercial de la référence vient de la demande intérieure poussée par le calage de l'investissement
(+3,5 %/an) et du contenu en importations de cette FBCF (0,23), alors que les exportations suivent désormais la demande
mondiale. Le solde extérieur de référence n'est donc **pas** plausible (−10 à −12 % du PIB en 2046). Le mécanisme C3
n'y suffit pas : il faut revoir le calage de la référence (proposition P3, C3-04).

### 5.3 Saturation par produit

Avec φ = 1,57, 13 produits concurrents deviennent entièrement importés pour au moins un emploi final : textile (C13-15),
pharmacie (C21), caoutchouc et plastiques (C22), métallurgie (C24), produits métalliques (C25), électronique (C26),
équipements électriques (C27), machines (C28), automobile (C29), autres matériels de transport (C30), meubles et
autres (C31-32), transport par eau (H50), entreposage et services auxiliaires (H52 : part de base 0,75 dans un emploi).
Chimie (C20) atteint 0,97. Le cœur applique un facteur φ linéaire écrêté à 1 : l'équation agrégée ne peut pas l'empêcher.
Contrôle hors cœur (c3_dependances.py) : la forme logistique s φ / (1 − s + s φ), au même total d'importations, ne
sature **aucun** produit (pC3 : φ' = 2,12, part maximale 0,975 ; 5 produits ≥ 0,95), alors que la forme linéaire en
sature 11 (dernière année simulée). Il manque un crochet dans `_leontief` (proposition P2) ; le test xfail strict
`test_integration_aucun_produit_sature_par_phi` le documente.

## 6. Chocs simples (c3_chocs.py → resultats/c3_chocs.md ; R0, choc permanent à partir de 2027)

Z neutralisé : `fermeture_variantes = "aucune"` sur l'environnement pC3, avec la même référence calibrée (option hors
clé du cache). **Écart à la mission** : la recette « `CONFIGURATIONS["pZ0"]()` puis mécanisme » aurait donné p13 +
commerce_v1, sans les corrections de C1, et aurait demandé une calibration de plus ; la recette retenue isole Z sur
la même référence pC3.

Horizons 1, 2, 3, 5, 10 et 20 ans (2027-2046) ; Mésange : 1, 2, 3, 5, 10 ans et long terme.

**Demande mondiale +1 %**

| | PIB | X | M | prix conso | balance (pt) |
|---|---|---|---|---|---|
| pC1, Z actif | 0,10 / 0,11 / 0,11 / 0,09 / 0,05 / −0,02 | 0,73 → 0,66 | 0,54 → 0,52 | −0,03 → 0,03 | 0,06 → 0,19 |
| pC3, Z actif | 0,12 / 0,14 / 0,15 / 0,16 / 0,13 / 0,02 | 0,84 / 0,88 / 0,91 / 0,94 / 0,92 / 0,89 | 0,62 → 0,38 | −0,03 → 0,15 | 0,07 → 0,42 |
| pC3, Z = 0 | 0,12 / 0,14 / 0,16 / 0,19 / 0,22 / 0,16 | 0,84 → 0,82 | 0,62 → 0,56 | −0,03 → 0,25 | 0,07 → 0,42 |
| Mésange 2017 | 0,27 / 0,32 / 0,31 / 0,26 / 0,17 / 0,05 | 0,72 / 0,73 / 0,69 / 0,61 / 0,49 / 0,33 | 0,42 → 0,38 | 0,06 → 0,87 | 0,08 → 0,00 |

Les exportations convergent vers l'élasticité unitaire, comme prévu. Mais les prix ne montent que de 0,15 % (contre
0,87 % dans Mésange) : l'éviction par la compétitivité ne joue presque pas, et la balance reste excédentaire
(+0,4 pt contre 0 pour Mésange). Le PIB réagit deux fois moins que dans Mésange : la fuite par les importations est
plus forte (β_m = 1,48 sur une demande qui inclut les exportations, avec un contenu de 0,33). Le retour du PIB vers 0
à 20 ans est dû à Zdev (−0,21 % du PIB) et non aux prix.

**Dépréciation de 10 % de l'euro** (mise en œuvre de Mésange : prix des concurrents à l'export +5,9 %, prix
d'importation +4,1 %)

| | PIB | X | M | prix conso | balance (pt) |
|---|---|---|---|---|---|
| pC1, Z actif | 0,31 / 0,37 / 0,34 / 0,24 / 0,10 / −0,02 | 3,00 / 2,68 / 2,45 / 2,14 / 1,72 / 1,24 | 1,72 → 0,71 | 0,57 → 3,73 | −0,07 / −0,25 / … / −0,07 |
| pC3, Z actif | 0,18 / 0,33 / 0,41 / 0,51 / 0,49 / 0,00 | 1,94 / 2,18 / 2,32 / 2,42 / 2,14 / 1,52 | 0,88 → 0,00 | 0,60 / 1,15 / 1,58 / 2,14 / 3,05 / 3,82 | −0,14 / −0,27 / −0,27 / −0,13 / 0,31 / 0,73 |
| pC3, Z = 0 | 0,18 / 0,33 / 0,43 / 0,57 / 0,72 / 0,41 | 1,94 → 1,34 | 0,88 → 0,50 | 0,60 → 4,10 | −0,14 → 0,74 |
| Mésange 2017 | 0,48 / 0,96 / 1,36 / 1,39 / 0,99 / 0,02 | 1,33 / 2,15 / 2,37 / 2,31 / 1,76 / 0,47 | 0,38 / 0,65 / 1,14 / 1,07 / 0,74 / 0,29 | 0,58 / 1,04 / 1,46 / 2,25 / 3,26 / 5,14 | 0,09 / 0,25 / 0,21 / 0,28 / 0,24 / 0,04 |

Les exportations de pC3 suivent Mésange jusqu'à 5 ans ; pC1 surréagissait la première année (3,0 contre 1,3), faute
de dynamique d'ajustement. Les prix à la consommation sont proches de Mésange jusqu'à 10 ans. **Écarts restants** :
(i) la balance est négative pendant 5 ans (Mésange : positive dès la première année). La hausse du prix des
importations pèse sur la valeur importée, et les volumes importés montent au lieu de baisser (+0,9 % la première
année), parce que le prix relatif des importations (pm/p) ne monte que de 4,1 − 0,6 % et que la demande augmente ;
(ii) le PIB réagit 2,5 fois moins que dans Mésange, car le multiplicateur domestique est plus faible (même constat
que Z2).

**Productivité +1 %** (choc d'efficience, p9 et après)

| | PIB | X | M | prix conso | balance (pt) | Zdev (% PIB) |
|---|---|---|---|---|---|---|
| pC1, Z actif | 0,01 / 0,08 / 0,19 / 0,37 / 0,53 / 0,54 | 0,12 → 0,17 | 0,04 → 0,65 | −0,14 → −0,23 | −0,05 → −0,81 | 0,67 |
| pC3, Z actif | 0,00 / 0,08 / 0,20 / 0,41 / 0,67 / 0,69 | 0,08 / 0,14 / 0,19 / 0,25 / 0,28 / 0,20 | 0,00 → 0,46 | −0,14 → −0,24 | −0,06 → −0,30 | 0,49 |
| pC3, Z = 0 | 0,00 / 0,04 / 0,11 / 0,23 / 0,40 / 0,47 | 0,08 → 0,32 | 0,00 → 0,18 | −0,14 → −0,43 | −0,06 → −0,36 | 0 |
| Mésange 2017 | 0,04 / 0,15 / 0,27 / 0,43 / 0,61 / 0,89 | 0,04 / 0,16 / 0,29 / 0,46 / 0,70 / 1,09 | 0,03 → 0,28 | −0,09 → −1,49 | 0,01 → 0,22 | — |

Le PIB est proche de Mésange à 5-10 ans, mais en partie grâce à Zdev (+0,49 % du PIB à 20 ans). Les exportations
réagissent trop peu (0,28 contre 0,70 à 10 ans) parce que les prix baissent trop peu (−0,4 contre −0,9). La balance
a le **mauvais signe** : les importations suivent la demande ajoutée par Z.

**Part de Zdev** (écart Z actif − Z = 0 sur le PIB) : demande mondiale −0,09 pt à 10 ans (le retour vers 0 à 20 ans est
entièrement dû à Z) ; dépréciation −0,23 pt à 10 ans et −0,41 à 20 ans ; productivité +0,27 pt (40 % de l'effet) à
10 ans et +0,22 (32 %) à 20 ans, contre +0,24 (44 %) en pC1. Z remplace l'éviction par les prix (salaires et
prix → compétitivité), qui reste trop faible dans le cœur. Commerce_v1 ne fait qu'installer le canal de la
compétitivité ; il faudra en revoir la vitesse dans le bloc prix-salaires (C2, C5).

## 7. Programmes (c3_chocs.py programmes → resultats/c3_programmes.md ; R2 centrale, effort de la référence imposé)

| 2046 | PIB % | dette pt | solde ext. pt | X % | M % | Zdev % PIB | part de Zdev dans le PIB |
|---|---|---|---|---|---|---|---|
| Mélenchon pC1 / pC3 | −4,46 / −5,44 | +13,3 / +28,6 | +3,94 / +0,63 | −1,5 / −2,0 | −3,0 / −1,1 | −7,5 / −6,4 | 68 % / 56 % |
| Le Pen pC1 / pC3 | −3,14 / −3,32 | +16,8 / +17,3 | +0,05 / −0,09 | +0,1 / +0,2 | −0,9 / −1,2 | −0,4 / −0,4 | 7 % / 9 % |
| Philippe pC1 / pC3 | +1,28 / +1,61 | +13,1 / +13,0 | −1,14 / −1,01 | 0,0 / +0,1 | +0,7 / +1,0 | +1,0 / +1,1 | 33 % / 40 % |

Lecture de Mélenchon : le niveau des prix monte de 3 à 5 %. Avec commerce_v1, la perte de compétitivité-prix agit
durablement (η_x = −0,73, η_m = −0,35) : les exportations reculent davantage et les importations se substituent à la
production intérieure (M −1,1 % au lieu de −3,0 %). Le solde extérieur ne s'améliore plus que de 0,6 pt, au lieu de
3,9 pt quand Z comprimait la demande importée. Le PIB et les recettes baissent davantage, d'où la dette. Z = 0 :
Mélenchon −2,4 % de PIB et −23 pts de dette (pC1 : −1,4 % et −34 pts). L'écart entre Z actif et Z = 0 sur la dette
(52 pts) mesure la fragilité de ce résultat.

## 8. Cohérence avec le module énergie-industrie (M38, M39 ; c3_dependances.py)

- Les produits énergétiques (CPA_B, CPA_C19, CPA_D) sont **non concurrents** dans M8 : φ ne s'y applique pas, et
  leurs parts importées restent celles du TES (CPA_C19 : 0,55 de la demande finale ; contenu total en importations de
  M39 : 0,79). Les chocs de prix de l'énergie importée (M38, M39 `_multiplier_pm`) n'entrent donc pas dans le prix
  relatif des importations concurrentes (pm_nc) : ils ne déclenchent pas de substitution en volume, ce qui est
  cohérent avec la faible élasticité-prix de l'énergie (FR-BDF : −0,16). Ils passent par les prix de production et
  d'exportation et réduisent les exportations (η_x), mécanisme décrit par FR-BDF (variante prix de l'énergie : « the export price strongly depends on the import price »).
- Réindustrialisation (M39 `traduire`) : `phi_impose` reprend le φ de la référence et court-circuite l'équation
  agrégée des importations. Dans ces variantes, l'effet de la compétitivité-prix sur les importations de commerce_v1 est
  inactif. Le φ de référence repris est celui de pC3 (1,57 en 2046 au lieu de 3,88), ce qui réduit fortement
  l'écrêtage des produits ciblés.
- Les dépendances sectorielles (parts importées par produit et par emploi, TES 2022 de M5) restent celles du cœur.
  L'équation agrégée ne fixe que leur facteur commun φ. Pour aller plus loin, il faudrait des élasticités par produit
  (Armington, ThreeME [NV]), qui ne sont pas faites.

## 9. Validation, tests et non-régression

- (a) Rétrosimulation : §4.
- (b) Chocs et programmes : §6-7.
- (c) `labo/fiches/C/c1_comptable.py pC1 pC3` a été lancé par `labo/fiches/C3/c3_c1_comptable.py`, qui applique le
  correctif local de la clé du cache (sinon pC3 serait simulée avec le calage de p13) → `labo/fiches/C/resultats/c1_pC1_pC3.md`.
  Les deux seuls écarts notables : consommation publique +1 pt de PIB, PIB 2046 −0,44 % en pC3 contre −0,01 % en pC1 ;
  population active −1 %, dette 2046 +1,35 contre −1,97. Les deux viennent de la sur-correction de Zdev (−1,9 % du
  PIB pour un choc de +1 %), qui précède C3 (Z2-01).
- (d) `python3 labo/reference/non_regression.py comparer v40_lot0 p5` : écart relatif maximal 0,0 (384 valeurs).
  `pytest tests/test_lot0.py tests/test_non_regression_programmes.py` : 7 tests passent.
- `tests/test_C3_commerce.py` : 10 tests passent et 1 est en xfail strict. Couverture : non-régression (mécanisme
  inactif par défaut, `_crochet` identique) ; élasticités de long terme (X : demande 1, prix 0,73 ; M : demande 1,
  prix −0,35) et de court terme ; signes ; monotonie ; amortissement (borne, demi-vie, contrôle sans amortissement) ;
  conformité des coefficients au JSON des estimations ; ordres de grandeur de la littérature ; intégration (années
  2023-2025 reproduites, M/PIB 2046 < 0,50, φ hors butée) ; xfail strict : produits saturés par φ (C3-03).

**Cache (C3-05, bloquant pour pC1-pC5)** : `m8_reference.compte_reference` exclut de la clé du cache toute clé de
`SPEC_DEFAUTS_V2`, quelle que soit sa valeur. p13, pC1, …, pC5 partagent donc `compte_reference_2022_2047_1630515c.pkl`.
La première exécution de C3 a ainsi produit une référence pC3 fausse (2025 : M/PIB 0,313 au lieu de 0,340). Les
scripts C3 (`c3_reference.py`) appliquent dans leur seul processus le correctif proposé (P1) : les trois clés de la
consolidation entrent dans la clé lorsqu'elles quittent leur défaut, et les clés de p4-p13 restent inchangées. Fichiers
créés : `outputs/compte_reference_2022_2047_9fda2747.pkl` (pC1) et `…_aba84ff3.pkl` (pC3), plus un fichier par variante
de sensibilité. **Les résultats pC2 et pC4 de C2 et C4 obtenus avec `c1_comptable.py` sans correctif sont concernés**,
tout comme ceux de C1 (pC1 simulée avec le calage de p13 ; effet faible). Toute modification de `m40_commerce.py`
impose `c3_reference.py --recalibrer`.

## 10. Limites

1. La relation de long terme des exportations n'est pas identifiée sur données annuelles : η_x et λ_x sont imposés
   ([L], [H]). Il faudrait une estimation trimestrielle (comptes trimestriels de l'Insee, prix des concurrents de
   l'OCDE ou de la BCE), non faite ici.
2. η_m = −0,35 est imposé ; la rétrosimulation des importations est moins bonne que celle du cœur, et la baisse de la
   pénétration depuis 2019 n'est pas reproduite.
3. La demi-vie de 10 ans des tendances est une hypothèse [H], et les résultats y sont très sensibles : M/PIB 2046 vaut
   0,42 (5 ans), 0,46 (10 ans), 0,51 (20 ans) et 0,60 sans amortissement ; le solde des biens et services vaut
   −6,9, −9,3, −11,7 et −16,5 % du PIB (resultats/c3_sensibilite.md et c3_sensibilite_demi_vie_5.md). Le choix a été fait avant le calcul et n'a pas été ajusté sur le résultat.
4. La référence reste pilotée par le calage (exportations et investissement +3,5 %/an après 2031) : la décision « le
   commerce n'est pas une variable d'ajustement » n'est appliquée qu'aux variantes. Le solde extérieur de référence
   (−10 à −12 % du PIB en 2046) n'est pas plausible (P3, C3-04).
5. Saturation par produit non résolue sans crochet (P2, C3-03).
6. Les réponses de prix trop faibles du cœur (bloc prix-salaires) limitent l'éviction par la compétitivité : les profils
   de long terme (demande mondiale, productivité) restent pilotés par Z, et la balance a le mauvais signe pour la
   productivité.
7. Le prix des concurrents à l'export est approché par le prix des importations de l'UE (pas de prix des concurrents à
   l'export ni de correction pour les émergents comme dans Mésange) ; la demande mondiale est celle de l'UE (variante
   FMI testée en estimation seulement).

## 11. Fichiers créés ou modifiés

- `src/m40_commerce.py` (modifié : mécanisme commerce_v1, paramètres documentés, rétrosimulation hors cœur)
- `tests/test_C3_commerce.py` (créé)
- `labo/fiches/C3/RAPPORT.md` (ce fichier)
- `labo/fiches/C3/c3_estimation.py`, `c3_retrosimulation.py`, `c3_reference.py`, `c3_chocs.py`, `c3_dependances.py`,
  `c3_sensibilite.py`, `c3_c1_comptable.py` (créés)
- `labo/fiches/C3/resultats/` : `c3_estimation.{md,json}`, `c3_retrosimulation.md`, `c3_reference.{md,csv,log}`,
  `c3_chocs.{md,csv,log}`, `c3_programmes.{md,csv,log}`, `c3_dependances.{md,log}`, `c3_sensibilite.{md,log}`, `c3_sensibilite_demi_vie_5.md`,
  `c3_c1.log`, `cache_pC3.txt`
- `labo/fiches/C/resultats/c1_pC1_pC3.{md,csv}` (sortie de c1_comptable.py, mandatée)
- `labo/propositions/C3_crochets.md` (P1 cache, P2 crochet des parts importées, P3 calage de la référence)
- `labo/propositions/registre_C3.yaml` (C3-01 à C3-05)
- `outputs/compte_reference_2022_2047_9fda2747.pkl` (pC1), `…_aba84ff3.pkl` (pC3) et les fichiers des variantes de
  sensibilité (caches de calibration ; aucun fichier de cache existant n'a été modifié ni supprimé)
