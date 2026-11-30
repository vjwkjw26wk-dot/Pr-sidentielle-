# 37 — De la microsimulation statique au moteur macro-micro dynamique : rapport comparatif

*30 novembre 2026. Branche `moteur-dynamique` (créée à partir de `refonte-v2`). Configuration p5, régime R2 figé, taux
exogènes, paramètres centraux, traductions v1.2 des programmes (lecture A). Documentation technique : doc 36.
Chiffres : `labo/fiches/V3/resultats/v302_synthese_p5.json` (référence et programmes), `v303_le_pen_migr70_p5.pkl`
(variante démographique).*

## En bref

- Le modèle suit désormais les mêmes ménages de 2024 à 2036. Leur population vieillit et se renouvelle : décès,
  naissances, départs du foyer parental, couples, séparations, immigration. Chaque personne change de statut (emploi,
  chômage, inactivité, retraite) en cohérence avec la macro. Impôts et prestations sont recalculés par OpenFisca chaque
  année. La consommation des ménages ainsi simulés est réinjectée dans le modèle macroéconomique.
- **Classement et signe des effets moyens.** Ils sont les mêmes qu'avec la méthode hybride de la v1.2 (M16) : gain
  pour Mélenchon, perte pour Le Pen, effet proche de zéro pour Philippe.
- **Ampleur de l'effet moyen.** Elle baisse :
  - Mélenchon : +3,7 % en 2036, contre +4,0 % ;
  - Le Pen : −1,2 %, contre −1,7 %.
- **Répartition des gains et des pertes.** C'est elle qui change le plus :
  - Philippe : 68 % de ménages gagnants au lieu de 32 % ;
  - Mélenchon : 15 % de perdants au lieu de 7 % ;
  - Mélenchon, premier décile : +6,6 % au lieu de +10,9 %.
- **Générations.** C'est l'apport le plus net de la dynamique.
  - Mélenchon : les personnes nées entre 1955 et 1964 perdent 1,3 à 1,9 %. Ces générations sont déjà retraitées en
    2027 ; elles subissent l'inflation sur des pensions revalorisées avec retard et la fiscalité du capital. Les
    personnes nées après 1985 gagnent 5 à 9 %.
  - Le Pen : les ménages d'enfants nés après 2010 perdent le plus (−7 % en 2031, −3,4 % en 2036), par les économies
    sur les prestations.
  - La méthode hybride ne voyait que des effets par âge à l'horizon.
- **Boucle de consommation.** Elle est de second ordre pour le PIB (0,06 point au plus). Elle inverse la correction
  de consommation de Le Pen : −2,7 à −3,2 Md€ par an au lieu de +0,1 Md€. Elle ajoute 0,6 point de dette à dix ans
  pour Le Pen et 0,3 pour Philippe.
- **Fiabilité.** Ces résultats restent ceux d'un prototype :
  - les alignements imposent la cohérence avec les agrégats, ils ne valident rien ;
  - l'écart micro-macro sur le revenu disponible réel atteint 0,9 point pour Mélenchon ;
  - le niveau de vie de référence dérive (ménages qui rétrécissent trop vite).

  Les effets se lisent en écart à la référence, pas en niveau.

## 1. L'ancienne version : une photographie de 2024, déplacée par la macro

La v1.2 / p5 évalue un programme en deux temps séparés.

1. **Incidence statique (M10).** Les mesures fiscales et sociales sont appliquées par OpenFisca aux ménages du
   recensement 2022, avec leurs revenus de 2024 et la législation de 2024. C'est l'effet « le jour même », à
   comportements et population inchangés.
2. **Effets macroéconomiques, puis distribution hybride (M8/M23, M16).** Le modèle macroéconomique calcule activité,
   emploi, salaires, prix et finances publiques. M16 reporte ensuite ces écarts sur les mêmes ménages de 2024, selon
   leur exposition à chaque canal.

