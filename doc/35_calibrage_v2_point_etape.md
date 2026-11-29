# 35 — Calibrage empirique v2 (retraites, commerce extérieur), couplage macro-micro, point d'étape

Branche `refonte-v2`. La v1.2 (p4) est inchangée : `tests/test_v12.py` passe et les nouveaux paramètres ne sont lus
qu'en configuration « ws » (p5 et dérivées). Les chiffres viennent de scripts versionnés :
- `labo/fiches/V2/v201_commerce_estimation.py` (commerce) ;
- `labo/fiches/V2/v204_calibration_retraite.py` (âge légal, sensibilités) ;
- `labo/fiches/V2/v205_couplage.py` (distribution) ;
- `labo/banc/banc.py --etendu` (chocs et programmes ; rapport `labo/banc/rapports/refonte_v2.md`).

## 1. Sources empiriques

La table complète est dans `labo/fiches/V2/sources_calibration.md` : source exacte, population, horizon, méthode et nature de chaque nombre.

Nombres **vérifiés** dans les publications originales :
- **Rabaté-Rochut** (COR 2016, doc. 11), doubles différences, CNAV, statut à 60 ans : en emploi 0,53 des actifs supplémentaires.
- **Dubois-Koubi** (Insee Analyses 30, 2017) : en emploi 0,71 (hommes) et 0,73 (femmes).
- **COR 2026, doc. 2, tableau 4** : DG Trésor, I-MIP et OFCE pour +1 an d'âge d'ouverture des droits.
- **Mésange 2017** (G2017/04, §3.6) : élasticité-prix des exportations 0,73 à long terme ; élasticité des importations au prix d'importation −0,35 à long terme ; la TUC n'apparaît pas dans les équations de commerce.

Non vérifiés, donc non utilisés comme références :
- un chiffrage Trésor-Éco poste par poste ;
- les données CNAV sur les carrières longues de 2012 (on n'en a que ce qu'en rapportent Rabaté et Rochut) ;
- la décomposition budgétaire du COR, qui est seulement qualitative.

Les deux estimations causales sont **de court terme et mesurées à 60 ans**. Les appliquer à 64-65 ans et au long terme reste une hypothèse.

## 2. Calibrage différencié

### Retraites (M31.RETRAITE)

| Paramètre | Avant | Maintenant | Nature |
|---|---|---|---|
| Relèvement : part en emploi k | 0,89 (descriptif 2010-2019) | 0,62 [0,53 ; 0,73] | Causal, court terme |
| Abaissement | k = 0,89, appliqué symétriquement | 0,75 × (1 − r), r = 0,25 [0 ; 0,5] | Descriptif et hypothèse |
| Valeur ajoutée des seniors maintenus | Omise | Comptée (productivité moyenne) | Hypothèse (approche comptable de la DG Trésor) |
| Substitution hors assurance chômage | 0 | 12 % de l'économie de pensions [8 ; 17] | Dérivée de Rabaté-Rochut, indicative |
| Transmission de l'âge légal à l'âge effectif | 1 (M9 brut) | 0,6 [0,5 ; 1] | Calibrée sur deux recoupements |

Sur la transmission, M9 décale tout le profil d'activité de 55 à 74 ans. Cela donne environ 0,7 génération d'actifs par année d'âge légal, alors que les effets causaux à l'âge juste avant le nouvel âge légal donnent 0,3 à 0,45. Le COR (Prisme) trouve 210 à 230 milliers d'emplois à long terme.

**Âge légal +1 an en p5** (montée progressive, donc comparable au COR à long terme seulement), à 19 ans :

| | p5 calibré | p5 avec M9 brut | COR 2026 (3 modèles) |
|---|---|---|---|
| Emploi | +307 k | +511 k | +210 à +230 k |
| PIB | +1,0 % | +1,7 % | +0,7 à +0,93 % |
| Chômage | +0,09 pt | +0,15 pt | 0 (DG Trésor), 0 (OFCE), −0,4 (I-MIP) |
| Solde primaire | +0,38 pt | +0,62 pt | +0,2 à +0,42 pt |
| Dette | −6,9 pts | −11,4 pts | — |

Rapporté à l'emploi, le PIB est cohérent avec la DG Trésor : environ 0,0033 % par millier d'emplois dans les deux cas. Sans la valeur ajoutée des seniors, ce ratio était trois fois trop faible : PIB +0,55 % pour 473 k emplois.

