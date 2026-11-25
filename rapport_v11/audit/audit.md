# Objet, méthode et conclusions de l'audit

## Objet

Cet audit porte sur le modèle macroéconométrique du projet « Présidentielle » dans sa version gelée 1.0 (commit
`8a0baf4`, branche `phase43`, 25 novembre 2026) : données, équations, paramètres, traductions des programmes,
interactions entre modules, simulations et étude publiée (186 pages). Il a deux buts : vérifier la robustesse
scientifique des résultats et corriger les biais matériels. La version corrigée est la version 1.1 (branche
`audit-v1.1`).

## Méthode

1. **Version témoin.** Les résultats 1.0 (`phase7/resultats`, `phase5/resultats`, `etude.pdf`) sont conservés. Les
   environnements calibrés ont été reconstruits à partir des données ouvertes (toutes les empreintes SHA-256 vérifiées) ;
   la campagne 1.1 reproduit **exactement** (écart maximal nul) les lectures A et B de la campagne 1.0 des trois
   candidats quand on lui applique les traductions 1.0 : toute différence entre versions vient donc des corrections,
   et d'elles seules.
2. **Lecture du code et des traductions**, avec une attention particulière aux points signalés : dette et finances
   publiques, investissement de 100 Md€ de LFI, recettes fiscales, emploi et population active, investissement,
   consolidation budgétaire, validation.
3. **Tests numériques** : mesures isolées, simulations avec et sans règle budgétaire, décomposition de la dette,
   multiplicateurs, variantes de paramètres, contrôle des identités comptables.
4. **Règles** : aucune modification destinée à rendre un résultat plus intuitif ou plus équilibré politiquement ;
   toute correction est justifiée par une erreur ou une incohérence identifiée, avec une version témoin et une
   comparaison avant/après ; une anomalie qui ne peut être tranchée faute de données est signalée comme telle.

## Conclusions en bref

::: {.retenir titre="Conclusions de l'audit"}
- **Aucune erreur de code affectant les identités comptables** n'a été trouvée : l'identité dette-solde, les comptes
  d'agents et la reproduction des versions antérieures sont exacts.
- **Trois biais matériels de traduction** ont été corrigés : l'investissement de 100 Md€ hors budget de LFI
  (additionnalité totale et immédiate prise comme scénario central), les recettes « neutres » (39 Md€ pour LFI, sans
  érosion ni incidence), et la hausse de la durée du travail d'Horizons (gain de productivité sans hausse des salaires
  versés). Ils favorisaient surtout LFI (dette −20 points à cinq ans en v1.0, −14 en v1.1 ; −74 points à vingt ans,
  −45 en v1.1).
- **Quatre propriétés du modèle**, qui ne sont pas des erreurs mais pèsent fortement sur les résultats, sont
  documentées et testées en variante : référence explosive malgré la règle budgétaire ; effet d'inflation sur la dette
  avec des taux exogènes ; ajustement lent de l'emploi aux chocs de population active ; autofinancement élevé de la
  dépense publique. Elles expliquent les résultats très défavorables de la lecture B.
- **Les classements qualitatifs entre programmes ne changent pas.**
:::

# Inventaire hiérarchisé des anomalies