Ce que ce dispositif ne pouvait pas représenter :
- la population ne vieillit pas. Un ménage dont la personne de référence a 60 ans en 2024 a toujours 60 ans en 2036 ;
  les « effets par génération » étaient des effets par âge à l'horizon ;
- personne n'entre en emploi ou en retraite, ni ne change de ménage. Un abaissement de l'âge légal ou une hausse du
  chômage sont répartis « en espérance » sur des ménages figés ;
- l'impôt et les prestations sont calculés une fois, sur les revenus de 2024 ;
- la distribution ne rétroagit sur la consommation que par un terme fixe (M14), calculé sur les seules mesures
  microsimulées et indexé sur le PIB.

## 2. La nouvelle version : les mêmes ménages, suivis douze ans

Le moteur fait vivre, de 2024 à 2036, les 86 631 personnes (41 022 ménages) de l'échantillon. Ensemble, elles
représentent les 66,6 millions de personnes des ménages ordinaires.

- **Démographie (M32).** Chaque année :
  - des personnes meurent (quotients Insee, plus élevés en bas de l'échelle des revenus) ;
  - des enfants naissent dans le ménage de leur mère ;
  - des jeunes quittent le foyer parental, des personnes seules se mettent en couple, des couples se séparent ;
  - des immigrés arrivent (solde Insee, statut d'arrivée de M29).

  Les poids sont ensuite calés sur la projection Insee.
- **Trajectoires (M33).** Les changements de statut suivent les flux de l'enquête Emploi. Les effectifs sont alignés
  sur la population active, l'emploi et le chômage du modèle macroéconomique du monde. Chacun liquide sa pension en
  sortant d'activité après l'âge d'ouverture des droits de sa génération, selon la règle du programme.
- **Revenus (M34).**
  - Les salaires suivent le profil par âge et le salaire moyen macroéconomique.
  - Les pensions sont revalorisées sur les prix, et leur masse est alignée en écart sur la macro.
  - OpenFisca recalcule impôt et prestations chaque année, en législation indexée sur les prix.
  - Les mesures du programme s'appliquent à leur date d'effet : barème de l'IR, prestations, CSG, transferts, impôts
    sur le capital, âge légal.
- **Deux mondes, mêmes personnes.** La référence et le programme partagent les mêmes tirages aléatoires. La
  comparaison porte sur les trajectoires des mêmes ménages, que l'on peut regrouper par année de naissance réelle.
- **Boucle de consommation.** L'écart de revenu disponible par décile corrige la consommation agrégée de M8, et la
  macro est relancée jusqu'au point fixe. Une itération suffit : la correction varie ensuite de moins de 30 M€ par an.

## 3. Différences méthodologiques concrètes

| | Statique (M10) | Hybride (M16, v1.2) | Dynamique (M32-M34) |
|---|---|---|---|
| Population | 2024, figée | 2024, figée | renouvelée chaque année, calée sur l'Insee |
| Statuts individuels | 2024 | inchangés ; emploi en espérance | transitions annuelles alignées sur la macro |
| Impôt et prestations | OpenFisca une fois | montant 2024 indexé | OpenFisca chaque année (législation indexée sur les prix) |
| Âge légal | — | canal « seniors » en espérance | règle de liquidation par génération |
| Génération | âge à l'horizon | âge à l'horizon | année de naissance, suivie |
| Rétroaction sur la consommation | terme fixe M14 | terme fixe M14 | série annuelle issue des ménages, point fixe |
| Cohérence micro-macro | — | résiduel publié | alignements (emploi, chômage, salaire moyen, pensions en écart) + résiduel publié |

**Ce qui n'a pas changé** : l'échantillon de départ, les données (recensement 2022, DGFiP 2024), la législation de base,
la configuration macroéconomique p5, les traductions des programmes.

**Ce qui est nouveau** :
- **Données.** Projections Insee 2026 par âge, déjà utilisées par M1 ; flux trimestriels de l'enquête Emploi (Eurostat).
- **Paramètres et hypothèses.** Mortalité différentielle, persistance de l'emploi, revenus des chômeurs, taux de
  remplacement : doc 36, § 2-3.

**Attribution des écarts.** Les lectures S → H → D0 → D utilisent le même échantillon et la même trajectoire
macroéconomique pour S, H et D0 :
- S → H : canaux macroéconomiques ;
- H → D0 : passage à la dynamique (population, statuts, OpenFisca annuel) ;
- D0 → D : rétroaction.

Une seule modification de données ou de paramètres modifie la lecture statique : la lecture S du moteur inclut les
transferts et les impôts sur le capital des programmes, que la distribution statique enregistrée en v1.2 ne couvrait
pas. Les taxes sur la consommation passent, elles, par les prix.

## 4. Nouveaux mécanismes et effets économiques désormais représentés

1. **Trajectoires de génération.** Le passage à la retraite, l'entrée dans l'emploi et le veuvage arrivent aux mêmes
   personnes dans les deux mondes, avec une date qui dépend du programme. Un ménage né en 1958 qui part à 62 ans au
   lieu de 64 voit sa pension remplacer son salaire deux ans plus tôt. La perte ou le gain qui en résulte est suivi
   année après année, et non réparti « en espérance » sur des ménages figés.
2. **Inflation et indexation.** La v1.2 voyait les retraités au travers d'un canal moyen. Le moteur suit leur pension
   revalorisée avec un an de retard et leur patrimoine. Un programme qui augmente les prix (Mélenchon : +4,8 % en 2036)
   ou taxe le capital touche d'abord les générations déjà retraitées. L'écart de pensions qu'impose la macro (âge
   légal, revalorisations) n'est appliqué qu'aux pensions liquidées depuis l'entrée en vigueur du programme. Une
   première version l'appliquait à toutes les pensions, ce qui exagérait les pertes des plus âgés : corrigé avant
   publication, et documenté.
3. **Progressivité à froid et prestations sous condition de ressources.** La législation suit les prix. Quand les
   salaires réels montent, l'impôt monte plus vite que le revenu et les prestations sous condition de ressources
   baissent. Dans la référence, l'IR croît de 31 % en nominal de 2024 à 2036, pour un revenu en hausse de 29 %.
4. **Renouvellement de la population.**
   - Les ménages nés après 2024 et les jeunes ménages formés en cours de période entrent dans les résultats.
   - Les immigrés récents n'ont pas droit au RSA ni à la prime d'activité pendant cinq ans (condition de résidence).
   - Un programme qui modifie la démographie change la population elle-même (variante du § 6).
5. **Mobilité dans la distribution.** On peut comparer l'effet par décile de 2024 (là où étaient les ménages au
   départ) et par décile courant (là où ils sont en 2036). Pour Philippe, l'effet sur le premier décile vaut −0,5 % au
   sens du décile de 2024 et +5,2 % au sens du décile courant. L'écart vient des ménages qui entrent dans le bas de la
   distribution en cours de période : chômage, séparation, départ du foyer parental.
