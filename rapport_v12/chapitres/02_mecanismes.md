# Les mécanismes économiques dont on a besoin {#sec:mecanismes}

Ce chapitre rassemble les notions nécessaires pour suivre le reste du rapport. Chacune est présentée de la même
façon : une définition précise, l'intuition, un exemple chiffré, éventuellement une équation, la manière dont le
modèle l'utilise, et ses limites. Les notions sont regroupées en quatre familles : la **demande** (ce qui fait varier
l'activité à court terme), l'**offre** (ce qui détermine ce que l'économie peut produire durablement), les **prix et
les taux**, et les **finances publiques**. Le reste du rapport y renvoie au moment où elles servent.

::: {.lecture titre="ce chapitre"}
Les valeurs chiffrées citées pour « le modèle » sont celles de la configuration de référence (P4, régime R2 figé,
taux exogènes). Elles ne sont pas des vérités générales : d'autres modèles, construits avec d'autres hypothèses,
donnent d'autres ordres de grandeur, et l'encadré « limites » de chaque notion dit pourquoi.
:::

## La demande : ce qui fait bouger l'activité à court terme

### PIB réel et PIB nominal

::: {.notion titre="PIB réel, PIB nominal, déflateur"}
**Définition.** Le PIB nominal est la valeur, aux prix de l'année, de tout ce qui est produit en France en un an
(environ 3 000 Md€ en 2025). Le PIB réel (ou « en volume ») mesure la même production aux prix d'une année fixe : il
ne varie que si les quantités produites varient. Le rapport des deux est le **déflateur** du PIB, un indice de prix.

**Intuition.** Si tous les prix montent de 2 % sans que l'on produise davantage, le PIB nominal augmente de 2 % et le
PIB réel ne bouge pas. Le niveau de vie dépend du PIB réel ; les recettes fiscales et le ratio de dette dépendent du
PIB nominal.

**Équation.** $\;Y^{n}_t = P_t \, Y_t \quad\Rightarrow\quad g^{n} \approx g + \pi$, où $g$ est la croissance réelle
et $\pi$ l'inflation (du déflateur).

**Dans le modèle.** Les résultats d'activité (PIB, consommation, investissement) sont des écarts **en volume** ; les
ratios de finances publiques (solde, dette, recettes en points de PIB) sont rapportés au **PIB nominal**. Un
programme qui augmente les prix réduit donc mécaniquement son ratio de dette (effet dénominateur), même à PIB réel
inchangé : il faut le savoir pour lire correctement les résultats de dette (chapitre \ref{sec:resultats}).

**Limites.** L'effet dénominateur d'une inflation plus forte n'est pas un gain gratuit : il disparaît si les taux
d'intérêt s'ajustent à l'inflation (ce qui n'est pas représenté quand les taux sont exogènes) et il s'accompagne
d'une perte de pouvoir d'achat pour les revenus non indexés.
:::

### La propension marginale à consommer

::: {.notion titre="propension marginale à consommer (PMC)"}
**Définition.** Part d'un euro de revenu supplémentaire qui est dépensée en consommation (le reste est épargné).

**Intuition.** Un ménage modeste dépense presque tout euro supplémentaire ; un ménage aisé en épargne une grande
partie. Le même transfert de 1 Md€ n'a donc pas le même effet sur la demande selon à qui il est versé ou à qui il
est pris.

**Exemple.** Le modèle retient, la première année, une PMC de 0,90 pour le premier décile de niveau de vie, 0,72
pour le cinquième, 0,40 pour le dixième et 0,25 pour le centile le plus aisé (profil calibré, module M14). Prendre
1 Md€ au dernier centile réduit la consommation d'environ 0,25 Md€ ; verser 1 Md€ au premier décile l'augmente
d'environ 0,9 Md€.

**Dans le modèle.** L'équation de consommation agrégée (estimée sur 1997-2019) donne une élasticité de court terme
de la consommation au revenu disponible réel de 0,85 et un retour progressif vers une part de long terme ; le profil
par décile corrige cette réponse moyenne pour les mesures dont la microsimulation connaît la répartition.

**Limites.** Les PMC par décile ne sont pas estimées sur données françaises récentes ; le profil est une
calibration [H] encadrée par deux variantes (« plat » et « accentué »). Les ménages peuvent aussi anticiper des
hausses d'impôts futures et épargner davantage (équivalence ricardienne) : ce comportement, débattu empiriquement,
n'est pas représenté.
:::