Sensibilités au même horizon (19 ans), toutes calculées avec la transmission 1 (M9 brut, script v204 lancé avant le choix de 0,6) :
- k : 0,53 / 0,62 / 0,73 / 0,89 donne une dette de −9,5 / −11,4 / −13,8 / −17,2 pts ;
- la substitution hors ARE compte peu (±0,1 pt de dette) ;
- abaissement à 62 ans (−2 ans) : r = 0 / 0,25 / 0,5 donne une dette de +36 / +27 / +18 pts.

**Asymétrie.** À transmission égale (1), une année de relèvement rapporte +511 k emplois et une année d'abaissement en coûte −443 k (−886 k pour deux ans).
- Le chômage ne réagit pas dans le même sens qu'on attendrait d'un simple miroir : +0,15 pt pour le relèvement, −0,32 pt pour l'abaissement.
- L'écart vient de deux paramètres : la part effective en emploi (0,62 pour le relèvement, 0,75 × 0,75 = 0,56 pour l'abaissement) et le remplacement par des chômeurs.
- Les deux chocs ne sont donc pas symétriques, conformément au mandat. Le sens de l'écart dépend de r, qui n'est pas estimé.

Le contrôle d'attribution est satisfait : l'option `labo/banc/options/retraite_v203.py` reproduit l'ancien p5 à 0,02 pt de dette près.

### Commerce extérieur (ré-estimation sur les données annuelles ouvertes)

- **Exportations.** L'élasticité-prix estimée est −0,59 (t = −2,4). Elle est stable entre sous-périodes indépendantes (−0,46 ; −0,69) et donne une bonne prévision hors échantillon (−0,4 % en 2019). Elle est **conservée**. La forme à correction d'erreur n'est pas identifiée.
- **Importations.** L'élasticité de long terme n'est **pas identifiée** : 0,16 avec tendance, 0,8 à 1,6 sans tendance, avec λ instable. Elle est donc **calibrée à 0,35 sur Mésange 2017**, une estimation externe. Les anciennes valeurs (−1,0 pour les exportations, 0,6 pour les importations) sont abandonnées, faute de base économétrique.
- **TUC.** Aucune série n'est disponible dans les données macroéconomiques. L'effet des capacités sur les importations et la pente des prix ×2 deviennent la variante exploratoire `p5x_cap`.

## 3. Intégration dans p5 et p5x, et conséquences

**Chocs de référence, p5 inchangé hors retraites.** Cotisations, TVA et population active donnent exactement les mêmes résultats qu'avant : le calibrage des retraites ne touche pas les autres canaux.

**p5x avec un commerce estimé ne ferme plus.** Avec −1 % de population active, l'écart de chômage reste −0,73 pt en 2046 (0 attendu). Pour le programme Philippe, le chômage reste à +3,4 pts. Les canaux explicites estimés ne suffisent pas à ramener l'économie vers u* :
- **Z est conservé en p5** ;
- p5x devient une borne : il montre ce qui se passe si aucun mécanisme de rappel non estimé n'agit.

L'ancienne proximité entre p5x et Mésange tenait à des élasticités choisies, pas estimées.

**Programmes : dette publique en 2046** (écart à la référence, points de PIB) :

| Configuration | Mélenchon | Le Pen | Philippe | Ordre |
|---|---|---|---|---|
| v1.2 (p4) | −57,1 | −3,3 | +16,8 | M < LP < Ph |
| p5 avant le calibrage | −15,8 | +22,3 | +2,7 | M < Ph < LP |
| **p5 calibré (central)** | **−23,9** | **+14,8** | **+5,4** | M < Ph < LP |
| p5, transmission 1 | −11,5 | +31,9 | −2,0 | M < Ph < LP |
| p5abs (sans maintien des seniors) | −43,7 | −8,7 | +17,9 | M < LP < Ph |
| p5x (commerce estimé, BCE) | −54,7 | +9,6 | +27,3 | M < LP < Ph |
| p5x_cap | −61,2 | +7,5 | +25,7 | M < LP < Ph |

PIB et chômage en 2046, p5 central :

| Programme | PIB | Chômage |
|---|---|---|
| Mélenchon | −2,7 % | +1,06 pt |
| Le Pen | −2,4 % | −0,04 pt |
| Philippe | +3,0 % | +2,0 pts |

Détail à 5, 10 et 19 ans dans `labo/banc/rapports/refonte_v2.md`.

Lecture :
- **Robuste.** Le programme Mélenchon réduit la dette dans toutes les configurations, mais l'ampleur va de −11 à −61 pts.
- **Non robuste.** L'ordre entre Le Pen et Philippe dépend de deux choix encore mal identifiés : le maintien des seniors dans l'emploi, et la fermeture (Z contre canaux estimés seuls).
- **Ce qui a bougé avec le calibrage.** Il a réduit l'écart Le Pen − Philippe (de 19,6 à 9,4 pts) sans l'inverser.
- **Paramètre le plus influent.** La transmission de l'âge légal à l'âge effectif fait varier la dette d'un programme de 8 à 17 pts selon qu'elle vaut 0,6 ou 1.
- Aucun classement politique n'est publié comme définitif.

