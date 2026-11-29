# Six mécanismes réexaminés (version 1.2) {#sec:approfondissements}

::: {.lecture titre="ce chapitre"}
La version 1.2 a réexaminé six mécanismes dont la traduction était soit trop sommaire, soit absente : la hausse du
SMIC, la fiscalité de LFI (successions, barème de l'impôt sur le revenu), l'usage des 100 Md€ de LFI, la baisse du
RSA d'Horizons, les réformes des retraites et la fin des 35 heures. Pour chacun, on donne le **diagnostic** (ce que
faisait la version 1.1), la **correction** (ou l'absence de correction, quand le mécanisme était correct), les
**résultats** et leur **degré de confiance**. Sauf mention, les chiffres sont des écarts à la référence de la mesure
simulée seule, lecture A, scénario central.
:::

| Mécanisme | Diagnostic de la version 1.1 | Décision en version 1.2 | Effet sur les résultats |
|:--|:--|:--|:--|
| SMIC à 1 700 € (LFI) | choc salarial agrégé (11 % de diffusion), aucun effet propre sur l'emploi peu qualifié : chômage +0,13 point | **corrigé** : cinq groupes de salaire, diffusion décroissante, perte d'emplois liée au coût relatif | chômage +0,9 point à 10 ans (0,5 à 1,4) |
| Successions (LFI) | érosion fixe de 10 % | **variantes** 25, 40 et 50 % ; central inchangé | dette à 10 ans : de −31 à −28 points pour le programme |
| IR en 14 tranches (LFI) | non simulé (barème non publié) | **ajouté** : trois barèmes hypothétiques | +2 Md€ nets (−3 à +9 selon le barème) |
| 100 Md€ (LFI) | pôle public bancaire hors budget uniquement | **comparé** à la dépense publique et à l'investissement public direct | voir tableau dédié |
| RSA (Horizons) | baisse de 30 % du **montant** | **corrigé** : baisse de 30 % des **effectifs**, dont une part de retours à l'emploi | emploi +94 000 à 10 ans |
| Retraites (trois candidats) | chaîne complète déjà présente | **vérifié** ; décomposition publiée | aucun changement |
| 35 heures (Horizons) | heures rémunérées depuis la v1.1 | **vérifié** ; variantes publiées | aucun changement |

## La hausse du SMIC : diffusion, coût du travail et emploi {#sec:v12-smic}

**Diagnostic.** En version 1.1, la hausse du SMIC de 15 % (1 478 € à 1 700 € nets) entrait dans le modèle comme une
hausse de 1,65 % du salaire moyen (11 % de « diffusion »), qui se résorbait ensuite par l'équation de salaire. La
perte d'emplois ne passait que par le coût salarial **moyen**. Or une hausse du SMIC ne change pas tous les salaires
de la même façon : elle augmente fortement le coût des salariés au voisinage du SMIC, peu celui des autres. Ce
**coût relatif** est ce qui détruit des emplois peu qualifiés (substitution par du capital ou par des salariés plus
qualifiés, moindre création d'emplois dans les secteurs de main-d'œuvre). Le résultat de la version 1.1 (chômage
+0,13 point) était donc trop faible. C'est une **simplification à effet matériel**, corrigée.

**Correction.** Le marché du travail salarié est découpé en cinq groupes de salaire. Pour chacun, on fixe la part de
l'emploi, la part de la masse salariale et la fraction de la hausse du SMIC qui s'y diffuse (tableau ci-dessous).

!!TAB_V12_SMIC_GROUPES!!

*Parts de l'emploi et de la masse : ordres de grandeur DARES/Insee (17 % des salariés directement concernés par la
revalorisation de janvier 2024) [H pour les groupes intermédiaires]. Diffusion : la hausse se transmet entièrement au
SMIC, puis de moins en moins dans la grille ; les études sur les revalorisations françaises trouvent des effets
nettement perceptibles jusqu'à 1,5 SMIC, faibles au-delà de 2 SMIC [H, ordres de grandeur de Koubi et Lhommeau 2007,
Gautier et al. 2023].*