### Le multiplicateur budgétaire

::: {.notion titre="multiplicateur budgétaire"}
**Définition.** Variation du PIB (en euros) provoquée par une variation d'un euro de dépense publique ou de
prélèvement, à un horizon donné : $\;k_h = \Delta Y_{t+h} / \Delta G_t$.

**Intuition.** Une dépense publique est un revenu pour quelqu'un : ce revenu est en partie consommé, ce qui crée un
autre revenu, et ainsi de suite. La chaîne s'arrête à cause des « fuites » : épargne, impôts, importations. Dans une
économie très ouverte comme la France, une partie importante de la demande supplémentaire part en importations.

**Exemple simple.** Avec une PMC de 0,6, un taux de prélèvement marginal de 0,4 et une propension à importer de 0,3,
le multiplicateur keynésien élémentaire vaut $1/(1 - 0{,}6\times(1-0{,}4) + 0{,}3) \approx 1{,}2$. Les prix, les taux
et le retour de l'économie à son potentiel le réduisent ensuite.

**Dans le modèle.** Multiplicateurs simulés (choc permanent de 16 Md€, soit 0,5 point de PIB, à partir de 2028) :

| Choc | 1 an | 5 ans | 10 ans | 19 ans |
|---|---|---|---|---|
| Consommation publique | 1,24 | 0,75 | 0,30 | 0,03 |
| Investissement public | 0,66 | 0,77 | 1,13 | 2,08 |
| Transferts aux ménages | 0,54 | 0,46 | 0,24 | 0,18 |
| Baisse des cotisations employeurs | 0,69 | 0,56 | 0,30 | 0,10 |
| Baisse de la TVA (taux normal) | 0,20 | 0,26 | 0,11 | 0,04 |
| Baisse des impôts de production | 0,09 | 0,03 | −0,04 | −0,02 |

La dépense publique de fonctionnement a l'effet de court terme le plus fort, qui s'estompe à mesure que l'économie
revient à son potentiel ; l'investissement public a un effet de court terme plus faible (contenu en importations)
mais croissant, parce qu'il accroît le stock de capital et la capacité de production.

**Limites et controverses.** Les estimations empiriques vont d'environ 0,3 à plus de 2 selon l'état de l'économie
(plus élevés en récession et quand les taux sont bloqués), la réaction de la banque centrale, la confiance et le mode
de financement. Les modèles « néo-keynésiens » à anticipations rationnelles donnent des multiplicateurs plus faibles
quand les ménages anticipent les impôts futurs ; les modèles post-keynésiens, plus élevés et plus persistants. Le
modèle du projet se situe dans la moyenne haute à court terme, la moyenne basse à long terme (chapitre
\ref{sec:robustesse}).
:::

### L'investissement et l'accumulation du capital

::: {.notion titre="investissement et stock de capital"}
**Définition.** L'investissement (formation brute de capital fixe) est l'achat de biens durables servant à
produire : machines, bâtiments, logiciels, infrastructures. Il s'ajoute au **stock de capital**, qui s'use chaque
année (dépréciation) : $K_t = (1-\delta) K_{t-1} + I_t$.

**Intuition.** L'investissement joue deux rôles : à court terme c'est une **demande** (on paie des entreprises de
construction, des fabricants d'équipements) ; à long terme c'est une **capacité de production** (le capital installé
permet de produire davantage). Le second effet est lent : avec $\delta = 4\,\%$, un investissement supplémentaire de
1 Md€ par an porte le capital à environ 8 Md€ au bout de 10 ans et 14 Md€ au bout de 20 ans.

**Dans le modèle.** L'investissement des entreprises répond à la demande (effet « accélérateur » : élasticité de
court terme 1,9 pour les sociétés non financières), au coût d'usage du capital (élasticité de long terme −0,18, peu
précise) et à l'autofinancement. L'investissement public augmente la productivité par le stock de capital public
(voir plus bas).

**Limites.** L'équation d'investissement des sociétés est le maillon le moins bien validé du modèle : en simulation
hors échantillon, elle surestime le niveau de 2024 d'environ 11 % (chapitre \ref{sec:modele}). Les effets
d'investissement très importants (plusieurs points de PIB) sont donc à lire avec prudence.
:::

### L'éviction de l'investissement privé

