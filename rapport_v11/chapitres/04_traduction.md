# De la promesse au modèle : la traduction des programmes {#sec:traduction}

Un modèle ne lit pas un programme : il faut traduire chaque mesure en modification de ses variables (un taux, une
dépense, une règle de retraite). Cette traduction est l'étape la plus exposée aux erreurs et aux biais, parce que les
programmes sont rarement assez précis. Ce chapitre explique les règles suivies, montre les mesures qui pèsent le plus,
et détaille les trois traductions corrigées par l'audit.

## Les règles de traduction

1. **Le montant est celui du candidat.** Quand le candidat publie un chiffrage, le modèle simule « la mesure telle
   que chiffrée par le candidat », puis applique ses propres comportements (érosion d'assiette, bouclage
   macroéconomique). À défaut, le chiffrage d'un tiers cité ; à défaut, la mesure n'est pas simulée.
2. **Chaque hypothèse ajoutée est signalée [H]** et dispose d'une variante.
3. **Une mesure passe par un seul canal** (pas de double compte entre microsimulation et canal agrégé, ni entre
   investissement hors budget et investissement public).
4. **Une hypothèse de modélisation n'est jamais un engagement du candidat.** Quand le rapport écrit « additionnalité
   de 50 % », c'est une hypothèse de l'étude, pas une affirmation de LFI.
5. **Mêmes règles pour les trois candidats.** Les paramètres de comportement (érosion des recettes nouvelles,
   multiplicateurs, élasticités) sont les mêmes quelle que soit la mesure ou le candidat qui la porte.

::: {.lecture titre="le degré de couverture"}
Pour LFI, l'essentiel du budget 2027 publié est simulable mesure par mesure. Pour le RN et Horizons, la plus grande
partie des économies annoncées (140 et 150 Md€) n'est pas ventilée : la lecture A ne contient pour eux que les
mesures documentées, ce qui biaise mécaniquement leur solde de lecture A vers le bas. La lecture B corrige ce biais
de couverture, au prix d'une hypothèse sur la composition des économies.
:::

## Les mesures simulées

!!TAB_MESURES_PRINCIPALES!!

La liste complète, avec les sources, les montants, les canaux et les règles de traduction, figure en annexe
\ref{sec:annexe-corpus}. Les mesures non simulées sont listées avec leur motif (montant non publié, absence de canal
dans le modèle, variante de mandat).

## Les trois traductions corrigées par l'audit

### L'investissement de 100 Md€ par an porté par le pôle public bancaire (LFI)

**Ce que dit le programme.** LFI annonce 100 Md€ par an d'investissements de planification écologique portés par un
pôle public bancaire, hors budget de l'État, financés notamment par le relèvement du plafond du livret A (30 000 €) et
une centralisation accrue de l'épargne réglementée.

**Ce que faisait la version 1.0.** Les 100 Md€ étaient ajoutés intégralement à la demande d'investissement dès 2028,
sans montée en charge, sans éviction d'autres investissements, sans effet d'offre et sans aucun coût pour les comptes
publics. L'étude 1.0 qualifiait elle-même cette hypothèse de « borne haute ». En borne haute, la mesure contribuait
à elle seule à environ +1,7 % de PIB, −1,3 point de chômage et −6 points de dette à cinq ans, −27 points à vingt ans.

::: {.audit titre="pourquoi c'était un biais matériel"}
Trois raisons. (1) **Additionnalité** : une partie des investissements financés aurait été réalisée sans le pôle
public (programmes déjà engagés par l'État, les collectivités, la Caisse des dépôts, Bpifrance, les entreprises
énergétiques), et l'épargne réglementée mobilisée finance déjà des prêts (logement social, collectivités) qu'elle
cesserait de financer : c'est l'éviction financière. (2) **Montée en charge** : 100 Md€ représentent 3,3 points de
PIB, soit une hausse d'environ 14 % de l'investissement total du pays ; aucun calendrier n'est publié et les capacités
du bâtiment et des travaux publics ne s'ajustent pas en un an. (3) **Comptes publics** : un financement hors budget
n'est neutre pour la dette maastrichtienne que si l'organisme est classé hors des administrations publiques et prête
à des emprunteurs non publics à des conditions de marché ; une partie des projets (rénovation de bâtiments publics,
réseaux des collectivités) serait financée par des emprunteurs publics, dont la dette est comptée, et Eurostat peut
reclasser un organisme qui agit pour le compte de l'État.
:::

**Nouvelle architecture.** L'investissement additionnel est $I^{add}_t = a \times 100 \times m_t$ Md€ (en euros de
2025, indexés), où $a$ est l'**additionnalité nette** (part des projets qui n'auraient pas été réalisés, nette de
l'éviction des autres crédits financés par la même épargne) et $m_t$ la montée en charge. Une fraction $q$ de l'investissement
additionnel peut être réalisée par des emprunteurs classés dans les administrations (elle s'ajoute alors au déficit et
à la dette) ; le pôle lui-même peut être classé dans les administrations (son encours de prêts s'ajoute alors à la
dette brute). L'audit B du volume *Audit scientifique* détaille ces cas. Un effet d'offre optionnel applique
au capital additionnel l'élasticité du capital public.

