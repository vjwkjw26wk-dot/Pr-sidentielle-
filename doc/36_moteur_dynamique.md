# 36 — Moteur macro-micro dynamique (M32, M33, M34) : documentation technique

Branche `moteur-dynamique`, créée à partir de `refonte-v2` (référence v1.2 = configuration `p4`, inchangée ;
configuration de travail `p5`). Modules : `src/m32_population_dynamique.py`, `src/m33_trajectoires.py`,
`src/m34_moteur_dynamique.py` ; campagne `labo/fiches/V3/v301_dynamique.py` ; synthèse `v302_synthese.py` ;
tests `tests/test_dynamique.py`. Une seule modification d'un module existant : `m8_modele._conso_effectif` lit une
série `conso_serie` si elle est fournie (absente par défaut : v1.2 et p5 inchangés).

Nature des nombres : **[E]** estimé sur données ; **[L]** repris de la littérature ou d'une source publiée ;
**[C]** calibré (choisi pour reproduire une grandeur) ; **[H]** hypothèse de simulation ; **[D]** donnée.

## 1. Ce qui est réutilisé

| Élément existant | Rôle dans le moteur |
|---|---|
| M4 (recensement 2022, revenus DGFiP 2024, chaîne IR de `validation_M4`, prestations OpenFisca) | population de départ, calcul annuel de l'IR et des prestations |
| M10 (sous-échantillons des prestations, résidus de réductions et crédits) | échantillon de départ (sous-échantillon 0 : 41 022 ménages, 86 631 personnes, 0,5 % des ménages ordinaires) ; convention de niveau de vie |
| M1 / projections Insee 2026 (quotients, fécondité, solde migratoire par âge, populations) | hypothèses démographiques et cibles de calage |
| M29 (taux d'emploi et efficacité des immigrés à l'arrivée) | statut et salaire des immigrés entrants |
| M30 / M9 / M31 (taux d'activité par âge sous une règle de retraite, transmission 0,6, AOD par génération) | cibles d'activité par âge, âge de liquidation |
| M23 / M8 (p5, régime R2 figé) et M25 (traductions v1.2) | trajectoires macroéconomiques, mesures des programmes |
| M14 (profil des propensions par décile) | boucle de consommation |
| M16 (canaux de la distribution dynamique sur population figée) | lecture « hybride » de comparaison |

## 2. Population et renouvellement démographique (M32)

Pas annuel du 1er janvier t au 1er janvier t+1 : décès → naissances → départs du foyer parental → séparations et mises
en couple → migrations → vieillissement → calage.

| Mécanisme | Règle | Nature |
|---|---|---|
| Mortalité | quotient Insee du scénario par sexe et âge atteint, × risque relatif par décile de niveau de vie (D1/D10 ≈ 2,6 hommes, 2,0 femmes ; moitié au-delà de 80 ans), normalisé par âge | [D] niveau, [L] profil social (Blanpain, Insee Première 1687) |
| Fécondité | taux Insee par âge, × 4 pour les femmes en couple, normalisé par âge | [D] niveau, [L/H] rapport couple |
| Naissance | l'enfant rejoint le ménage et le foyer fiscal de la mère | [H] |
| Veuvage | statut « veuf », pension de réversion forfaitaire (DREES) pour les survivants de 55 ans et plus | [L] |
| Départ du foyer parental (18-35 ans) | 1 − s(a+1)/s(a), s = part vivant chez les parents (recensement) ; ménage et foyer propres, locataire | [E transversal] |
| Mise en couple (18-50 ans) | flux brut déduit du profil transversal de la vie en couple, rapporté aux personnes vivant seules ; appariement par rang d'âge ; foyers distincts (concubins) | [E transversal] + [H] appariement |
| Séparation | 1,5 % des couples de moins de 65 ans par an ; la femme et les enfants mineurs forment un ménage | [L] |
| Migrations | solde net Insee par sexe et âge ; solde positif : entrées d'immigrés (clones de personnes du même sexe et âge, statut d'arrivée M29) ; négatif : poids réduits | [D] solde, [L] statuts M29, [H] clonage |
| Calage | raking des poids des ménages sur 2 × 20 cellules sexe × âge quinquennal ; cible = population Insee × rapport ménages ordinaires / Insee de l'année de base | [C] |