::: {.notion titre="éviction (« crowding out »)"}
**Définition.** Réduction de la dépense privée provoquée par une dépense publique (ou para-publique). Elle passe par
trois canaux : (1) **financier** — l'État ou un organisme public mobilise une épargne qui aurait financé d'autres
projets, ou fait monter les taux ; (2) **réel** — quand l'économie est au plein emploi, les ressources utilisées par
un projet ne sont plus disponibles pour un autre (main-d'œuvre, capacités du BTP) ; (3) **substitution** — le projet
financé aurait de toute façon été réalisé par un acteur privé.

**Exemple.** Si un pôle public finance 100 Md€ de projets dont 30 Md€ auraient été réalisés sans lui et 20 Md€
évincent d'autres crédits faute d'épargne supplémentaire, l'investissement réellement additionnel n'est que de
50 Md€ : c'est l'**additionnalité nette** (50 %).

**Dans le modèle.** Le canal financier passe par les taux (exogènes dans le régime principal, endogènes avec prime de
risque dans le régime « BCE + prime ») ; le canal réel par la fermeture d'offre (la demande en excès se résorbe) ; la
substitution n'est pas modélisée de façon endogène : elle est fixée par le paramètre d'additionnalité des mesures
concernées. C'est l'enjeu du programme d'investissement de 100 Md€ de LFI (chapitre \ref{sec:traduction}).

**Limites.** L'ampleur de l'éviction dépend de la situation : faible en récession avec des taux bas, forte au plein
emploi ou en période de tension sur les taux souverains. Elle n'est pas observable directement et doit être
supposée.
:::

## L'offre : ce que l'économie peut produire durablement

### PIB potentiel et écart de production

::: {.notion titre="PIB potentiel et écart de production (« output gap »)"}
**Définition.** Le PIB potentiel est le niveau de production compatible avec une utilisation normale des facteurs
(travail, capital) et une inflation stable. L'écart de production est l'écart relatif entre le PIB effectif et le
PIB potentiel : $\;\text{gap}_t = \ln Y_t - \ln Y^*_t$.

**Intuition.** À court terme, la production peut dépasser le potentiel (heures supplémentaires, capacités tendues)
ou rester en dessous (chômage élevé, machines inutilisées). À long terme, elle y revient : c'est la demande qui
s'ajuste à l'offre. Une mesure qui ne change que la demande a donc des effets transitoires ; une mesure qui change
l'offre (population active, productivité, capital) a des effets durables.

**Équation (modèle).** $\;\ln Y^*_t = \alpha \ln K_t + (1-\alpha)\ln\big(L_t (1-u^*_t)\big) + \ln A_t$, avec
$\alpha = 0{,}35$, $L$ la population active, $u^*$ le chômage structurel et $A$ la productivité globale.

**Dans le modèle : la « fermeture d'offre ».** Un supplément de demande résorbe chaque année 20 % de l'écart de
production ($\rho = 0{,}2$) et les agents anticipent 75 % des révisions du potentiel ($\theta = 0{,}75$). Ce mécanisme
représente de façon résumée des canaux absents du modèle (politique monétaire, taux de change réel, confiance). Il
gouverne le passage du court au long terme : avec $\rho = 0{,}1$ les effets de demande durent deux fois plus
longtemps.

**Limites.** Le potentiel ne s'observe pas ; ses estimations sont révisées. L'idée que l'économie revient
toujours à un potentiel indépendant de la demande est contestée par les tenants de l'**hystérèse** (une récession
durable détruit du capital humain et physique et abaisse le potentiel). Le modèle n'a pas d'hystérèse : c'est une
hypothèse favorable aux politiques de consolidation à long terme.
:::

### Productivité du travail et productivité globale des facteurs

::: {.notion titre="productivité"}
**Définition.** La **productivité apparente du travail** est la production par emploi (ou par heure). La
**productivité globale des facteurs** (PGF) est la part de la croissance qui ne s'explique ni par davantage de
travail ni par davantage de capital : progrès technique, organisation, qualification.