Nature : **E** erreur de code ou de calcul ; **C** incohérence comptable ou identité non respectée ; **H** hypothèse
économiquement discutable ; **S** simplification acceptable à signaler ; **I** résultat cohérent avec les hypothèses
mais très incertain. Gravité : **majeure** (peut changer le sens ou l'ordre de grandeur d'un résultat cité),
**moyenne** (change l'ampleur), **mineure**.

| N° | Anomalie | Nature | Gravité | Candidats | Statut |
|--|----------------------|---|-------|------|----------|
| A-01 | Investissement hors budget de 100 Md€ : additionnel à 100 %, immédiat, sans effet d'offre ni requalification possible | H (+ C mineure) | majeure | LFI | **corrigé** |
| A-02 | Recettes « neutres » sans érosion, sans montée en charge ni incidence | H | majeure | LFI (RN marginal) | **corrigé** |
| A-03 | OAT de la référence figée au pic d'octobre 2026 pendant vingt ans | H / I | majeure pour les niveaux et la lecture B ; mineure pour les écarts A | tous | conservé au centre ; variantes ajoutées ; arbitrage exposé |
| A-04 | Règle budgétaire de la référence largement absorbée par ses effets récessifs | I | majeure pour les niveaux et la lecture B | tous | documenté |
| A-05 | Effet d'inflation (dénominateur) sur la dette avec des taux exogènes | H | moyenne à majeure | LFI (favorable), Horizons (défavorable) | documenté ; décomposition et variantes |
| A-06 | Persistance de l'écart de chômage après un choc de population active | H / S | moyenne | tous (retraites) | documenté ; décomposition emploi / actifs |
| A-07 | Durée du travail portée à 37 h : productivité par tête sans hausse du salaire versé | E de traduction | moyenne | Horizons | **corrigé** |
| A-08 | Autofinancement élevé de la consommation publique (≈ 70 % à un an) | H | moyenne | tous (lecture B surtout) | documenté |
| A-09 | Lecture B : effort de 13 à 15 points de PIB, composition [H] dominante | I | majeure pour la lecture B | RN, Horizons (LFI moindre) | documenté ; quatre variantes de composition et une variante de taux |
| A-10 | Couverture asymétrique de la lecture A (économies non ventilées) | S | majeure pour l'interprétation | RN, Horizons | documenté (présentation) |
| A-11 | Équation d'investissement des sociétés (+11 % d'erreur de niveau en 2024) | I (validation) | moyenne | LFI surtout | documenté |
| A-12 | Distribution statique et partielle | S | moyenne | tous | documenté (tableau de couverture) |
| A-13 | SMIC +15 % : diffusion de 0,11 et effet emploi faible | H | moyenne | LFI | documenté, non tranché faute d'estimation française pour une hausse de cette ampleur |
| A-14 | Successions : doublement du rendement avec 10 % d'érosion | H | mineure à moyenne | LFI | inchangé (fourchette 0-25 %) |
| A-15 | Tests automatisés présentés comme gage de validité | S (présentation) | mineure | — | corrigé dans le rapport |
| A-16 | Données de microsimulation et cache M15 absents du dépôt (reconstruits) | S (reproductibilité) | mineure | — | reconstruits, empreintes vérifiées |

# Analyse détaillée des anomalies

## A-01 — L'investissement de 100 Md€ hors budget (LFI)

**Constat.** Le canal `investissement_hors_apu` ajoutait chaque année 100 Md€ (3,3 points de PIB) à la demande
d'investissement dès 2028, sans éviction, sans montée en charge, sans effet d'offre, sans coût pour les comptes
publics. Le corpus qualifiait lui-même cette hypothèse de « borne haute ». La mesure seule produisait +1,7 % de PIB,
−1,3 point de chômage, +1,2 point de solde et −6 points de dette à cinq ans, −27 points à vingt ans. Accessoirement,
le volume était ajouté à une variable définie comme la FBCF des administrations sans dépense correspondante dans le
compte des administrations (incohérence comptable mineure : le canal sert d'approximation de la demande des
entreprises publiques et des emprunteurs du pôle).

**Pourquoi c'est un biais matériel.** (1) Additionnalité : une partie des projets aurait été réalisée sans le pôle
public ; l'épargne réglementée centralisée finance déjà des prêts qui seraient évincés ; aucune épargne nouvelle n'est
créée par le relèvement du plafond du livret A (réallocation). (2) Capacité d'absorption : 14 % de hausse de
l'investissement total sans calendrier publié. (3) Comptes publics : les prêts à des emprunteurs publics (collectivités,
bailleurs ou établissements classés dans les APU) sont comptés dans la dette maastrichtienne ; Eurostat peut reclasser
un organisme agissant pour le compte de l'État.

**Correction.** Additionnalité nette 50 % au centre (25 % et 100 % en bornes), montée en charge sur 3 ans (5 ans,
immédiate), effet d'offre nul au centre et élasticité du capital public en borne haute, variantes de requalification
de 50 % et 100 %. Le financement par l'épargne réglementée n'est pas modélisé comme une baisse de consommation.

