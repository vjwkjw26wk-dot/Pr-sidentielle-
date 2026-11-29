# Un ménage type : deux cadres moyens propriétaires {#sec:menage}

::: {.lecture titre="ce chapitre"}
Les moyennes macroéconomiques disent peu de choses de la situation d'un ménage particulier. Ce chapitre suit un ménage
précis pendant dix ans sous la référence et sous chacun des trois programmes. Les résultats **ne sont pas
généralisables** : ils illustrent les canaux par lesquels un programme atteint un ménage, et l'ordre de grandeur de
chacun. Les effets **directs** des mesures (impôt, salaire) sont séparés des effets **conditionnels** (taux
d'intérêt, patrimoine), qui dépendent d'hypothèses de marché plus fragiles.
:::

## Le ménage et les hypothèses

Deux personnes de 30 ans, pacsées (imposition commune, deux parts) : **P1**, cadre du secteur privé, 54 000 € bruts
par an ; **P2**, journaliste salariée, 37 000 € bruts par an, qui bénéficie de l'**allocation pour frais d'emploi des
journalistes** (7 650 € déduits du revenu imposable, article 81-1° du code général des impôts). Propriétaires de leur
résidence principale, financée par un **crédit immobilier à taux fixe de 3,4 %**.

Plusieurs informations manquent ; elles sont remplacées par des hypothèses explicites, qui ne bloquent pas l'analyse
et peuvent être modifiées dans `phase9/menage.py` :

| Information manquante | Hypothèse retenue [H] | Effet si elle est fausse |
|:--|:--|:--|
| Enfants | aucun | avec enfants : parts supplémentaires, impôt plus faible, effets des prestations familiales |
| Crédit : capital, durée, date | 280 000 € sur 25 ans, souscrit en janvier 2025 ; mensualité 1 387 € | proportionnel au capital ; seuils de renégociation peu sensibles |
| Valeur du logement | 330 000 € en 2025 | n'affecte que le patrimoine |
| Dépenses courantes | 55 % du revenu disponible de 2026, indexées sur les prix | n'affecte que la capacité d'épargne |
| Statut de P2 | journaliste non cadre, heures contractuelles | si P2 est au forfait jours, la variante « heures supplémentaires » d'Horizons ne s'applique pas |
| Carrière | salaires qui suivent le salaire moyen de l'économie | une promotion domine tous les effets des programmes |

**Ce qui est appliqué aux salaires.** Les salaires évoluent comme le salaire moyen par tête de la trajectoire
(référence ou programme), **à une exception près, qui est essentielle** : la hausse du SMIC de LFI n'est **pas**
appliquée à ce ménage — ni P1 (2,5 SMIC) ni P2 (1,7 SMIC) ne sont au SMIC. On retire donc du salaire moyen l'effet
propre de la mesure L24, et on ajoute seulement sa **diffusion** dans la grille au groupe de salaire de chacun :
0 % pour P1 et 10 % pour P2 dans le cas central (5 % et 20 % en variante haute), soit +1,5 % pour P2. De même, la fin
des 35 heures d'Horizons n'est pas appliquée à P1, cadre au forfait jours ; elle l'est à P2 en variante. Salaires
nets et nets imposables : OpenFisca-France (législation 2026). Impôt : barème des revenus 2025, seuils indexés sur
les prix ; pour LFI, barème central à quatorze tranches à partir de 2028 (hypothèse, section
\ref{sec:v12-fiscalite}).

## Revenus, impôt, pouvoir d'achat et épargne

!!TAB_V12_MENAGE!!

*Montants annuels en euros courants, sauf « revenu réel » (euros de 2026, déflatés par l'indice des prix du scénario).
« 1 an » : 2027 ; « 5 ans » : 2031 ; « 10 ans » : 2036. Épargne possible : revenu disponible − mensualités − dépenses
courantes.*

!!FIG:v12_menage|Pour ce ménage, les écarts entre programmes restent modestes à cinq ans (moins de 1 400 € par an) ; à dix ans, LFI est le plus favorable, essentiellement par la hausse générale des salaires que produit le modèle, et non par l'impôt.|Écart à la référence du revenu disponible réel (euros de 2026 par an) et de l'impôt sur le revenu (euros courants), scénario central. Source : modèle, OpenFisca-France, calculs du projet.!!

En 2026, le ménage dispose de 67 700 € par an après impôt sur le revenu (4 300 €) ; il rembourse 16 640 € par an
(taux d'effort de 25 %) et peut épargner environ 13 800 €. Dans la référence, son revenu réel reste stable : les
salaires suivent les prix, sans gain de pouvoir d'achat.

- **Mélenchon (LFI).** Le revenu réel est à peu près inchangé la première année, supérieur de 1 000 € à cinq ans et de
  3 000 € à dix ans (+4,4 %). Ce gain vient de la **hausse générale des salaires** que produit le modèle (marché du
  travail plus tendu après le retour à 62 ans, diffusion du SMIC, point d'indice), pas de la fiscalité : l'impôt du
  couple augmente de 2 000 € à dix ans, mais presque entièrement parce que ses revenus augmentent ; à revenus égaux,
  le barème central à quatorze tranches lui ferait payer **184 € de moins** que le barème actuel (première tranche à
  7 %). Avec le barème « fort », le couple perdrait 330 € de revenu réel par rapport au cas central ; avec une
  suppression de l'allocation des journalistes — **qui n'est pas annoncée** —, 1 300 €. Ce gain de salaire est le
  résultat le plus fragile du chapitre : il dépend de la façon dont le modèle transmet un marché du travail plus tendu
  à tous les salaires, y compris ceux des cadres.
- **Le Pen (RN).** Effets faibles : +270 € à cinq ans, +940 € à dix ans, par des prix un peu plus bas que les
  salaires (baisse de la TVA sur l'énergie). L'exonération d'impôt des moins de 30 ans ne s'applique pas : le couple
  a 31 ans en 2027.
- **Philippe (Horizons).** +1 330 € à cinq ans, +870 € à dix ans : les salaires nominaux progressent un peu moins que
  dans la référence (chômage plus élevé), mais les prix baissent davantage (désinflation). Si P2 effectue deux heures
  supplémentaires par semaine, payées et exonérées, le revenu du couple augmente de 2 700 € par an, au prix de
  88 heures de travail en plus par an.

::: {.retenir titre="ce que montre le ménage type"}
Pour un couple de cadres moyens sans enfant, **aucun des trois programmes ne change le revenu de plus de 5 % en dix
ans**. Les effets directs de la fiscalité annoncée sont faibles (quelques centaines d'euros) ; l'essentiel passe par
les salaires et les prix, c'est-à-dire par les mécanismes macroéconomiques les plus incertains du modèle. Une
promotion, un changement d'emploi ou un enfant pèseraient davantage.
:::

## Le crédit immobilier : taux souverain, taux bancaire et taux accessible au ménage

Trois taux doivent être distingués. Le **taux souverain** (OAT à dix ans) est le coût d'emprunt de l'État ; un
programme peut le modifier par la dette, l'inflation et la confiance des investisseurs. Le **taux bancaire** des
crédits à l'habitat suit l'OAT avec un décalage de quelques mois à un an, plus une marge qui dépend de la concurrence
et du coût de refinancement des banques. Le **taux accessible au ménage** dépend de son profil : un couple de cadres
avec un apport obtient en général un taux inférieur à la moyenne. En octobre 2026, le taux moyen des crédits à 25 ans
était de 3,57 % (Observatoire Crédit Logement/CSA) : le crédit du ménage à 3,4 % est **au prix du marché**.

!!TAB_V12_MENAGE_TAUX!!

*Taux accessible = 3,37 % en 2027 (3,57 % moins 0,2 point de décote de profil [H]), puis évolution de l'OAT de la
référence et de l'écart d'OAT du programme dans le régime « BCE et prime », avec un an de retard. Marge bancaire
constante [H].*

Dans ce régime, l'OAT baisse avec LFI (−0,4 point à dix ans : la dette en points de PIB baisse) et le RN (−0,2
point), elle monte avec Horizons (+0,2 point). **Ces écarts sont mécaniques** : ils découlent de la règle de prime de
risque du modèle, qui relie l'OAT au ratio de dette et à l'inflation. Le modèle ne représente pas la réaction des
investisseurs à l'annonce d'un programme, qui peut être rapide et forte dans les deux sens (choc de crédibilité,
écartement des primes). C'est pourquoi on présente aussi une grille de taux.

**Renégocier ?** Une renégociation (ou un rachat par une autre banque) n'est rentable que si l'économie de
mensualités sur la durée restante dépasse ses coûts : indemnités de remboursement anticipé (le plus faible de 3 % du
capital restant dû et de six mois d'intérêts), frais de dossier (1 000 € [H]), nouvelle garantie (1 % du capital [H]).

!!TAB_V12_MENAGE_RENEGOCIATION!!

!!TEXTE_V12_SEUILS!! Autrement dit, il faut une baisse d'environ 0,2 à 0,4 point du taux accessible pour qu'une
renégociation rapporte quelque chose, et d'un point pour qu'elle rapporte plus de 10 000 €. Dans le régime « BCE et
prime », seul LFI franchit ce seuil, à dix ans (taux accessible 2,85 %, gain net de l'ordre de 2 000 €). Ce gain est
**conditionnel** : il disparaît si la prime de risque réagit au programme dans l'autre sens. Pour un crédit à taux
fixe, **une hausse des taux ne coûte rien** au ménage : le risque est asymétrique, et c'est en cas de revente ou de
nouvel achat que la hausse se ferait sentir.

## Patrimoine et capacité de remboursement : des effets conditionnels

Le capital restant dû passe de 265 000 € en 2026 à 224 000 € en 2031 et 175 000 € en 2036. La capacité de
remboursement s'améliore dans tous les scénarios : le taux d'effort passe de 25 % en 2026 à 20 % en 2036 dans la
référence, 18 % avec LFI.

Deux effets patrimoniaux sont **conditionnels** et ne doivent pas être confondus avec les effets directs :

- **l'inflation allège la dette réelle** d'un crédit à taux fixe. Avec des prix supérieurs de 7,7 % à dix ans, le
  programme de LFI réduit la valeur réelle du capital restant dû d'environ 11 000 € de 2026 et la mensualité réelle
  de 85 € par mois. C'est un transfert des prêteurs vers les emprunteurs, qui n'existe que si l'inflation est plus
  forte **et** les taux fixes ;
- **la valeur du logement** dépend des prix immobiliers, que le modèle ne représente pas. Si le logement suivait les
  prix à la consommation de la référence, le patrimoine immobilier net du ménage serait d'environ 230 000 € en 2036 ;
  chaque variation de 10 % des prix immobiliers le modifie d'environ 40 000 €, soit bien plus que les écarts de revenu
  entre programmes. Une baisse durable des taux tend à soutenir les prix immobiliers, une hausse à les freiner ; on
  ne chiffre pas cet effet, faute de modèle du marché immobilier.

::: {.attention titre="à ne pas sur-interpréter"}
Ce ménage n'est pas représentatif : avec environ 45 000 € par unité de consommation, il appartient au dernier décile
de niveau de vie, n'a pas d'enfant, n'est pas au
SMIC, ne perçoit pas de prestations sociales. Pour un couple au SMIC, pour un retraité, pour un allocataire du RSA ou
pour un indépendant, les résultats seraient différents, et parfois de signe opposé. Le chapitre
\ref{sec:distribution} donne les effets moyens par décile.
:::