6. **Rétroaction de la distribution sur la consommation, année par année** (§ 5.3).

## 5. Ce que cela change pour les programmes

### 5.1 Effet moyen sur le niveau de vie réel (écart à la référence, %)

| Programme | Année | S statique | H hybride | D0 dynamique | D dynamique + boucle | PIB (D) | RDB réel macro | Résiduel micro-macro (pt) |
|---|---|---|---|---|---|---|---|---|
| Mélenchon | 2027 | +1,04 | +3,11 | +3,01 | +3,01 | +1,22 | +2,16 | −0,62 |
| | 2031 | | +3,66 | +3,40 | +3,41 | +0,13 | +2,36 | −0,77 |
| | 2036 | | +4,02 | +3,68 | +3,67 | −1,87 | +2,36 | −0,88 |
| Le Pen | 2027 | −0,61 | −1,01 | −1,01 | −1,04 | −1,05 | −0,63 | +0,40 |
| | 2031 | | −1,61 | −1,27 | −1,29 | −2,13 | −1,20 | +0,11 |
| | 2036 | | −1,69 | −1,21 | −1,22 | −2,35 | −1,26 | −0,02 |
| Philippe | 2027 | 0,00 | −0,01 | +0,05 | +0,05 | −0,41 | −0,04 | −0,05 |
| | 2031 | | −0,10 | −0,24 | −0,25 | −0,35 | −0,66 | −0,35 |
| | 2036 | | +0,30 | +0,25 | +0,22 | +1,43 | −0,14 | −0,33 |