**Effet.** Mesure seule à cinq ans : PIB +0,95 % (au lieu de +1,7 %), solde +0,5 point (+1,2), dette −2,3 points
(−6,0) ; à vingt ans : dette −13 points (−27). Avec requalification de 100 %, l'écart de dette du programme complet
devient +32 points à vingt ans.

**Ce qui ne peut pas être tranché.** L'additionnalité et le classement comptable dépendent d'un schéma juridique et
financier non publié. Le rapport présente donc la question comme le premier déterminant du diagnostic budgétaire de
LFI, avec ses bornes.

## A-02 — Les recettes « neutres »

**Constat.** Huit recettes de LFI (39,4 Md€) et la baisse de la contribution du RN à l'Union (9 Md€) passaient par
`recettes_neutres` : recette intégrale dès la première année, indexée sur le PIB nominal, sans effet sur l'économie.
Or les recettes comparables qui passent par d'autres canaux subissent une érosion (ISF 25 à 35 %, prélèvement
forfaitaire 41 %, IS : transfert de bénéfices) : **la règle d'érosion dépendait du canal choisi, non de l'assiette**.

**Correction.** Nouveau canal `recette_ciblee` par assiette, identique pour tous les candidats : patrimoine (érosion
de l'ISF du modèle), entreprises (15 %, incidence sur les profits du compte des sociétés), finance (30 %), fraude (25 %
de non-réalisation et montée sur 3 ans), Union européenne (0 %). Fourchettes en annexe.

**Effet.** Sur les huit recettes de LFI : solde à cinq ans +1,1 point au lieu de +1,6 ; dette −5,0 points au lieu de
−7,0 à cinq ans, −23 au lieu de −35 à vingt ans. Aucun effet pour le RN (la contribution européenne est un moindre
transfert vers l'étranger, réellement neutre pour la demande intérieure ; son risque juridique est traité par les
variantes européennes).

**Distinction ponctuel / récurrent / progressif.** Toutes ces recettes sont annoncées pour 2027 dans un budget
d'une année ; elles sont traitées comme récurrentes, ce qui est une hypothèse. La taxe sur les superprofits est
cyclique par nature ; la lutte contre la fraude est progressive (montée en charge) ; les droits de succession sont
récurrents mais leur rendement dépend des comportements d'anticipation (donations).

## A-03 — L'hypothèse de taux de la référence

**Constat.** L'OAT à dix ans de la référence est celle du dernier mois observé (octobre 2026 : 4,89 %), maintenue
jusqu'en 2047. La donnée est exacte (Eurostat ; l'OAT a dépassé 5 % le 21 octobre et cotait environ 4,7 % début
novembre). Le taux apparent rejoint progressivement ce niveau par le renouvellement des cohortes de titres (durée de
vie moyenne 7 ans, taux court Euribor pour la part courte) : la cohérence entre taux de marché, taux apparent et
maturité est correcte.