| Paramètre | Basse | Centrale | Haute | Statut et justification |
|---|---|---|---|---|
| Additionnalité nette $a$ | 25 % | 50 % | 100 % (v1.0) | [H] aucune donnée ne permet de la mesurer ex ante ; 100 % est une borne, pas une valeur centrale |
| Montée en charge | 5 ans | 3 ans | immédiate (v1.0) | [H] aucun calendrier publié |
| Effet d'offre (élasticité) | 0 | 0 | 0,08 | [L] investissements de transition largement substitutifs (Pisani-Ferry et Mahfouz, 2023) ; 0,08 = capital public (Bom et Ligthart, 2014) |
| Part de l'investissement additionnel réalisée par des emprunteurs des APU $q$ | 0 | 0 | 0 | variantes à 50 % et 100 % (audit B) ; non tranchable sans le schéma du pôle |
| Collecte effective $c$ (part des 100 Md€) | — | 100 % | — | variante à 50 % (100 Md€ ≈ 80 % du flux annuel de placements des ménages) |
| Classement du pôle dans les APU | — | non | — | variante : encours des prêts ajouté à la dette brute |

La « basse » est défavorable à l'activité, la « haute » favorable. Le financement par l'épargne réglementée n'est pas
représenté comme une baisse de la consommation (l'épargne existe déjà) ; son effet passe par l'additionnalité nette.

### Les recettes nouvelles dites « neutres » (surtout LFI)

**Version 1.0.** Huit recettes de LFI (taxe sur les patrimoines de plus de 100 M€, taxe sur les multinationales,
taxe sur les services numériques, superprofits, transactions financières, rachats d'actions, crypto-actifs, fraude),
soit 39,4 Md€, et la baisse de la contribution du RN au budget européen (9 Md€) étaient traitées comme des recettes
**sans érosion d'assiette, sans montée en charge et sans incidence sur l'économie**, croissant comme le PIB nominal.

::: {.audit titre="pourquoi c'était un biais matériel"}
Ces recettes représentent 1,2 point de PIB de rendement supposé intégralement perçu. Or les mêmes impôts, quand ils
passent par un canal du modèle (impôt sur la fortune, prélèvement forfaitaire unique, impôt sur les sociétés), subissent
une érosion de 25 à 40 % : la règle n'était pas la même selon le canal. De plus, un prélèvement sur les entreprises
réduit leurs profits, donc leur autofinancement et leurs dividendes : il n'est pas neutre pour l'activité.
:::

**Correction.** Chaque recette est rattachée à une assiette avec une érosion et une incidence propres, identiques pour
tous les candidats :

| Assiette | Mesures | Érosion (basse / centrale / haute) | Incidence modélisée |
|---|---|---|---|
| Patrimoine | taxe sur les patrimoines > 100 M€ (L03) | celle de l'ISF du modèle : 10/25/50 % puis 15/35/50 % après 5 ans | aucune sur la demande (propension à consommer quasi nulle) |
| Entreprises | multinationales (L08), numérique (L09), superprofits (L10), rachats d'actions (L14) | 5 / 15 / 40 % | baisse des profits des sociétés (autofinancement, dividendes) |
| Finance | transactions financières (L13), crypto-actifs (L15) | 10 / 30 / 60 % | aucune sur la demande |
| Fraude | lutte contre la fraude fiscale (L16) | 0 / 25 / 50 % de non-réalisation, montée sur 3 ans | aucune |
| Union européenne | baisse de la contribution (P04, RN) | 0 % | aucune (moindre transfert vers l'étranger) ; risque juridique traité au chapitre \ref{sec:europe} |

Les droits de succession (L04), l'ISF (L02) et le prélèvement forfaitaire unique (L01) passaient déjà par des canaux
avec érosion : ils sont inchangés.

### La fin des 35 heures (Horizons)

**Version 1.0.** La durée de référence portée à 37 heures augmentait la production par salarié de 1,7 % (seuls 30 %
des heures supplémentaires se traduisent en production, hypothèse héritée de l'évaluation des 35 heures), **sans
hausse du salaire par salarié**. Le coût salarial unitaire baissait donc de 1,7 %, ce qui faisait baisser les prix de
plus de 2 % et améliorait artificiellement la compétitivité.

::: {.audit titre="pourquoi c'était une incohérence"}
Le programme décrit des heures supplémentaires **rémunérées** (« environ 1 000 € par an pour un salarié au SMIC ») et
exonérées de cotisations. Un gain de production par salarié sans hausse du salaire versé est incompatible avec ce
texte.
:::

**Correction minimale.** Les heures qui produisent sont rémunérées à la productivité horaire : le salaire par tête
augmente comme la production par tête (coût salarial unitaire inchangé à l'impact) ; l'exonération de cotisations sur
la rémunération supplémentaire est comptée en moindre recette. L'élasticité de la production à la durée est
conservée (0,3 au centre), avec une fourchette de 0,15 à 0,7.

## Ce que la traduction ne peut pas représenter

- **Les mesures non chiffrées** : barème de l'impôt sur le revenu à 14 tranches (LFI), fin des exonérations au-delà
  de 2 SMIC (LFI), économies sur les retraites (RN, 15 à 20 Md€), suppression de la CFE (RN), hausse de 20 % du salaire
  des enseignants, allocation familiale de 350 € et réduction de la durée d'indemnisation du chômage (Horizons).
- **Les mesures sans canal** : capitalisation (RN, Horizons), jours de carence, priorité nationale, contrôle des
  capitaux, blocage du prix des carburants, centrale nucléaire, fin du ZAN.
- **Les effets de crédibilité et de confiance** des annonces elles-mêmes.

Le chapitre \ref{sec:incertitudes} évalue ce que ces absences peuvent changer.