*Moyennes pondérées par personne, ménages présents dans les deux mondes (couverture > 99,7 %). La lecture S est
calculée une fois, en 2024 ; elle ne dépend pas de l'horizon. Résiduel = Δ RDB réel macro − Δ revenu disponible réel
micro ; un résiduel négatif signifie que la micro est plus favorable que la macro.*

Lecture :
- **Signe et ordre des effets moyens.** Ils ne dépendent pas de la méthode.
- **Mélenchon.** Le passage à la dynamique réduit l'effet moyen de 0,3 point en 2036. La micro reste plus favorable
  que la macro de 0,6 à 0,9 point. Deux raisons : les revenus du patrimoine sont indexés en bloc, et les prélèvements
  sociaux liés aux salaires plus élevés sont incomplets dans la micro.
- **Le Pen.** La perte est plus faible en dynamique qu'en hybride : −1,2 contre −1,7 % en 2036. Les départs à 62 ans
  sont représentés par des pensions effectivement versées à des personnes identifiées, au lieu d'une perte d'emploi
  répartie en espérance. Le résiduel micro-macro est nul en 2036.
- **Philippe.** L'effet moyen reste faible. Il est négatif en 2031, pendant la montée de l'âge à 65 ans, puis positif
  en 2036.

### 5.2 Gagnants, perdants, déciles, générations

| 2036 (sauf mention) | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| Gagnants / perdants (H) | 87 % / 7 % | 7 % / 63 % | 32 % / 24 % |
| Gagnants / perdants (D) | 77 % / 15 % | 12 % / 44 % | 68 % / 12 % |
| D1 / D10, décile de 2024 (D) | +6,6 / −1,5 | −2,6 / −1,2 | −0,5 / +0,5 |
| D1 / D10 (H) | +10,9 / +0,9 | −6,4 / −2,3 | −0,8 / +1,0 |
| Génération 1955-1964 (D), 2031 → 2036 | −1,3 → −1,9 | −1,9 → −1,8 | −1,1 → +0,6 |
| Génération 1985-1994 (D), 2031 → 2036 | +5,2 → +5,3 | −1,2 → −1,1 | 0,0 → +0,2 |
| Ménages des enfants nés après 2010 (D), 2031 → 2036 | +12,5 → +9,5 | −7,0 → −3,4 | −2,0 → −1,2 |
| Taux de pauvreté (pt, D) | −2,1 | +1,1 | +0,5 |
| Gini (D) | −0,011 | +0,004 | +0,003 |

**Mélenchon.** Le profil reste nettement progressif, mais moins que dans la lecture hybride : +6,6 % pour le premier
décile au lieu de +10,9 %.

Le contraste entre générations est nouveau.
- **Génération 1955-1964 : perte.** Elle est déjà retraitée en 2027 et ne profite donc pas de la retraite à 62 ans.
  Elle subit une inflation plus forte (+4,8 % de prix en 2036) sur des pensions revalorisées avec un an de retard, et
  la fiscalité du capital. Un tiers de ces personnes sont perdantes en 2036.
- **Générations plus âgées : effet nul.** Pour les personnes nées avant 1955, la revalorisation finit par rattraper
  l'inflation.