**Pourquoi c'est discutable.** Maintenir un pic de crise pendant vingt ans, dans une référence sans réaction
budgétaire, produit une dette de 225 % du PIB en 2046 (132 points d'intérêts cumulés).

**Arbitrage exposé.** Trois options :

| Option | Dette de référence 2046 | Effet sur les écarts A à 10 ans | Effet sur la lecture B |
|---|---|---|---|
| OAT 4,89 % maintenue (central conservé) | 225 % | — | effort maximal |
| OAT → 4 % en 2036 (convention de long terme de la Commission) | 205 % | < 1 point de dette | effort réduit d'un quart (RN) à 40 % (LFI) |
| OAT 3,82 % dès 2029 (moyenne de douze mois) | 194 % | < 1 point de dette | effort réduit davantage |

Le central est conservé parce qu'il repose sur une donnée de marché et qu'aucune information ne permet de dire que
le marché se trompe ; les deux autres options sont des variantes de la fourchette. Ce choix ne modifie presque pas
les comparaisons de la lecture A.

## A-04 — Une règle budgétaire qui ne stabilise pas la référence

Avec la règle R2, l'effort ex ante cumulé atteint 6,5 points de PIB en 2046, mais le solde primaire ne s'améliore que
de 2,5 points par rapport à une référence sans règle (R0) ; le PIB est inférieur de 2 % et le chômage supérieur de
2,5 points. L'écart de production reste bloqué autour de −1,5 %, le seuil de la clause de sauvegarde : la règle ajoute
de l'effort tant que l'écart est au-dessus du seuil, la fermeture d'offre le ramène, et ainsi de suite. Sans baisse des
taux en réponse à la consolidation (taux exogènes), l'effort a un rendement ex post d'environ 40 %. Ce n'est pas une
erreur de code mais une propriété du couple règle-fermeture, qui rend la référence très pessimiste. Non corrigé (une
modification demanderait de recalibrer la référence et de réarbitrer la règle) ; documenté.

## A-05 — L'inflation et la dette

La décomposition de l'écart de dette montre que l'effet dénominateur (PIB nominal plus élevé) explique 5,3 des 14
points de baisse de la dette de LFI à cinq ans, et 7,9 des 17 points de hausse de celle d'Horizons à vingt ans. Avec
des taux exogènes, l'inflation réduit le ratio sans contrepartie de taux. La variante « anticipations peu ancrées » en
montre l'ampleur (dette de LFI à vingt ans : −82 points au lieu de −45). Le régime « BCE + prime » ne la réduit guère,
car la BCE réagit à l'inflation de la zone euro dont la France ne pèse qu'environ 20 %. Documenté ; la décomposition
est désormais présentée systématiquement.

## A-06 — Chômage, emploi et population active (résultats contre-intuitifs du RN et d'Horizons)

Les résultats contre-intuitifs (le RN fait baisser le chômage en réduisant l'emploi ; Horizons fait monter le chômage
en augmentant le PIB) s'expliquent entièrement par la population active : retour à 62 ans du RN, −1,1 million d'actifs
en 2031 pour −0,44 million d'emplois ; report à 65 ans et 37 heures d'Horizons, +0,27 million d'actifs pour −0,66
million d'emplois à cinq ans (production par salarié en hausse, 250 000 postes publics supprimés). La décomposition
entre emploi, population active, durée du travail et productivité par tête figure désormais dans le rapport. L'audit
relève que l'ajustement de l'emploi est lent : vingt ans après le retour à 62 ans (mesure LFI seule), l'emploi n'a
absorbé que les deux tiers de la baisse de la population active. Les écarts de chômage de long terme sont donc
probablement surestimés ; non corrigé faute d'une estimation alternative de la vitesse d'ajustement (paramètre de
fermeture testé en variante).

## A-07 — La fin des 35 heures (Horizons)

La traduction 1.0 augmentait la production par salarié de 30 % de la hausse de la durée (1,7 %) sans hausse du salaire
par tête, alors que le programme décrit des heures supplémentaires rémunérées et exonérées : le coût salarial unitaire
baissait de 1,7 % et les prix de plus de 2 %. Correction minimale : le salaire par tête augmente comme la production
par tête (coût unitaire inchangé à l'impact), l'exonération de cotisations sur la rémunération supplémentaire est
comptée. Effet sur la mesure seule à cinq ans : prix −1,4 % au lieu de −2,2 %, solde −0,4 point au lieu de −0,3, dette
+3,0 au lieu de +3,6 points (puis +7,6 au lieu de +4,0 à vingt ans, du fait de l'exonération). L'hypothèse [H] « 37 h
pour tous » est conservée mais signalée (part des salariés concernés inconnue).

## A-08 — L'autofinancement de la dépense publique

Un choc de consommation publique de 16 Md€ (0,52 point de PIB) ne dégrade le solde que de 0,14 point la première année
et de 0,08 point à cinq ans. L'explication est cohérente avec le modèle : multiplicateur de 1,24, recettes sur les
salaires publics (dont les cotisations que les administrations se versent à elles-mêmes), moindres allocations
chômage. Mais ce taux d'autofinancement (≈ 70 %) est dans le haut des modèles institutionnels. Il favorise les
programmes de dépense dans la lecture A et rend coûteuses les consolidations de la lecture B. Documenté.

## A-09 — La lecture B

**Vérification de présentation.** La version 1.0 présentait la lecture B comme une lecture du programme ; la version
1.1 la présente explicitement comme une mesure de l'effort que l'objectif implique, jamais comme une simulation
spontanée.

**Sensibilité à la composition** (effort porté par un seul instrument, à dix ans) :

!!TAB_COMPOSITION_B!!

Les coupes dans la consommation publique, qui comprend l'emploi public, sont de loin les plus récessives : elles
saturent le plafond d'effort et portent le chômage à des niveaux hors du domaine d'interprétation du modèle. Une
économie sur les prestations ou une hausse des impôts des ménages coûte environ deux fois moins en PIB. La version 1.1
ne permet pas de tester les économies sur l'investissement public et les achats publics séparément (instruments
absents de la règle) : c'est une limite signalée.

**Hypothèses qui expliquent les résultats défavorables à long terme** : dérive de la référence (A-03, A-04),
autofinancement élevé (A-08), absence de baisse des taux et de gains de crédibilité quand la dette recule, absence
d'hystérèse dans un sens comme dans l'autre.

## A-10 à A-16

- **A-10** Couverture asymétrique : signalée en tête des résultats ; la comparaison budgétaire doit passer par la
  lecture B.
- **A-11** Investissement des sociétés : l'erreur de +11 % en niveau (2024, équation seule) n'a pas été réduite ; les
  effets d'investissement sont présentés comme des ordres de grandeur. La cohérence entre capital, investissement,
  emploi et PIB potentiel est assurée par construction (capital des branches dans la fonction de production) ; la
  productivité globale reste exogène hors canaux spécifiques.
- **A-12** Distribution : tableau de couverture ajouté ; les graphiques par décile sont présentés comme ceux des seules
  mesures microsimulées.
- **A-13** SMIC : la diffusion (0,11) et l'effet emploi sont des hypothèses [D] ; aucune estimation française ne porte
  sur une hausse de 15 % en une fois. Non tranché.
- **A-14** Successions : inchangé ; fourchette de 0 à 25 % d'érosion.
- **A-15** Validation : le rapport distingue désormais cohérence comptable, tests logiciels, validation empirique et
  capacité prédictive, avec les erreurs de rétrosimulation par variable.
- **A-16** Reproductibilité : les données de microsimulation (recensement 2022) et le cache du module d'offre de
  travail ont dû être reconstruits ; leurs empreintes concordent avec le registre et les résultats 1.0 sont reproduits
  exactement.

# Validation du modèle : ce que l'on sait

| Niveau | Résultat |
|---|---|
| Cohérence comptable | identité dette-solde exacte (test 1.1) ; 142 contrôles d'intégration (v1.0) |
| Tests logiciels | suites antérieures + 9 tests 1.1 ; reproduction exacte de la campagne 1.0 |
| Validation empirique | rétrosimulations P4 : erreurs ci-dessous |
| Capacité prédictive | croissance : erreur absolue moyenne 0,39 point à un an (FMI 0,59) ; inflation : 0,72 (FMI 0,43) ; dette : biais de +10,6 points à cinq ans |
| Choc identifié | CICE : 71 000 à 86 000 emplois simulés contre 100 000 à 160 000 évalués |

!!TAB_BACKTEST!!

Variables peu fiables : prix lors de chocs inflationnistes, investissement des sociétés, chômage lors de grands chocs
de population active, prime de risque, productivité de long terme, distribution au-delà de l'effet statique.

# Corrections effectuées et justification

| Correction | Fichier | Justification | Réversible |
|---|---|---|---|
| Nouveau traitement de l'investissement hors APU (`HORS_APU`) | `simulateur/executer.py` | A-01 : borne haute utilisée comme central | `AUDIT["hors_apu_v11"] = False` |
| Canal `recette_ciblee` et rattachement des recettes neutres | `simulateur/executer.py`, `src/m27_corpus.py`, `src/m25_programmes.py` | A-02 : même règle d'érosion pour toutes les assiettes | `AUDIT["recettes_v11"] = False` |
| Heures supplémentaires rémunérées et exonérées | `simulateur/executer.py` | A-07 : cohérence avec le texte | `AUDIT["heures_remunerees"] = False` |
| Variantes de taux de la référence | `phase8/campagne_v11.py` | A-03 | — |
| Campagne 1.1 (fourchettes symétriques, composition de la lecture B, trajectoires complètes) | `phase8/campagne_v11.py` | présentation des incertitudes | — |
| Tests de non-régression | `tests/test_audit_v11.py` | règles d'audit | — |

Aucun paramètre de comportement, aucune équation estimée et aucun environnement calibré n'ont été modifiés.

# Comparaison des résultats avant et après correction

!!FIG:audit_avant_apres|Les corrections réduisent l'amélioration budgétaire et le surcroît d'activité de court terme de LFI et modifient peu les résultats du RN et d'Horizons.|Lecture A, version 1.0 (rond vide) et 1.1 (rond plein). Source : campagnes phase7 et phase8.!!

**Lecture A**

!!TAB_AVANT_APRES_A!!

**Lecture B**

!!TAB_AVANT_APRES_B!!

Pour LFI, la lecture B 1.1 demande davantage d'effort qu'en 1.0 (7,2 points de PIB à vingt ans au lieu de 3,9) parce
que la lecture A améliore moins le solde ; le PIB y est plus faible. Pour le RN et Horizons, la lecture B est
pratiquement inchangée.


# Audit B — le pôle public bancaire et les 100 Md€ d'investissement supplémentaires de LFI

## Ce que dit le programme, et ce que le modèle en fait

LFI propose de porter l'investissement annuel du pôle public financier (Caisse des dépôts, Bpifrance, La Banque
postale) de 100 à 200 Md€, soit **100 Md€ de prêts supplémentaires par an**, financés par une réorientation non
contraignante et rémunérée de l'épargne (livret B, plafond du Livret A relevé à 30 000 €, centralisation accrue). Ce
ne sont pas des dépenses budgétaires : ce sont des **prêts**, donc des dettes pour les emprunteurs et des engagements
pour le pôle. Aucun schéma juridique et financier détaillé n'est publié : l'audit ne lui substitue pas une
architecture inventée ; il encadre les cas possibles par des scénarios.

Dans la version 1.1, le modèle retient : investissement réellement supplémentaire $I^{add}_t = a \times c \times
100 \times r_t$ Md€ (euros de 2025, volume constant), avec $a$ l'additionnalité nette (50 %), $c$ la part des
100 Md€ effectivement collectée et prêtée (100 %), $r_t$ la montée en charge (3 ans, à partir de 2028) ; aucune
dépense publique dans le scénario central ; effet d'offre nul au centre.

## Vérifications dans le code et les sorties

| Point vérifié | Constat | Statut |
|---|---|---|
| Conversion Md€ → volume | montant en euros de 2025 déflaté par le prix de la FBCF de 2025, puis constant en volume | correct |
| Montée en charge et calendrier | 1/3, 2/3 puis 100 % de 2028 à 2030 ; effet d'offre (variante) à partir de l'année suivant l'investissement | correct |
| Double compte de la demande | le volume entre une seule fois dans la demande d'investissement ; il ne crée aucune dépense des APU ; les recettes ne viennent que de l'activité induite | correct |
| Double compte avec l'investissement public (L32) | canaux distincts ; L32 seule passe par la dépense publique | correct |
| Reproduction | le scénario central reproduit exactement la lecture A 1.1 (PIB +1,01 % et dette −13,97 points à cinq ans) | correct |
| **Requalification** | appliquée aux 100 Md€ **bruts**, y compris la part non additionnelle, qui est déjà dans la référence (financée autrement) | **incohérence : double compte, corrigée** |
| Classement de l'organisme lui-même | non distingué du classement des opérations ; or la dette de Maastricht est **brute** : si le pôle était classé dans les APU, l'encours de ses prêts s'ajouterait à la dette sans affecter le déficit | **lacune, ajoutée en scénario** |
| Coût de l'épargne, bonifications, pertes | non représentés ; à la charge de l'État s'il prête sous le coût de ses ressources ou couvre des pertes | **lacune, ajoutée en scénario** |
| Contrainte de collecte | les 100 Md€ supposés intégralement collectés chaque année | **lacune, ajoutée en scénario** |
| Éviction de l'investissement privé | non endogène : l'investissement des sociétés réagit positivement (accélérateur) ; l'éviction n'est représentée que par $a < 1$ | simplification, signalée |
| Contenu en importations | celui de la FBCF des administrations (construction surtout) ; les investissements de transition (équipements énergétiques) en importent probablement davantage | simplification, signalée (effet sur le PIB plutôt surestimé) |

## Mobilisation de l'épargne : stock et flux

En 2025, le flux net des principaux placements financiers des ménages a été de **128,4 Md€** (129,3 Md€ en 2024,
Banque de France, *Épargne des ménages* 2025T4), essentiellement vers l'assurance-vie et les droits à pension ;
l'encours de l'assurance-vie dépasse 2 100 Md€. Trouver 100 Md€ **supplémentaires chaque année** revient à orienter
vers le pôle l'équivalent de près de **80 % du flux annuel** de placements financiers des ménages, ou à drainer
des encours existants. Le relèvement du plafond du Livret A est une mobilisation de **stock**, ponctuelle (30 à 40 Md€
selon LFI pour le logement), pas un flux annuel.

Conséquences : (1) une collecte durable de 100 Md€ par an n'est pas établie ; (2) l'épargne réorientée finance
aujourd'hui autre chose (dont des titres publics via l'assurance-vie, et le crédit bancaire) : la réorientation
évince d'autres financements, ce que l'additionnalité nette doit refléter, et peut réduire la demande de titres de
l'État (effet de taux, non estimable ici : testé en illustration à +25 points de base) ; (3) seul le produit $a
\times c$ (investissement réellement additionnel) compte pour l'activité : une additionnalité de 50 % avec une
collecte complète équivaut, pour la demande, à une additionnalité totale de 50 Md€ collectés.