**Identifiants et nombres aléatoires communs.** Chaque personne a un identifiant stable et sa génération de naissance.
Les tirages dépendent seulement de (identifiant, année, événement) (`uniforme`, splitmix64). La référence et le
programme partagent donc les mêmes décès, naissances, mises en couple, etc. : leurs écarts viennent des probabilités et
des cibles, pas du bruit.

**Différenciation par programme.** Un monde peut porter des écarts de population (`Demographie.delta_pop`, par exemple
issus d'un scénario M29) et un facteur de fécondité. Aucun programme du corpus ne quantifie des flux migratoires ou un
effet de la politique familiale sur la fécondité : par défaut, la démographie est commune aux mondes ; les variantes
démographiques sont des scénarios explicitement hypothétiques (§ 6).

## 3. Statuts et revenus individuels (M33)

| Mécanisme | Règle | Nature |
|---|---|---|
| Transitions E/U/I (15-74 ans non retraités) | matrice trimestrielle Eurostat `lfsi_long_q` (2015-19, 2022-25) portée à l'année, mélangée avec l'identité pour une persistance annuelle de l'emploi de 95 % | [E] flux, [L/C] persistance |
| Alignement | décalage logit par cellule sexe × âge (15 groupes) : actifs = population × taux de base × évolution M30/M9 sous la règle du monde (transmission 0,6), mis à l'échelle de la population active macro ; chômeurs = actifs × taux macro × risque relatif de la cellule | [C] (méthode de Destinie et LIAM2) |
| Retraite | sortie d'activité au-delà de l'AOD de la génération − 2 ans (départs anticipés) et de 55 ans → liquidation ; 75 ans : liquidation d'office | [L] AOD (M9), [H] anticipations |
| Salaires des personnes restées en emploi | pente du profil transversal salaire-âge de la base + aléa permanent (σ = 0,05) | [E transversal], [H] σ |
| Salaires des entrants | 75 % du salaire moyen de leur cellule (M16) | [L] |
| Alignement des salaires | salaire moyen par personne en emploi = salaire par tête macro du monde | [C] |
| Revenus des chômeurs | 64 % du dernier salaire la 1re année, 40 % ensuite | [C] sur l'année de base |
| Pension à la liquidation | 72 % du dernier salaire revalorisé ; sans salaire : 70 % de l'ASPA | [L] DREES (taux de remplacement), [H] |
| Pensions en cours | revalorisées sur les prix de l'année précédente | [D] règle |
| Pensions, monde d'un programme | écart de masse à la référence aligné sur l'écart macro (ajustement M9/M31 + prix des prestations), appliqué aux seules pensions liquidées depuis l'entrée en vigueur | [C] |
| Salaire vu par les ménages | salaire par tête macro net de la variation des cotisations employeurs (comme M16) | [D] |
| Autres revenus (patrimoine, indépendants) | indexés sur revenus de la propriété + EBE des ménages (macro du monde) | [H] |

## 4. Revenus disponibles et mesures des programmes (M34)

**Législation indexée sur les prix.** OpenFisca est appliqué avec la législation 2024 aux revenus de l'année exprimés
en euros 2024 (déflatés par le prix de la consommation du monde), puis les résultats sont réexprimés en euros courants.
C'est la convention « politique inchangée » : barèmes et prestations suivent les prix ; la croissance des salaires réels
produit la progressivité à froid de l'IR et la baisse des prestations sous condition de ressources.

**Niveau de vie** (convention M10) : (RFR du foyer − IR net + RSA, prime d'activité, allocations familiales, aides au
logement × recours apparent − CSG supplémentaire + transferts) / unités de consommation. À l'année de base, le moteur
reproduit M10 : écart moyen 0,02 %, 99 % des ménages à moins de 1 % (résidu de RFR par foyer conservé et indexé, comme
le résidu des réductions et crédits d'impôt).

**Mesures des ménages d'un programme**, appliquées à partir de leur date d'effet :
- barème de l'IR, RSA, prime d'activité, allocations familiales : réforme OpenFisca (`catalogue.reforme_openfisca`)
  recalculée chaque année sur la population de l'année ;
- aides au logement : facteur sur l'aide calculée ; CSG : règles de M10 sur les assiettes dynamiques ;
- indexation des pensions, minimum vieillesse : sur les pensions individuelles ;
- âge légal : règle de liquidation et cibles d'activité du monde ;
- transferts sans équivalent dans la microsimulation : clés de M16 (chômeurs, prestations, salaires) ;
- impôts sur le capital sans équivalent OpenFisca (PFU, ISF) : rendement net central de la traduction, au prorata des
  revenus du patrimoine [H] ; droits de succession hors revenu disponible (comme M16) ;
- taxes sur la consommation : par le prix de la consommation du monde (pas d'ajout direct).

## 5. Boucle macro-micro par la consommation

1. M23/M8 simule le programme (trajectoire macro).
2. M32-M33 font évoluer les ménages dans le monde du programme (emploi, salaires, prix, pensions de ce monde).
3. OpenFisca calcule leurs revenus disponibles.
4. Correction : Δ_t = Σ_d ΔR_{d,t} (π_d / π̄ − 1), ΔR = écart de revenu disponible hors patrimoine par décile de niveau de
   vie (programme − référence), π_d = propensions de M14, π̄ = moyenne pondérée par le revenu de la référence.
5. Δ_t remplace la correction statique de M14 dans l'équation de consommation de M8 (`conso_serie`) ; la macro est
   relancée ; on itère jusqu'à ce que la correction varie de moins de 200 M€ par an.

**Conventions anti-double compte.**
- Le niveau du revenu disponible reste celui du compte macroéconomique : seule la répartition est injectée. Une
  variation proportionnelle au revenu dans tous les déciles donne Δ = 0 (test).
- Les revenus du patrimoine sont exclus de ΔR : M8 traite déjà la concentration des dividendes (propension du
  dernier centile).
- La référence n'est pas corrigée (correction définie en écart).
- Les montants budgétaires des mesures restent ceux de la macro ; le rendement dynamique de la microsimulation est un
  contrôle publié, il n'est pas réinjecté.
- Les autres rétroactions (offre de travail, épargne individuelle, recours aux prestations) restent hors périmètre.

## 6. Hypothèses structurantes et limites

- Calage et alignements : ils imposent la cohérence avec la démographie Insee et les agrégats macro. Ils ne valident
  rien. L'écart avant calage est publié chaque année.
- La population de départ n'a pas d'historique de carrière : salaire de référence = salaire de l'année. Les pensions
  liquidées ne distinguent ni durée d'assurance ni décote (M9 le fait en masse, pas par individu).
- Couples : appariement simplifié, foyers distincts pour les nouveaux couples (pas de mariage ni de Pacs simulés).
- Immigrés : clones de résidents du même âge et sexe ; les mineurs rejoignent un ménage immigré de la même année.
- Revenus du patrimoine : indexés en bloc, sans dynamique d'accumulation individuelle.
- Années OpenFisca : la campagne calcule 2024, 2025, 2027, 2029, 2031, 2033 et 2036 (coût : environ une minute par
  année et par monde) ; la correction de consommation est interpolée entre ces années.
- Les effets démographiques des programmes (immigration, natalité) ne sont pas dans le corpus chiffré : ils sont
  traités en variantes, jamais au central (`v303_variante_demographique.py`).
- Chômage : le recensement compte les chômeurs déclarés (11 % des actifs de 15-74 ans) ; l'échantillon suit le taux
  BIT de la macro à écart constant (celui de 2024).
- Mesures sans représentation individuelle : RSA « par les effectifs », temps de travail (par le salaire moyen
  seulement), taxes sur la consommation (par les prix).

## 7. Exécution et tests

- Données : `python3 src/restaurer_donnees.py` (fichiers absents du dépôt, empreintes vérifiées).
- Environnements macro : calibrage initial ≈ 50 min par configuration (`outputs/`, non versionné).
- Campagne : `python3 labo/fiches/V3/v301_dynamique.py <candidat> --annees-of rapide` (≈ 25 min par programme, un
  processus à la fois : chaque calcul OpenFisca occupe 1 à 2 Go) ; synthèse `v302_synthese.py` ; variante `v303`.
- Tests : `tests/test_dynamique.py` (unitaires + cohérence de la campagne), `tests/test_v12.py`,
  `tests/test_refonte_v2.py` (non-régression).