- **Générations nées après 1975 : gain de 4 à 9 %.** Il passe par les salaires, les transferts et l'emploi.

**Le Pen.** La perte se concentre sur :
- les ménages avec enfants, surtout les familles monoparentales (−2,9 %) et les familles nombreuses (−2,1 %), car
  les économies sur les prestations sont réparties au prorata des prestations perçues ;
- les chômeurs (−3,6 %) ;
- le premier décile (−2,6 %).

Les générations nées avant 1955 ne perdent rien. Celles qui sont en âge de travailler perdent 1 à 2 %, par l'emploi
et les salaires.

**Philippe.** La perte de 2031 sur les générations 1955-1974 et sur les 60-74 ans (−1,0 %) correspond au relèvement
progressif de l'âge à 65 ans, avant la liquidation. Elle devient un léger gain en 2036. 68 % des personnes gagnent
légèrement en 2036, par la baisse relative des prix. Les moins de 30 ans restent perdants (−1,4 %). Cette séquence
temporelle par génération n'existait pas en v1.2.

### 5.3 Boucle de consommation

| Correction du revenu « effectif » de la consommation (Md€) | statique M14 (v1.2) | dynamique, 2027 | 2031 | 2036 |
|---|---|---|---|---|
| Mélenchon | +5,3 | +5,4 | +6,4 | +5,8 |
| Le Pen | +0,1 | −2,7 | −2,9 | −3,2 |
| Philippe | 0 | −0,5 | −1,7 | −2,0 |

- **Correction statique.** Elle ne couvrait que les mesures microsimulées. Elle ignorait donc les économies sur les
  prestations de Le Pen, et la redistribution liée à l'âge légal et à l'emploi de Philippe.
- **Correction dynamique.** Elle couvre tous les canaux qui atteignent les ménages.
- **Effet sur la macro.**
  - Il est faible sur le PIB (0,06 point au plus) et sur la consommation (0,16 point au plus).
  - Il est sensible sur la dette à dix ans : Le Pen +7,2 points au lieu de +6,5 ; Philippe +7,8 au lieu de +7,4.
- **Convergence.** L'écart de la correction est inférieur à 70 M€ par an après une itération.

## 6. Démographie différenciée : une variante, pas un résultat central

Aucun programme du corpus ne chiffre de flux migratoires ni d'effet de la politique familiale sur la fécondité. Les
programmes centraux partagent donc la démographie de la référence. La variante V3-03 montre ce que le moteur ajoute
quand la population elle-même diffère : programme Le Pen avec un solde migratoire ramené à +70 000 par an dès 2028
(hypothèse basse de l'Insee), soit 632 000 habitants de moins en 2036.

**Micro.**
- Par rapport au programme central, le niveau de vie des ménages présents dans les deux mondes est supérieur de 0,6 %
  en 2031 et de 1,0 % en 2036 (+2,0 à +2,2 % pour la génération 1995-2009).
- La raison : la population active est plus faible pour des agrégats macroéconomiques voisins.

**Macro.** Le résultat n'est pas interprétable en l'état. Le PIB est moins dégradé qu'au central (−1,3 % contre
−2,4 %) alors que le chômage monte (+0,6 point) et la dette aussi (+9,1 points contre +7,2). Ce résultat combine la
lacune V2-07 (absorption partielle des chocs de population active) et une interaction non testée entre la composante
démographique de M30 et la règle d'âge du programme. Il est publié pour montrer le mécanisme, avec ses limites.

## 7. Limites, hypothèses structurantes, incertitudes

**Contrôles réussis (`tests/test_dynamique.py` : 18 réussis, 2 sans objet)**
- Année de base identique à la microsimulation statique : 0,02 % d'écart moyen, 99 % des ménages à moins de 1 %.
- Démographie avant calage : décès à ±4 % de l'Insee, naissances à ±5 %. L'écart maximal avant calage dans une
  cellule âge × sexe atteint 23 % (cellules minces) ; les poids restent entre 0,5 et 1,7 fois leur valeur.