## Comptabilisation publique et risque de reclassement

Deux mécanismes distincts, à ne pas confondre :

1. **Reclassement des opérations.** Les prêts consentis à des emprunteurs classés dans les administrations publiques
   (collectivités, hôpitaux, universités, établissements publics) financent des dépenses d'investissement de ces
   administrations : elles entrent dans le déficit et la dette, quel que soit le prêteur. Les prêts aux entreprises
   privées et aux entreprises publiques marchandes n'y entrent pas ; les bailleurs sociaux sont en général classés
   hors des administrations (producteurs marchands), sous réserve de leur statut. Seule la part **additionnelle**
   de ces investissements est nouvelle par rapport à la référence.
2. **Reclassement de l'organisme.** Si le pôle était classé dans les administrations publiques (organisme agissant
   pour le compte de l'État, sans autonomie de décision ou sans risque de marché), ses emprunts (ressources
   d'épargne) s'ajouteraient à la dette brute de Maastricht. Les prêts étant des actifs financiers, le déficit ne
   serait pas affecté, sauf bonifications, pertes et dotations en capital.

Ni l'un ni l'autre ne peut être présumé nul ou total : le scénario central les fixe à zéro, les scénarios « partiel »
et « intégral » les bornent.

## Scénarios : programme complet de LFI (lecture A)