Trois effets en découlent : (1) la **masse salariale** augmente de 3,0 % dans le cas central (1,9 à 4,4 %) ; la part
qui concerne les salariés au SMIC (1,2 %) est **permanente** — c'est une décision réglementaire, pas une tension du
marché du travail —, le reste se résorbe progressivement ; (2) l'**emploi** des groupes bas baisse, selon une
élasticité de l'emploi à son coût relatif de 0,6 (0,3 à 1,0 ; ordres de grandeur des évaluations des allègements de
cotisations sur les bas salaires, Cahuc et Carcillo 2012, Conseil d'analyse économique 2019), ce qui augmente le
chômage structurel d'environ 1 point en trois ans ; (3) l'**absorption** (marges, prix, emploi) est laissée aux
équations du modèle : le partage de la valeur ajoutée et l'équation de prix déterminent ce qui va aux prix et ce qui
réduit les marges. Le coût public direct (allègements généraux indexés sur le SMIC, bas salaires publics) reste de
9,9 Md€ par an.

!!TAB_V12_SMIC_VARIANTES!!

!!FIG:v12_smic_chomage|La hausse du SMIC, représentée par groupe de salaire, augmente durablement le chômage ; l'ampleur dépend surtout de l'élasticité de l'emploi au coût relatif.|Mesure L24 seule : chômage, écart à la référence (points). « ε » : élasticité de l'emploi peu qualifié au coût relatif. Source : modèle, version 1.2.!!

**Résultats.** Dans le cas central, la hausse du SMIC seule réduit l'emploi de 180 000 à cinq ans, augmente le
chômage de 0,5 point à cinq ans et 0,9 point à dix ans, élève le salaire réel moyen de 2,7 % et les prix de 2 %, et
réduit le PIB de 0,7 % à dix ans. Son effet sur le solde public est à peu près nul : le coût des allègements et la
hausse des allocations chômage sont compensés par les cotisations et l'impôt sur une masse salariale plus élevée.