## 4. Couplage macro-micro (V2-05, étape 1)

`v205_couplage.py` relie les trajectoires p5 (M23, calibrage V2-04) aux ménages de la microsimulation (M10/OpenFisca, 82 041 ménages) à travers M16. Le couplage va **dans un seul sens**, de la macro vers les ménages, sans rétroaction. Il publie les effets par décile, par âge et par statut, la part de gagnants et de perdants, la pauvreté et le Gini.

| Cas, 2046 | Revenu réel moyen | Gagnants / perdants | Résiduel micro-macro | Profil |
|---|---|---|---|---|
| p5, âge 65 | +0,56 % | 18 % / 6 % | 0,00 pt | Plat par décile (D1 +0,6, D5 +0,3, D10 +0,9) ; 60-74 ans +1,2 % avec 27 % de gagnants et 26 % de perdants |
| p5, âge 62 | −0,61 % | 7 % / 13 % | −0,05 pt | Progressif (D1 +0,7, D10 −1,4) ; 45-59 ans −1,1 % |
| v1.2, âge 65 | −0,33 % | 9 % / 64 % | +0,45 pt | Résiduel élevé : la macro v1.2 et les ménages divergent |

Contrôles :
- **C1, résiduel** : au plus 0,08 pt en p5, à tous les horizons.
- **C2** : le canal emploi des 60-74 ans a le même signe que l'emploi maintenu.
- **C3, consommation implicite** : avec des propensions par décile qui sont des hypothèses, la consommation implicite vaut environ la moitié de la variation macroéconomique. L'écart est publié mais pas réinjecté, et ne peut donc pas être double compté.

**Limite.** Les ménages ne vieillissent pas. L'indicateur « par génération » est en fait l'âge à l'horizon, sur une structure par âge de l'année de base.

## 5. État actualisé

**Paramètres :**
- **Estimés (données ouvertes)** : équations M7 (dont exportations −0,59) ; profil d'activité de M9 ; ρ calibré sur les profils Mésange.
- **Calibrés sur des estimations externes** : β = 0,018 et σ_W = 1 (Mésange) ; importations 0,35 (Mésange) ; k = 0,62 (deux études causales).
- **Calibrés sur des simulations** : transmission 0,6 (recoupée par le COR).
- **Hypothèses** : r, k_abaissement, productivité des seniors, propensions par décile, TUC.

**Mécanismes validés :**
- maintien des seniors avec valeur ajoutée, conforme à l'ordre de grandeur de la DG Trésor par emploi ;
- asymétrie entre relèvement et abaissement ;
- cohérence micro-macro en p5.

**Non validés :**
- absorption à long terme sans Z (MAC-03, toujours en échec attendu) ;
- effet des capacités ;
- rétroaction de la distribution sur la consommation.

**Limites majeures :**
- la valeur ajoutée des seniors n'a pas de contrepartie explicite en demande ;
- la transmission est mal identifiée ;
- les élasticités des importations ne sont pas identifiées sur données annuelles (il faudrait des données trimestrielles) ;
- les ménages sont statiques.

**Tests.**
- `tests/test_refonte_v2.py` : 14 tests, dont 3 nouveaux (asymétrie et neutralité de la v1.2, facteur de valeur ajoutée, élasticités de p5x) et 1 échec attendu.
- `tests/test_v12.py` : réussi.

**Maturité.** Le modèle est **prototype avancé pour la comparaison de mécanismes**. Il n'est **pas encore utilisable pour classer des programmes**, parce que l'ordre entre deux des trois programmes dépend de paramètres non identifiés.

**Trois priorités avant la v2.0 :**
1. **Identifier la transmission de l'âge légal à l'âge effectif.** Ré-estimer M9 avec une rampe des sorties précoces qui ne se décale pas, puis tester hors échantillon sur 2020-2025 (relèvement à 62 ans et 9 mois).
2. **Remplacer Z par un mécanisme estimé, ou l'assumer et le borner.** Utiliser le commerce extérieur trimestriel (Insee, données ouvertes) et la TUC (enquête de conjoncture, données ouvertes) ; sinon, publier systématiquement p5 et p5x comme bornes.
3. **Couplage, étape 2.** Faire vieillir les ménages (pseudo-générations), puis brancher une rétroaction testée de la distribution vers la consommation, en vérifiant l'absence de double compte avec l'équation de consommation macroéconomique.