!!TAB_HORSAPU_PROGRAMME!!

*Écarts à la référence. Dans le scénario intégral, la dette comprend l'encours des prêts du pôle (amortissement
linéaire sur 20 ans [H]) : +9,0 points de PIB en 2031, +20,6 en 2036, +30,6 en 2046. « Substitution importante » :
additionnalité 25 % et OAT +25 points de base à partir de 2028 (illustratif, non estimé).*

## Contribution de l'investissement hors budget (scénario − programme sans cette mesure)

!!FIG:audit_b_horsapu|L'investissement hors budget ajoute au plus 0,9 point de PIB à dix ans ; son effet sur la dette va de −33 à +53 points à vingt ans selon l'additionnalité et le classement comptable.|Contribution de la mesure L33 au programme de LFI : PIB à dix ans (%) et dette à dix et vingt ans (points de PIB). Source : modèle, phase8b.!!

!!TAB_HORSAPU_CONTRIBUTION!!

Lecture :

- **Activité.** La contribution au PIB est proportionnelle à l'investissement réellement additionnel : +1,0 % à cinq
  ans au centre, +0,5 % avec 25 Md€ additionnels, +2,0 % avec 100 Md€. Elle s'estompe ensuite (retour au potentiel),
  faute d'effet d'offre au centre. L'investissement des sociétés augmente légèrement (accélérateur) : le modèle ne
  produit pas d'éviction de l'investissement privé au-delà de celle supposée dans $a$.