**Intuition et exemple.** Si l'emploi augmente de 1 % et la production de 1,7 %, la productivité par tête augmente
d'environ 0,7 %. La référence du modèle suppose, après 2031, une croissance de long terme de la productivité par tête
de 0,7 % par an (hypothèse centrale du Conseil d'orientation des retraites).

**Dans le modèle.** Les mesures agissent sur la productivité par quatre voies seulement : le capital (investissement),
le capital public (élasticité 0,08), la recherche et développement, et la durée du travail. Il n'y a pas d'effet de
l'éducation, de la concurrence ou de la qualité des institutions.

**Limites.** C'est le paramètre le plus déterminant à vingt ans et le moins bien connu : 0,3 point de productivité
en plus ou en moins par an fait 6 % de PIB d'écart en 2046. Les comparaisons à vingt ans entre programmes ne
dépendent heureusement que des **écarts** de productivité que les programmes induisent, et non du niveau de la
référence.
:::

### Chômage structurel et population active

::: {.notion titre="population active, emploi, chômage"}
**Définition.** La **population active** $L$ regroupe les personnes en emploi $N$ et les chômeurs ; le taux de chômage
vaut $u = 1 - N/L$. Le **chômage structurel** $u^*$ est le chômage qui subsiste quand l'économie est à son potentiel
(appariements imparfaits, institutions du marché du travail, coût du travail au bas de l'échelle).

**Intuition — la confusion à éviter.** Le chômage peut baisser pour deux raisons opposées : parce que l'emploi
augmente, ou parce que la population active diminue. Avancer l'âge de la retraite fait sortir des seniors de la
population active : à emploi presque inchangé à court terme, le chômage baisse, alors que l'économie produit moins.

**Exemple chiffré.** Population active 31 millions, emploi 28,6 millions : chômage 7,7 %. Si 300 000 seniors partent
plus tôt à la retraite et que 200 000 emplois disparaissent avec eux (les autres sont repris par des chômeurs), la
population active tombe à 30,7 millions, l'emploi à 28,4 millions : le chômage baisse à 7,5 %, l'emploi a baissé.

$$\Delta u \approx \frac{N}{L}\left(\frac{\Delta L}{L} - \frac{\Delta N}{N}\right).$$

**Dans le modèle.** La population active vient des projections démographiques de l'Insee et du module des retraites
(âge de départ, durée d'assurance) ; elle réagit aussi aux incitations financières (M15). L'emploi est déterminé par
la production et le coût du travail, avec un ajustement progressif. Le rapport présente donc toujours **ensemble**
l'emploi, la population active et le chômage.

**Limites.** Le modèle ajuste lentement l'emploi à une variation de la population active : le chômage absorbe la
différence pendant plusieurs années. Pour de grands chocs d'offre de travail (réformes des retraites), l'ampleur et la
durée de l'effet sur le chômage sont peu fiables (chapitre \ref{sec:incertitudes}).
:::

### Capital public et rendement de l'investissement public

::: {.notion titre="capital public"}
**Définition.** Stock d'infrastructures, de bâtiments et d'équipements des administrations. Son **élasticité** mesure
l'effet sur la production d'une hausse de 1 % de ce stock.

**Exemple.** Avec une élasticité de 0,08 (méta-analyse de Bom et Ligthart, 2014) et un capital public de 55 % du PIB,
10 Md€ de capital public supplémentaire (0,33 % du PIB, soit 0,6 % du stock) augmentent la production d'environ
0,05 %. Le rendement annuel implicite est d'environ $0{,}08/0{,}55 \approx 15\,\%$ du montant investi : c'est un
rendement élevé, qui suppose des projets bien choisis.

**Dans le modèle.** Appliqué à l'investissement public des programmes (adaptation climatique, fonds d'adaptation),
avec une dépréciation de 4 % par an et un effet à partir de l'année suivant l'investissement.

**Limites.** L'élasticité varie de 0 à plus de 0,2 selon les études, les pays et le type d'infrastructure ; elle est
plus faible pour les investissements de remplacement ou de transition (remplacer une centrale fossile par une
centrale décarbonée ne produit pas davantage d'électricité). Pour cette raison, le rapport n'applique pas
d'effet d'offre, dans le scénario central, aux investissements de transition financés hors budget (chapitre
\ref{sec:traduction}).
:::

## Les prix et les taux

### Inflation, salaires et anticipations

::: {.notion titre="inflation et anticipations"}
**Définition.** L'inflation est la hausse générale des prix. Les **anticipations** d'inflation sont ce que les agents
(salariés, entreprises, épargnants) pensent qu'elle sera ; elles pèsent sur les salaires négociés et les prix fixés.

**Intuition.** Quand le chômage est bas, les salariés obtiennent des hausses de salaire plus fortes ; les entreprises
les répercutent dans leurs prix ; les prix plus élevés réduisent le pouvoir d'achat et la compétitivité, ce qui freine
l'activité. C'est la **courbe de Phillips**. Si les anticipations sont bien « ancrées » (on croit que la BCE
ramènera l'inflation à 2 %), un choc de prix est transitoire ; sinon, il peut s'auto-entretenir.

**Dans le modèle.** Les salaires suivent les prix passés et la productivité, avec un terme de tension
(−0,4 point de croissance du salaire par point de chômage au-dessus de sa tendance). Les prix de valeur ajoutée
suivent les coûts. Deux variantes d'« ancrage » doublent ou divisent par deux ces réactions.

**Limites.** L'épisode inflationniste de 2022-2023, hors du domaine d'estimation, est mal reproduit (prix
sous-estimés de 3,2 % en 2024 en rétrosimulation). Les hausses importantes du SMIC, du point d'indice ou des
prestations (programme LFI) sont donc à la limite du domaine où les équations de prix sont fiables.
:::

### Taux nominal, taux réel et coût du capital

::: {.notion titre="taux d'intérêt nominal, réel, coût du capital"}
**Définition.** Le taux **nominal** est celui qui est payé ; le taux **réel** retranche l'inflation : $r = i - \pi$.
Le **coût d'usage du capital** est ce que coûte, par an, l'utilisation d'un euro de capital : intérêt réel, plus
dépréciation, corrigé de la fiscalité : $\;c = p_I\,(r + \delta)\,\frac{1 - \tau z}{1 - \tau}$ ($\tau$ : impôt sur les
sociétés, $z$ : déductions).

**Exemple.** Avec une OAT à 4,9 % et une inflation de 2 %, le taux réel est de 2,9 %. Une hausse de l'impôt sur les
sociétés de 25 % à 30 % augmente le coût d'usage d'environ 3,4 % (avec $z = 0{,}6$), ce qui réduit l'investissement
de long terme d'environ 0,6 % avec l'élasticité du modèle (−0,18).

**Dans le modèle.** Le taux de l'OAT à 10 ans est exogène dans le régime principal ; le taux apparent de la dette
publique s'en rapproche à mesure que les titres arrivent à échéance (portefeuille par cohortes d'émission, durée de
vie moyenne de 7 ans) ; le taux des crédits aux entreprises et aux ménages en dépend.

**Limites.** Des taux exogènes signifient qu'un programme ne modifie pas les taux. C'est une simplification
importante pour des programmes qui changent fortement le déficit : le régime « BCE + prime » la lève partiellement.
:::

### La prime de risque souveraine

::: {.notion titre="prime de risque souveraine"}
**Définition.** Écart entre le taux auquel emprunte la France et celui d'un emprunteur jugé sans risque de même
monnaie (l'Allemagne) : l'écart OAT-Bund.

**Situation actuelle.** Cet écart, d'environ 70 points de base fin 2025, a dépassé 100 points de base fin septembre
2026 et atteint 170 points de base le 22 octobre 2026 ; l'OAT à 10 ans a franchi 5 %. C'est le contexte dans lequel
le rapport est écrit : la référence du modèle retient l'OAT d'octobre 2026 (4,89 % en moyenne mensuelle).

**Intuition.** La prime rémunère le risque de défaut, d'inflation ou de sortie de la zone euro perçu par les
investisseurs. Elle augmente avec la dette, les déficits, l'incertitude politique et les conflits avec les règles
européennes, de façon non linéaire (elle peut brusquement s'emballer).

**Dans le modèle.** Estimée sur un panel de pays de la zone euro : quelques points de base par point de dette et par
point de déficit [E, fragile]. Elle n'agit que dans le régime « BCE + prime » et dans la variante de tension
européenne. Elle n'intègre ni effet de crédibilité ni effet d'annonce.

**Limites.** C'est l'un des risques les plus importants pour les finances publiques et l'un des moins bien
modélisables : aucune équation estimée sur le passé ne prévoit une crise de confiance.
:::

## Les finances publiques

### Solde primaire et effet « boule de neige »

::: {.notion titre="solde primaire, charge d'intérêts, effet boule de neige"}
**Définition.** Le **solde public** est la différence entre recettes et dépenses des administrations ; le **solde
primaire** est le solde hors charge d'intérêts. La dette évolue selon l'identité

$$d_t = \underbrace{\frac{1 + i_t}{1 + g^n_t}\, d_{t-1}}_{\text{dette héritée}} \; - \; sp_t \; + \; af_t
\quad\Longleftrightarrow\quad
\Delta d_t = \underbrace{\frac{i_t - g^n_t}{1+g^n_t}\, d_{t-1}}_{\text{effet boule de neige}} - sp_t + af_t,$$

où $d$ est la dette en % du PIB, $i$ le taux apparent, $g^n$ la croissance nominale, $sp$ le solde primaire en % du
PIB et $af$ les ajustements stock-flux.

**Intuition.** Quand le taux d'intérêt payé dépasse la croissance nominale ($i > g^n$), la dette grossit d'elle-même
même avec un budget primaire à l'équilibre : c'est la boule de neige. Il faut alors un excédent primaire pour la
stabiliser.

**Exemple.** Avec $d = 120\,\%$, $i = 3{,}5\,\%$ et $g^n = 2{,}8\,\%$, la boule de neige ajoute
$0{,}7/1{,}028\times 120 \approx 0{,}8$ point de PIB de dette par an ; un déficit primaire de 2 points porte la hausse
à 2,8 points par an.

**Dans le modèle.** Le rapport décompose chaque année la variation de la dette en (1) solde primaire, (2) intérêts,
(3) croissance réelle, (4) inflation (effet dénominateur), (5) ajustements (chapitre \ref{sec:resultats}).

**Limites.** Le taux apparent réagit lentement au taux de marché (renouvellement par cohortes) ; une hausse durable
des taux de marché n'apparaît dans la charge d'intérêts qu'au fil des années.
:::

### Élasticité fiscale et érosion des assiettes

::: {.notion titre="élasticité fiscale, érosion d'assiette, rendement statique et dynamique"}
**Définition.** Le **rendement statique** d'une mesure fiscale est la recette obtenue en appliquant le nouveau barème
aux assiettes actuelles. Le **rendement net** tient compte de la réaction des contribuables : optimisation, report,
moindre déclaration, départ, baisse des volumes. L'**érosion** est la part du rendement statique perdue. L'**élasticité
du revenu imposable** au taux net de prélèvement résume cette réaction.

**Exemple.** Le prélèvement forfaitaire unique sur les revenus du capital rapportait environ 0,6 Md€ par point. En
porter le taux de 30 % à 45 % rapporte 9 Md€ en statique ; avec une élasticité des revenus distribués de 0,5, la
perte est d'environ $0{,}5 \times 0{,}45/0{,}55 \approx 41\,\%$, soit un rendement net d'environ 5,3 Md€.

**Dans le modèle.** Érosion différenciée selon les assiettes (module M13 et version 1.1) : hauts revenus d'activité
(élasticité 0,2), revenus du capital (0,5), patrimoine (25 % la première année, 35 % après cinq ans), successions
(10 %), prélèvements sur les entreprises (15 %), transactions financières (30 %), lutte contre la fraude (25 % de
non-réalisation, montée en charge sur trois ans). Chaque valeur a une fourchette basse et haute.

**Limites.** Les élasticités sont transposées d'études portant sur des réformes de taille plus modeste ; pour des
prélèvements nouveaux et importants (taxe sur les patrimoines de plus de 100 M€, taxe universelle sur les
multinationales), l'érosion est très incertaine et dépend de dispositifs anti-évasion qui ne sont pas encore écrits.
:::

### La soutenabilité de la dette

::: {.notion titre="soutenabilité de la dette"}
**Définition.** Une dette est dite soutenable si l'État peut continuer à la servir sans défaut ni ajustement
irréaliste, compte tenu des taux, de la croissance et du solde primaire qu'il peut politiquement dégager. Il n'existe
pas de seuil universel.

**Critère pratique.** Le solde primaire qui stabilise le ratio de dette vaut $sp^* = \frac{i - g^n}{1+g^n}\,d$. Avec
$d = 120\,\%$, $i = 4\,\%$ et $g^n = 3\,\%$, il faut un excédent primaire d'environ 1,2 point de PIB ; la France est
en déficit primaire d'environ 3 points en 2026.

**Dans le modèle.** Deux grandeurs sont toujours distinguées : le **niveau** de la dette (qui dépend surtout de la
référence et de l'hypothèse de taux) et l'**écart** de dette dû à un programme (qui dépend surtout du programme). Les
niveaux à vingt ans sont conditionnels ; les écarts sont plus robustes.

**Limites.** La soutenabilité dépend aussi de facteurs que le modèle ne représente pas : structure de détention de la
dette, crédibilité des institutions, soutien de la BCE (instrument de protection de la transmission), règles
européennes.
:::