::: {.retenir titre="degré de confiance"}
**Sens robuste, ampleur sensible.** Toutes les variantes donnent plus de chômage et des salaires plus élevés.
L'ampleur va du simple au triple (+0,45 à +1,4 point à dix ans) selon l'élasticité et la diffusion, deux paramètres
mal connus pour une hausse de 15 % en une fois, sans précédent récent en France. Le modèle ne représente ni le
« monopsone » (employeurs qui fixent les salaires bas, cas où une hausse modérée du salaire minimum peut ne pas
détruire d'emplois), ni les effets d'une hausse sur la productivité ou le turnover ; il ne représente pas non plus la
compression de la grille, qui peut réduire les incitations à la promotion. Ces omissions jouent dans des sens
opposés.
:::

## La fiscalité de LFI : successions et barème de l'impôt sur le revenu {#sec:v12-fiscalite}

### Les droits de succession

LFI chiffre la réforme des droits de succession à 20 Md€ par an. Le produit actuel des droits de mutation à titre
gratuit est d'environ 21 Md€ (2024) : la mesure revient à le doubler, ce qui est sans équivalent récent. La version
1.1 retenait une érosion de 10 % (comportements d'évitement : donations anticipées, assurance-vie, démembrement,
expatriation de patrimoines). Ce taux est **cohérent avec un rendement à assiette constante** mais **probablement
faible pour une hausse de cette ampleur** : la littérature empirique sur l'impôt sur les successions trouve des
élasticités de la base déclarée de 0,1 à 0,3 aux taux effectifs, plus élevées pour les très grands patrimoines, et
la Cour des comptes (2024) souligne le poids des dispositifs dérogatoires (pacte Dutreil, assurance-vie) dans
lesquels l'évitement se reporterait. Faute d'un dispositif détaillé publié, on ne retient pas de nouveau taux
central (10 %, inchangé) mais on publie trois variantes justifiées : 25 % (évitement par les dispositifs existants),
40 % (évitement et anticipation des transmissions), 50 % (en plus, départs et contentieux).

!!TAB_V12_SUCCESSIONS!!

Le rendement net passe de 18 Md€ (érosion 10 %) à 10 Md€ (50 %). Pour le programme entier, l'écart de dette à dix
ans passe de −31 à −28 points de PIB : le résultat n'en dépend pas qualitativement.

### Le barème de l'impôt sur le revenu à quatorze tranches

LFI propose un impôt sur le revenu « plus progressif à quatorze tranches » sans publier de barème. La version 1.1 ne
le simulait pas. Plutôt que d'inventer **un** barème, on en simule **trois**, qui encadrent les propositions
comparables (amendements du groupe LFI au projet de loi de finances, programme de 2022) : un barème **modéré** (taux
supérieur 55 %), un barème **central** (65 %) et un barème **fort** (90 % au-delà de 400 000 € par part, comme
dans les amendements de 2017-2020). Les trois commencent à 7 % au lieu de 11 % et ne modifient pas le seuil
d'imposition. Ce sont des **hypothèses du modèle, pas des engagements du candidat**.

!!TAB_V12_IR_BAREMES!!

!!TAB_V12_IR_RENDEMENTS!!

*Microsimulation OpenFisca-France sur l'échantillon ERFS-FPR, revenus 2025. Réaction des hauts revenus : élasticité
du revenu imposable de 0,1 / 0,2 / 0,35 (M13), appliquée au gain statique venant des foyers au-dessus de 82 341 € par
part.*

**Résultats.** Le rendement dépend entièrement du barème : de −2,3 Md€ (le barème modéré, avec une première tranche
à 7 %, **coûte** de l'argent) à +11,7 Md€ statiques pour le barème fort. Le barème central rapporte 3,2 Md€ statiques
et environ 2 Md€ après réaction des hauts revenus. Les foyers des déciles 5 à 9 de niveau de vie gagnent environ 100 €
par unité de consommation (baisse de la première tranche), le dernier décile perd environ 1 000 € (−1,4 %). Pour
le programme entier, l'effet est faible (moins d'un point de dette à dix ans).

::: {.retenir titre="degré de confiance"}
**Spéculatif quant au barème, robuste quant à l'ordre de grandeur.** Le chiffre dépend d'un barème que le candidat n'a
pas publié ; la seule conclusion robuste est qu'une refonte en quatorze tranches qui allège le bas du barème ne
rapporte, sauf taux très élevés en haut, que quelques milliards : ce n'est pas une source majeure de financement.
:::

## Les 100 Md€ de LFI : trois façons de les dépenser {#sec:v12-100md}

L'audit B (version 1.1b) a montré que le modèle ne peut représenter les 100 Md€ annuels du **pôle public bancaire**
qu'avec des hypothèses fortes (additionnalité, classement hors administrations publiques). Pour situer cette option,
on simule les **mêmes 100 Md€ par an** (montée en charge 2028-2030) sous d'autres formes, sans prétendre qu'elles
soient dans le programme : **C1** pôle public bancaire (traduction centrale : 50 % additionnels, hors budget) ;
**C2** dépense publique annuelle financée par l'État, sous trois natures — **fonctionnement** (consommation publique :
salaires, achats), **transferts** aux ménages, **subventions** aux entreprises (sous forme de baisse d'impôts de
production) ; **C3** **investissement public** direct (FBCF des administrations), avec trois hypothèses de
productivité du capital public — élasticité de la production 0,08 (infrastructures classiques, méta-analyse de Bom et
Ligthart 2014), 0,04 (investissements de transition dont le rendement marchand est plus faible ou plus lointain) et
0 (aucun effet d'offre). **Le rendement du capital public n'est appliqué qu'au scénario C3** : ni les transferts, ni
le fonctionnement ne créent de capital.

!!TAB_V12_100MD!!

*Chaque scénario est simulé seul, avec des taux exogènes (cas central) puis avec une banque centrale qui réagit à
l'inflation et une prime de risque qui réagit à la dette (« BCE et prime »). Importations : écart en % à cinq ans.*

!!FIG:v12_100md|À montant égal, l'investissement public est le plus favorable au PIB à long terme mais le plus coûteux en dette ; le pôle public bancaire n'améliore la dette que parce qu'il est hors budget ; la dépense de fonctionnement réduit le ratio de dette… par l'inflation.|Les 100 Md€ par an simulés seuls sous sept formes : PIB (%) et dette (points de PIB), écarts à la référence. Source : modèle, version 1.2.!!

Quatre enseignements :

1. **L'investissement public (C3) a le plus grand effet de long terme sur le PIB** (+3,4 % à dix ans avec une
   élasticité de 0,08, +2,2 % avec 0,04), parce qu'il est le seul à augmenter le PIB potentiel ; il est aussi
   **désinflationniste** à long terme (plus d'offre). Mais il coûte 22 points de dette à dix ans et 67 points à vingt
   ans (88 avec la prime de risque) : l'effet d'offre ne finance qu'une petite partie de la dépense. Sans effet
   d'offre, l'investissement n'est qu'une dépense de demande, plus importatrice (+5,7 % d'importations à cinq ans).
2. **Les transferts (C2b)** soutiennent la consommation à court terme (+2 % de PIB à cinq ans) mais n'augmentent pas
   la capacité de production ; ils coûtent 12 points de dette à dix ans. **Les subventions (C2c)**, sous forme de
   baisse d'impôts de production, ont le plus faible multiplicateur (les entreprises en épargnent l'essentiel à court
   terme) et le coût en dette le plus élevé (32 points à dix ans).
3. **La dépense de fonctionnement (C2a)** a le plus fort effet immédiat (+3,6 % de PIB à cinq ans : la consommation
   publique est directement du PIB, peu importée) et **réduit le ratio de dette** de 7 points à dix ans. Ce résultat
   ne signifie pas qu'elle s'autofinance : la dette augmente de **235 Md€** en euros courants à dix ans, mais le PIB
   nominal augmente de 8,5 % parce que les prix montent de 4,2 %. C'est l'effet « inflation » décrit au chapitre
   \ref{sec:resultats}, amplifié par des taux exogènes ; avec une banque centrale et une prime qui réagissent, la
   dette augmente de 6 points à vingt ans. **Ce résultat est hors du domaine où le modèle est fiable** : une
   dépense publique de 3 points de PIB qui ferait monter les prix français de 4 % ne laisserait pas les taux inchangés.
4. **Le pôle public bancaire (C1)** a des effets modestes (+0,4 % de PIB à dix ans) et **réduit** la dette de 6
   points, parce qu'il ne coûte rien au budget dans la traduction centrale et qu'il soutient l'activité. Ce résultat
   tient à deux hypothèses examinées par l'audit B : l'additionnalité de 50 % et le classement hors administrations
   publiques. Si les prêts étaient requalifiés en dépense publique, la dette augmenterait (volume d'audit).

Dans le programme complet de LFI, remplacer le pôle bancaire par de l'investissement public direct (C3) porte le PIB
de −1,6 % à +1,5 % à dix ans mais l'écart de dette de −31 à −5 points (+18 points à vingt ans) ; le remplacer par des
transferts donne un PIB de −0,9 % et une dette de −14 points.

!!TAB_V12_100MD_PROGRAMME!!

::: {.retenir titre="degré de confiance"}
**Robuste** : le classement des formes de dépense selon leur effet sur le potentiel (investissement > fonctionnement,
transferts, subventions) et leur coût budgétaire (le seul financement « gratuit » est celui qui sort du budget, et il
n'est gratuit que tant qu'il est hors budget). **Sensible** : l'ampleur de l'effet d'offre de l'investissement
(facteur deux entre 0,04 et 0,08). **Spéculatif** : la baisse du ratio de dette avec la dépense de fonctionnement
(effet d'inflation à taux inchangés).
:::

## Le RSA et la reprise d'emploi {#sec:v12-rsa}

**Diagnostic.** Horizons annonce une baisse de 30 % du nombre d'allocataires du RSA, par l'accompagnement et
l'activité obligatoire. La version 1.1 la traduisait par une baisse de 30 % du **montant** de l'allocation pour tous
les allocataires, ce qui n'est pas la mesure : moins d'allocataires n'est pas une allocation plus faible. Surtout, une
sortie du RSA vers l'emploi **n'est pas une perte sèche de revenu** : le salaire remplace le RSA, la prime d'activité
compense une partie de la perte, l'aide au logement baisse progressivement. C'est une **erreur de traduction**,
corrigée.

**Ce que gagne un allocataire qui reprend un emploi.** Le module M15 (offre de travail) raisonne sur des moyennes ;
pour vérifier ses ordres de grandeur, on a simulé avec OpenFisca-France des cas types (personne seule, sans enfant,
loyer de 500 €, législation 2026).

!!FIG:v12_rsa_cas_types|Reprendre un emploi augmente toujours le revenu disponible, mais le gain est réduit de moitié ou plus par la baisse du RSA, de l'aide au logement et de la prime d'activité.|Revenu disponible mensuel selon la situation, personne seule sans enfant, loyer 500 €, 2026. Frais de reprise (transport, garde) : 80 à 120 € par mois [H]. Source : OpenFisca-France 177, calculs du projet.!!

!!TAB_V12_RSA_CAS_TYPES!!

Au RSA, cette personne dispose de 877 € par mois (RSA et aide au logement). Avec un emploi au SMIC à mi-temps, elle
dispose de 1 210 €, soit 1 130 € après frais de reprise : un gain de 253 € pour 722 € de salaire net, soit un **taux
marginal implicite de 65 %**. À temps plein, le gain net atteint 688 € (taux implicite 52 %). La reprise d'emploi
rapporte donc toujours, mais beaucoup moins que le salaire : c'est le cœur du débat sur les « trappes à inactivité »,
que la prime d'activité réduit sans les supprimer. M15 suffit pour les effets moyens d'une modification des barèmes ;
il ne suffit pas pour une politique de **sorties** du dispositif, qui est désormais traitée par un canal propre.

**Correction.** Sur 1,85 million de foyers allocataires (12 Md€ de RSA versé), la baisse de 30 % représente 555 000
sorties. Une part reprend un emploi — un sixième, un tiers ou la moitié selon les variantes [H : les taux de sortie
vers l'emploi des allocataires accompagnés sont de l'ordre de 25 à 40 % à un an, DREES] — et perçoit la prime
d'activité (2 900 € par an en moyenne) ; les autres sortent sans emploi (radiation, non-recours, autres
ressources), ce qui est une perte sèche de revenu. L'économie budgétaire nette est de 3,1 Md€ dans le cas central ;
la moitié des emplois repris viennent du chômage, l'autre moitié de l'inactivité (hausse de la population active).

!!TAB_V12_RSA_VARIANTES!!

**Résultats.** L'emploi augmente de 45 000 à cinq ans et 94 000 à dix ans dans le cas central. Le chômage **augmente**
légèrement à cinq ans (+0,1 point) avant de baisser : le modèle traite les retours à l'emploi comme une hausse de
l'offre de travail que la demande absorbe progressivement. C'est une propriété du modèle (l'emploi y est déterminé
par la demande à court terme) ; une politique d'accompagnement réussie placerait plus vite les personnes sur des
emplois vacants. Le PIB augmente de 0,4 % à dix ans, la dette baisse de 0,35 point.

::: {.retenir titre="degré de confiance"}
**Sensible.** Le résultat dépend de la part des sorties vers l'emploi, qui n'est pas connue pour une politique de
cette ampleur. Les effets distributifs sont plus sûrs : les sortants sans emploi (deux tiers dans le cas central)
perdent l'essentiel de leurs revenus de transfert ; ils ne sont pas visibles dans les moyennes par décile.
:::

## Les réformes des retraites : pourquoi des effets si modérés sur les finances publiques {#sec:v12-retraites}

Les trois programmes modifient l'âge de départ : retour à 62 ans avec 40 annuités (LFI), 62 ans pour les carrières
longues (RN), 65 ans progressivement (Horizons). La chaîne d'effets a été vérifiée maillon par maillon : âge et durée
→ population active des seniors (par âge, avec les carrières longues) → emploi et chômage → pensions versées →
cotisations → revenus et consommation → solde public. **Aucune erreur n'a été trouvée.** La décomposition explique
pourquoi les effets budgétaires sont plus faibles qu'on ne l'attend.

!!TAB_V12_CHAINES!!

*Mesures simulées seules. Prestations et cotisations en points de PIB.*

Pour LFI, le retour à 62 ans retire 955 000 actifs à cinq ans, mais l'emploi ne baisse que de 211 000 : la plupart des
seniors qui partent plus tôt auraient été au chômage, en invalidité ou en emploi qui sera occupé par d'autres. Le
chômage baisse donc de 2 points. Les pensions augmentent (+0,5 point de PIB à dix ans) ; mais les allocations chômage
baissent, les salaires montent (marché du travail plus tendu), donc les cotisations aussi : **le solde ne se
dégrade que de 0,3 point de PIB à dix ans**. Le coût est surtout **réel** : le PIB est inférieur de 2,1 % à dix ans.
La mécanique est symétrique pour le report à 65 ans d'Horizons : il ajoute 600 000 actifs à dix ans, mais seulement
160 000 emplois ; le chômage augmente de 1,1 point ; les économies sur les pensions (0,1 point de PIB à dix ans, la
réforme étant progressive) sont en partie compensées par les allocations chômage.

Trois raisons expliquent la modération des effets : (1) les **situations des seniors** sont hétérogènes — une partie
ne travaille déjà plus au moment du départ (chômage, invalidité, inactivité), le module M9 distingue les carrières
longues et la part des seniors sans emploi ; (2) dans ce modèle, **l'emploi s'ajuste lentement** à la population
active, ce qui transforme pendant longtemps les actifs en plus en chômeurs (et inversement) ; (3) les **effets de
bouclage** (allocations chômage, salaires, cotisations) compensent une partie de l'effet direct sur les pensions.

::: {.retenir titre="degré de confiance"}
**Sens robuste, chiffrage du chômage probablement surestimé** (chapitre \ref{sec:resultats}). Les effets sur le PIB
potentiel sont robustes ; l'ampleur et la durée de l'effet sur le chômage dépendent de la vitesse d'ajustement de
l'emploi, plus lente ici que dans la plupart des modèles institutionnels.
:::

## La fin des 35 heures : heures, production par salarié et productivité horaire {#sec:v12-35h}

Horizons propose de porter la durée de référence à 37 heures, avec des heures supplémentaires rémunérées et
exonérées. Trois grandeurs doivent être distinguées : la **durée du travail** (+5,7 % d'heures par salarié à temps
plein concerné), la **production par salarié** (qui augmente moins que les heures si la productivité horaire
baisse : fatigue, rendements décroissants, heures « de présence ») et la **productivité horaire** (qui baisse
légèrement). La version 1.1 a corrigé l'erreur de la version 1.0 (heures non rémunérées) ; la version 1.2 vérifie la
cohérence et publie les variantes. La production augmente de 30 % de la hausse des heures dans le cas central (15 % et
70 % en variantes) ; les heures supplémentaires sont payées avec une majoration de 25 %, ce qui maintient le coût
horaire et augmente le salaire mensuel.

!!TAB_V12_35H!!

Le PIB augmente de 2 % à dix ans dans le cas central (1 à 4,6 %). L'**emploi baisse** (−174 000 à dix ans) parce que
la production par salarié augmente plus vite que la demande : à production donnée, on a besoin de moins de salariés.
Les prix baissent (−1,4 % à cinq ans), les salaires réels augmentent (+1,8 %). Le solde se dégrade (−0,4 point) à
cause de l'exonération fiscale et sociale des heures supplémentaires. Plus l'effet sur la production est fort, plus
le PIB augmente **et** plus l'emploi baisse à moyen terme.

::: {.retenir titre="degré de confiance"}
**Sensible.** La part de la hausse des heures qui se traduit en production est le paramètre clé ; il n'existe pas
d'estimation directe pour une hausse générale de la durée légale (les estimations portent sur sa baisse, 1998-2002).
La durée effective des salariés au forfait jours (cadres) ne change pas, ce que le modèle approxime en appliquant la
hausse à l'ensemble des salariés [H, effet probablement surestimé].
:::

## Les améliorations envisagées du modèle : lesquelles valent leur coût ? {#sec:v12-axes}

La consigne était de prioriser les améliorations qui changent les résultats et d'éviter une complexité
disproportionnée.

| Axe | Décision | Raison |
|:--|:--|:--|
| Segmentation du marché du travail (bas salaires, intermédiaires, cadres, seniors) | **faite pour le SMIC** (cinq groupes) ; seniors déjà distingués par M9 | c'est là qu'elle change les résultats (×7 sur le chômage dû au SMIC) ; ailleurs, les mesures n'ont pas d'effet ciblé par groupe |
| Microsimulation dynamique | **non retenue** ; remplacée par des cas types (RSA, ménage type) | coût élevé (vieillissement de l'échantillon, transitions), gain faible pour des effets macroéconomiques ; les cas types suffisent pour les questions de revenus individuels |
| Taux d'intérêt (OAT, conditions monétaires, crédit bancaire, délais, prime bancaire) | **partielle** : régime « BCE et prime » utilisé pour les scénarios C et pour le ménage type, avec un taux bancaire = OAT + marge, transmis en un an | le modèle complet de taux endogènes existe (régime de robustesse) ; le généraliser au cas central changerait le cadre de comparaison des versions précédentes |
| Segmentation de l'investissement | **faite par scénarios** (C1, C2a-c, C3, trois élasticités) | suffisant pour distinguer fonctionnement, transferts, subventions et FBCF sans nouveau bloc d'équations |
| Tests de cohérence et de robustesse | **faits** : 11 tests nouveaux (sens, monotonie, ordres de grandeur, cas types) ; identité de la dette vérifiée ; reproduction exacte de la version 1.1 | annexe \ref{sec:annexe-reproduction} |

::: {.audit titre="une erreur détectée par les nouveaux tests"}
Le test d'ordre de grandeur du SMIC a détecté une erreur d'unité dans la première implémentation (hausse exprimée en
fraction mais divisée une seconde fois par cent, d'où un effet cent fois trop faible). Elle a été corrigée avant la
campagne de simulation ; la campagne de LFI a été relancée. Les tests de la version 1.2 portent précisément sur ce
type d'erreur : un mécanisme nouveau doit produire un effet du bon signe et d'un ordre de grandeur plausible.
:::