- **Finances publiques.** Sans reclassement, la mesure améliore le solde par les recettes induites (+0,6 point à cinq
  ans au centre) et réduit la dette (−16,5 points à vingt ans, dont une part par l'inflation). Le coût des
  bonifications et pertes (1 % de l'encours par an, illustratif) en retire environ 30 % à vingt ans. Un reclassement
  de la moitié des opérations annule l'effet sur la dette ; un reclassement intégral (opérations et organisme)
  transforme la mesure en une hausse de dette de 28 points à dix ans et 53 points à vingt ans, dont 31 points d'encours
  de prêts de l'organisme.
- **Mobilisation insuffisante** et **additionnalité faible** donnent les mêmes effets macroéconomiques (même
  investissement additionnel, 25 Md€) mais pas le même encours : avec 50 Md€ collectés, l'exposition au risque de
  reclassement de l'organisme est divisée par deux.

## Correction effectuée et comparaison avant / après

| | Version 1.1 | Version 1.1b (corrigée) |
|---|---|---|
| Requalification de 50 % | dépense publique = 50 % des **100 Md€ bruts** | 50 % de l'investissement **additionnel** des emprunteurs publics |
| Dette à vingt ans, programme LFI, requalification 50 % | −6,6 points | −25,9 points |
| Requalification intégrale | dépense publique = 100 Md€ par an | opérations : 50 Md€ additionnels en dépense publique ; organisme : encours des prêts en dette brute |
| Dette à vingt ans, programme LFI, reclassement intégral | +32,0 points | +24,0 points (dont +30,6 d'encours de l'organisme) |
| Scénario central | inchangé | inchangé (PIB +1,0 / −0,8 / −1,4 % ; dette −14 / −25 / −45 points) |

La correction relève d'une incohérence (double compte de la part non additionnelle, déjà présente dans la référence)
et non d'un choix de paramètre. Le scénario extrême reste très défavorable, mais pour une raison mieux identifiée :
le classement du pôle lui-même dans les administrations, qui ajouterait son encours de prêts à la dette brute.

## Décision

- **Le module n'est pas refondu** : l'additionnalité de 50 % et la montée en charge sur trois ans sont correctement
  implémentées. Elles restent des hypothèses [H] sans fondement empirique direct (aucune évaluation ex post d'un
  dispositif comparable en France) ; elles sont conservées faute de raison démontrée de les changer, avec des
  bornes de 25 % à 100 %.
- **Une incohérence est corrigée** (requalification), et trois paramètres sont ajoutés pour les scénarios
  (collecte, coût de l'encours, classement de l'organisme), neutres dans le scénario central.
- **Incertitude majeure.** Faute de schéma juridique et financier publié, l'effet de la mesure sur la dette publique
  va, à vingt ans, d'environ −33 points (100 % additionnel, rien de reclassé) à +53 points (reclassement intégral).
  Le diagnostic budgétaire du programme de LFI en dépend davantage que de toute autre hypothèse du modèle.
- **Point d'attention sur la collecte** : 100 Md€ par an représentent près de 80 % du flux annuel de placements
  financiers des ménages ; une collecte inférieure réduirait l'investissement additionnel et l'effet sur l'activité,
  mais aussi l'exposition au risque de reclassement.

# Recommandations pour la suite

1. Endogénéiser les taux souverains dans le scénario central (prime de risque estimée, crédibilité des règles), ou
   présenter systématiquement le régime « BCE + prime » à côté du régime principal.
2. Revoir le couple règle budgétaire / clause de sauvegarde / fermeture d'offre de la référence (A-04), et ajouter des
   instruments d'investissement public et d'achats publics à la règle et à la lecture B.
3. Estimer la vitesse d'ajustement de l'emploi aux chocs de population active (expériences des réformes de 2010 et
   2023).
4. Demander à LFI le schéma juridique et financier du pôle public bancaire ; à Horizons, la part des salariés
   concernés par les heures supplémentaires ; au RN et à Horizons, la ventilation des économies.
5. Étendre la microsimulation aux transferts non ciblés et aux retraites (bilan générationnel).