- Chômage de la microsimulation égal au chômage macroéconomique plus l'écart constant de l'année de base, à
  0,3 point près.
- Emploi à 1,5 % près sur douze ans.
- Boucle neutre pour un choc proportionnel au revenu. Convergence. Résiduel micro-macro inférieur à 1,5 point pour
  chaque programme. Non-régression : v1.2 (11 tests sur 11) et refonte v2 (13 tests sur 13, plus MAC-03 en échec
  attendu).

**Écarts et dérives publiés (non corrigés)**
- **Niveau de vie de référence.** Il baisse de 3 % en euros constants de 2024 à 2036 (26 900 → 26 000 € par UC),
  alors que le revenu disponible brut réel macroéconomique augmente de 5,6 %.
  - Revenu total : la micro croît de 2,7 points de moins que la macro en douze ans.
  - Unités de consommation : la taille des ménages baisse trop vite (2,15 → 1,97 ; Insee : plus lent), car la
    formation des couples est simplifiée (V3-03).
  - **Les niveaux de la référence par génération ne sont donc pas des prévisions** ; seuls les écarts entre mondes
    sont interprétés.
- **Résiduel micro-macro des programmes.** Il atteint 0,9 point (Mélenchon). La micro indexe les revenus du
  patrimoine en bloc et n'applique pas tous les prélèvements que la macro calcule.
- **Masse des pensions.** Elle est alignée en écart sur la macro, et l'écart ne porte que sur les nouvelles
  liquidations. Sans cet alignement, les pensions individuelles (72 % du dernier salaire, sans décote ni durée
  d'assurance) surestiment de moitié l'effet d'un abaissement de l'âge légal (V3-02).

**Hypothèses structurantes**
- Alignements et calage : ils imposent la cohérence, ils ne la démontrent pas.
- Pas d'historique de carrière.
- Appariement simplifié des couples.
- Immigrés représentés par des clones de résidents.
- Transitions issues de flux trimestriels corrigés vers une persistance annuelle de l'emploi de 95 %.
- Revenus des chômeurs calés sur l'année de base.
- Mortalité différentielle tirée de la littérature.

**Mesures non représentées dans la micro**
- RSA « par les effectifs » de Philippe : il passe par la macro seulement.
- Fin des 35 heures : seulement par le salaire moyen.
- Taxes sur la consommation : par les prix seulement. Pas d'effet différencié selon la structure de consommation des
  ménages.

**Hors périmètre de cette phase** : offre de travail individuelle, épargne individuelle, recours aux prestations,
réactions des hauts revenus au niveau individuel.

**Calcul**
- OpenFisca est calculé en 2024, 2025, 2027, 2029, 2031, 2033 et 2036 (une minute par année et par monde). La
  correction de consommation est interpolée entre ces années.
- Les dates intermédiaires sont des interpolations pour la boucle, mais les résultats publiés portent sur des années
  calculées.

**Maturité**

| Usage | État |
|---|---|
| Lire la répartition et le calendrier des effets par génération | prototype avancé ; signes et contrastes robustes |
| Niveaux à 10 ans | non fiables, à présenter en fourchettes |
| Démographie différenciée | variante démonstrative |

**Prochaines étapes utiles**
1. Carrières reconstituées (durée d'assurance) pour des pensions individuelles crédibles (V3-02).
2. Formation des couples calée sur les projections de ménages de l'Insee (V3-03).
3. Revenus du patrimoine par catégorie, pour réduire le résiduel micro-macro.
4. Sensibilités systématiques : persistance de l'emploi, mortalité différentielle, propensions de M14.
5. Démographie des programmes : chiffrer les flux là où les programmes le permettent, et corriger V2-07 avant toute
   lecture macroéconomique.
