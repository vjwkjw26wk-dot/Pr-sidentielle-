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
