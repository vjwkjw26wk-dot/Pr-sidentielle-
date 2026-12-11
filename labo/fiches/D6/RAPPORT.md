# D6 — Demande mondiale et compétitivité hors prix en projection

Mandat (11 déc.) : refondre la demande mondiale et la compétitivité hors prix sans réintroduire de calage artificiel
des exportations ; le commerce extérieur ne sert pas de variable d'ajustement.

## Diagnostic : deux métriques mélangées dans la projection de pC5

Les équations de commerce_v1 (C3) estiment les parts de marché à l'export **par rapport aux importations de l'UE**
(`ue_m`) : tendance de long terme −1,44 %/an (amortie au-delà de 2025, demi-vie 10 ans). Mais la référence projette
`ue_m` avec une élasticité de **1,5** à la croissance de la zone euro (hypothèse D de m8_reference, `ELAST_COMMERCE`),
alors que l'élasticité historique de `ue_m` est bien plus forte :

| Période | ue_m / PIB zone euro | demande adressée FMI / PIB ZE | exportations françaises / PIB ZE |
|---|---|---|---|
| 2000-2019 | 2,89 | 2,93 | 2,05 |
| 2012-2019 | 2,85 | 2,01 | 1,91 |
| 2012-2024 | 2,46 | 1,94 | 1,71 |
| 2015-2024 | 2,06 | 1,65 | 1,42 |

[D] Insee et Eurostat via m7_series (comptes annuels), demande mondiale adressée du FMI (`dm`).

Dans pC5, la croissance des exportations vaut donc 1,5 × g_ZE − 1,44 % au début de la projection, soit une élasticité
effective d'environ 0,3 au PIB de la zone euro, contre 1,4 à 2,0 historiquement : les exportations progressent de
0,8 à 1,4 %/an (2,1 à 2,4 %/an en 2012-2024). C'est la principale cause du déficit extérieur de référence de −14,5 % du
PIB en 2046. La pénétration des importations est prolongée à +1,35 %/an (tendance 1983-2019) alors qu'elle a ralenti :
+0,73 %/an en 2012-2024, +0,2 à +0,5 %/an en 2015-2024.

Tendances mesurées (MCO sur le temps, %/an, écart-type) :

| Série | 1997-2007 | 2000-2011 | 2012-2019 | 2012-2024 | 2015-2024 |
|---|---|---|---|---|---|
| Parts de marché / ue_m | −1,57 (0,24) | −1,70 (0,22) | −1,69 (0,16) | −1,65 (0,29) | −1,41 (0,48) |
| Parts de marché / demande adressée FMI | −1,99 (0,34) | −2,52 (0,22) | −0,22 (0,09) | −0,61 (0,19) | −0,65 (0,32) |
| Pénétration des importations | +1,96 (0,17) | +1,31 (0,09) | +1,57 (0,19) | +0,73 (0,17) | +0,20 (0,15) |

## Corrections (configurations expérimentales)

| Configuration | Demande mondiale | Parts de marché (projection) | Pénétration (projection) |
|---|---|---|---|
| pC5 / pE1 | ue_m, élasticité 1,5 | −1,44 %/an (métrique ue_m) | +1,35 %/an |
| **pE2** (central provisoire) | ue_m, élasticité **2,46** (2012-2024) | −1,44 %/an, même métrique | **+0,73 %/an** (2012-2024) |
| pE2_dm | élasticité 1,5 (proche de la demande adressée FMI) | **−0,61 %/an** (métrique FMI 2012-2024) | +0,73 %/an |

Toutes les tendances restent amorties (demi-vie 10 ans) ; aucun calage des exportations ; les élasticités-prix
(−0,73 à l'export, −0,35 à l'import) sont inchangées. Code : `m40_commerce.PARAMS["x_tendance_projection"]`,
`["m_tendance_projection"]` ; `m8_reference.ELAST_COMMERCE` par configuration (clé du cache de référence étendue).

## Effets sur la référence (régime R2, 2046)

| | pC5 | pE2_dm | pE2 |
|---|---|---|---|
| Solde extérieur (% PIB) | −14,5 | −6,9 | −2,9 |
| dont biens et services | −13,5 | −6,1 | −2,2 |
| dont revenus primaires | −0,9 | −0,8 | −0,7 |
| Croissance des exportations 2041-2046 (%/an) | 1,4 | 1,7 | 2,5 |
| Exportations (% PIB nominal) | 43 | 47 | 53 |
| Dette publique (% PIB) | 219 | 213 | 209 |
| Chômage (%) | 9,3 | 9,5 | 9,8 |
| Z (% PIB) | 4,5 | 4,3 | 4,1 |

## Limites

- pE2 suppose que la demande d'importations de l'UE continue de croître bien plus vite que le PIB de la zone euro
  (2,46 fois). Combinée à l'amortissement de la perte de parts de marché, elle porte les exportations à 53 % du PIB en
  2046 : borne haute plausible. pE2_dm est la variante prudente. Ni l'une ni l'autre n'est identifiée par les données
  au-delà de 2025.
- L'amortissement des tendances (demi-vie 10 ans) reste une hypothèse [H].
- La compétitivité hors prix n'a pas de déterminant structurel (innovation, qualité, gamme) : c'est une tendance.
