# V2-01 — Rôle du supplément Z et fermeture explicite (29/11/2026)

Script : `v201_fermetures.py` ; résultats : `resultats/v201_fermetures.csv`. Configuration p5, R2 figé.

## 1. Pourquoi Z domine

Sans Z, après un choc d'actifs de −1 %, le chômage reste à −0,8 point pendant 19 ans et 13 % seulement du choc est
absorbé. Le mécanisme de rééquilibrage par les prix est trop faible :
- la baisse du chômage relève les salaires réels (+1,1 % à 19 ans), ce qui soutient la consommation (élasticité de court
  terme au revenu de 0,85) ;
- la perte de compétitivité réduit peu la demande : l'élasticité-prix de long terme des importations, estimée en M7, est
  de 0,16, et celle des exportations de −0,59 ;
- la demande intérieure du modèle est « tirée par les salaires » plus que la demande extérieure n'est freinée par les
  prix : la boucle salaires-prix n'est donc pas stabilisante.

Z (supplément de demande proportionnel à l'écart de chômage cumulé) remplace ces canaux. **Z masque donc une faiblesse
structurelle** : il comble l'absence de contrainte d'offre explicite, liée surtout aux faibles élasticités-prix du
commerce et à l'absence d'effet des capacités sur les échanges. Ce n'est pas un mécanisme économique identifié.

## 2. Fermeture explicite testée (sans aucun terme de bouclage)

PIB normalisé à 5 / 10 / 19 ans ; absorption du choc d'actifs à 19 ans.

| Fermeture | Population active −1 % (PIB) | Absorption 19 ans | Cotisations (PIB / 1 pt PIB) |
|---|---|---|---|
| Z (p5 central) | 0,46 / 0,74 / 0,89 | 73 % | 1,22 / 1,30 / 1,21 |
| sans Z, canaux estimés | 0,12 / 0,18 / 0,17 | 13 % | 0,80 / 0,76 / 0,60 |
| sans Z, élasticités du commerce relevées (X −1,0 ; M 0,6) | 0,23 / 0,49 / 0,24 | 38 % | 1,80 / 1,71 / 0,73 |
| sans Z, capacités (TUC sur les prix, tensions sur les importations μ = 1, pente des prix ×2) | −0,01 / 0,39 / 0,22 | 4 % | 0,73 / 0,88 / 0,63 |
| sans Z, commerce + tensions sur les importations et pente des prix ×2 + BCE, sans effet du TUC sur les prix (**p5x**) | 0,12 / 0,67 / 1,19 | 62 % | 1,54 / 1,76 / 2,34 |
| Mésange 2017 | 0,23 / — / 0,88 (LT) | — | 0,97 / 1,29 / 1,73 (LT) |

Lecture :
1. **Un canal seul ne suffit pas.** C'est la combinaison commerce + tensions + politique monétaire qui ramène l'économie
   vers l'équilibre sans Z.
2. **p5x reproduit l'ordre de grandeur de Mésange** pour la population active (5 ans : 0,12 contre 0,23 ; 19 ans : 1,19
   contre 0,88). Il est au-dessus pour les cotisations (2,34 contre 1,73 au long terme).
3. **p5x repose sur des élasticités du commerce non estimées** (X −1,0 ; M 0,6). Elles sont dans la fourchette de la
   littérature, mais près de quatre fois supérieures, pour les importations, à l'estimation de M7.

## 3. Décision

- **p5 (avec Z) reste la configuration centrale.** Ses paramètres sont estimés ou calibrés sur Mésange, alors que p5x
  repose sur des élasticités du commerce non estimées. La part de Z est publiée dans chaque résultat.
- **p5x est une configuration de robustesse obligatoire.** Fermeture explicite, sans terme de bouclage, à utiliser avec
  `monetaire="bce"`. Tout résultat dont le signe ou le classement diffère entre p5 et p5x est déclaré fragile.
- **Pour supprimer Z à terme :** ré-estimer les équations du commerce extérieur avec un effet des capacités (TUC) et des
  prix relatifs en niveau, sur données trimestrielles. Si l'estimation confirme des élasticités proches de celles de
  p5x, p5x deviendra central.

## 4. Limites résiduelles

- L'absorption du choc d'actifs reste partielle à 19 ans (62 à 73 %) dans les deux fermetures.
- Le canal de la richesse (effet d'encaisses réelles) et celui du taux d'intérêt réel ne sont pas représentés. Avec des
  taux nominaux exogènes, une baisse de l'inflation relève le taux réel sans effet sur la demande.

## Mise à jour (29/11/2026) — commerce extérieur ré-estimé, p5x recalibré

Script : `v201_commerce_estimation.py` (résultats : `resultats/v201_commerce_estimation.csv`). Données annuelles
ouvertes du modèle ; TUC absente des séries macro (pas d'estimation possible de son effet sur les importations).

| Équation | Forme | 1997-2019 | 1997-2008 | 2009-2019 | 1997-2024 | Conclusion |
|---|---|---|---|---|---|---|
| Exportations | différences (v1.2) | ε = −0,59 (t −2,4) | −0,46 (t −0,9) | −0,69 (t −3,2) | −0,68 | **Estimé, stable** ; effet de niveau permanent ; Mésange 0,73 LT |
| Exportations | MCE | LT −1,07 (é.-t. 0,93), λ t −1,8, demande LT 0,56 | −2,06 | −4,46 (λ n.s.) | −1,56 | Non identifié (instable, demande LT < 1) |
| Exportations | MCE, demande unitaire | λ ≈ 0 (mauvais signe) | — | — | — | Rejeté |
| Importations | MCE + tendance (v1.2) | LT −0,16 (é.-t. 0,14) | −0,04 | λ > 0 | −0,39 | Faible, imprécis |
| Importations | MCE sans tendance | LT −1,63 (é.-t. 0,73), λ n.s. | λ > 0 | −0,82 (é.-t. 0,16), λ −0,25 | −0,86 | Non identifié de façon robuste |

Hors échantillon (estimation 1997-2012, simulation dynamique 2013-2019, erreur de niveau en 2019) : exportations
en différences −0,4 % ; MCE −20 % ; importations v1.2 +2,0 % ; sans tendance −1,5 %.

Décisions : exportations = estimation M7 conservée (l'ancien −1,0 n'avait pas de base économétrique) ; importations
de long terme = 0,35 calibré sur Mésange 2017 (estimation externe, trimestrielle) ; l'ancien 0,6 est abandonné ; TUC
et pente des prix ×2 déplacées dans la variante exploratoire `p5x_cap`.

Conséquence (banc étendu, `labo/banc/rapports/refonte_v2.md`) : avec des élasticités estimées, la fermeture explicite
ne ramène plus le chômage vers u* en 20 ans (programme Philippe : +3,4 pts en 2046 en p5x, +2,9 en p5x_cap ;
Mélenchon −1,4 / −1,3). Les canaux explicites disponibles sont insuffisants : **Z reste nécessaire en p5** ; p5x est
une borne informative (que se passe-t-il si aucun mécanisme de rappel non estimé n'agit ?), pas une configuration
centrale alternative. L'ancienne proximité p5x-Mésange tenait à des élasticités non estimées.
