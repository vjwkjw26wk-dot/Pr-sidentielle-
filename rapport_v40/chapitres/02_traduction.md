# La traduction des programmes
\label{ch:traduction}

Un programme électoral n'est pas une liste de paramètres. Le passage du texte au modèle, appelé **traduction**, est
l'étape où les hypothèses sont les plus nombreuses et les moins visibles. Ce chapitre l'expose mesure par mesure. Pour
chaque mesure significative, il indique ce que le modèle représente, ce qui est absent ou simplifié, les hypothèses
ajoutées faute d'information, et le sens du biais probable sur le résultat du candidat.

L'audit contradictoire de décembre 2026 a conduit à modifier la traduction de cinq mesures. Ces modifications sont
signalées par **[v4]** dans les tableaux.

**Lecture des tableaux.**

- *Biais* : sens de l'erreur probable sur le résultat publié. « Favorable » signifie que la traduction rend le programme
  plus favorable qu'une représentation plus fidèle ne le ferait.
- *Solidité* : étiquette la plus faible parmi les entrées déterminantes de la mesure :
  - [F] fait observé ;
  - [E] estimation ;
  - [L] littérature ;
  - [H] hypothèse ;
  - [O] affirmation du candidat.

## Mélenchon

| Mesure | Traduction dans le modèle | Représenté | Absent ou simplifié | Biais | Solidité |
|---|---|---|---|---|---|
| Fiscalité du patrimoine (PFU, ISF, taxe Zucman, successions) | recettes ciblées, érosion de l'assiette ; successions : érosion 25 % (10-40 %) et montée en charge sur 2 ans **[v4]** | recette nette, érosion | effet de demande des droits de succession ; recouvrement effectif de l'ISF et de la taxe Zucman | favorable (dette) | [O] montants, [H] érosion |
| Barème de l'IR à 14 tranches | barème hypothétique central (OpenFisca) | redistribution, offre de travail | barème non publié par le candidat | indéterminé | [H] |
| Fiscalité des entreprises et de la finance | impôts de production (effet prix permanent et IS **[v4]**), taux d'IS, recettes ciblées | recettes, incidence sur les salaires et les profits | canal d'investissement des impôts de production | favorable (dette) | [O]+[H] |
| Niches fiscales −22 Md€ | −11 Md€ de transferts aux ménages, +11 Md€ de cotisations | revenu, coût du travail | répartition micro au prorata des prestations, alors que les niches profitent surtout aux hauts revenus | défavorable (redistribution sous-estimée) | [H] |
| Point d'indice +10 % | salaire public ; inclus dans le PIB nominal **[v4]** ; micro : salaires alignés sur la masse salariale totale **[v4]** | revenu, dépense | — | corrigé (double compte de la v3.0) | [F] |
| **SMIC +15 %** | masse salariale +3 % à l'impact ; part permanente (salariés au SMIC) dans la courbe de salaire ; chômage de composition (substitution entre groupes, élasticité 0,6) ; diffusion par rang de salaire dans la micro **[v4]** | coût du travail, prix, marges, chômage structurel, compétitivité | persistance de la diffusion au-delà de 1,05 SMIC ; coût public des bas salaires publics compté en moindre recette | favorable à l'emploi si la diffusion est durable | [L]/[H] |
| Dépenses publiques (services, éducation, santé) | consommation publique (canal unique) | demande, emploi public | capital humain, qualité des services | défavorable (bénéfices non monétaires absents) | [O] |
| Pôle public d'investissement (100 Md€/an) | investissement hors APU, additionnalité 0,5 | demande, capital | coût public éventuel, requalification statistique | favorable (dette) | [H] |
| Retraite à 62 ans | règle d'âge, transmission 0,6, emploi des seniors | actifs, emploi, pensions | asymétrie entre abaissement et relèvement | voir chapitre \ref{ch:dette} | [E]/[H] |

## Le Pen

| Mesure | Traduction dans le modèle | Représenté | Absent ou simplifié | Biais | Solidité |
|---|---|---|---|---|---|
| **« Coût de l'immigration » (15 Md€)** | **[v4]** paquet migratoire explicite (encadré ci-dessous) au lieu de 15 Md€ de prestations retirées à population inchangée | population, population active, emploi, dépenses d'éducation et de santé par usager, prestations, AME | réactions migratoires (« aimant social ») ; nationalité absente de l'échantillon micro | v3.0 : favorable (−1,8 pt de dette en 2036) ; v4 : neutre | [O] annonce, [H] paquet |
| Contribution à l'UE −9 Md€ | recette sans effet de demande | solde | contentieux, fonds européens perdus | favorable | [O] |
| Économies de l'État −20,7 Md€ | autres dépenses publiques | solde | contenu (emplois, achats) | indéterminé | [O] |
| **Retraite à 62 ans, 168 trimestres, carrières longues** | règle d'âge et de durée, transmission 0,6, emploi des seniors, pensions | actifs, emploi, pensions, chômage | effet d'un **abaissement** de la durée (élasticité estimée sur une hausse) ; financement annoncé (15-20 Md€ d'économies non détaillées) non représenté | incertain (fourchette) | [E]/[H] |
| TVA sur l'énergie à 5,5 % | baisse équivalente du taux normal | prix, profits | énergie non distinguée | faible | [E] |
| Familles et exonérations (moins de 30 ans, part fiscale) | transferts aux ménages | revenu | répartition micro au prorata des prestations pour des baisses d'IR | défavorable aux classes moyennes dans la distribution | [O] |

\begin{encadre}{Le Pen : traduction de l'immigration (version 4.0)}
Le programme annonce 15 Md€ d'économies en 2027 (29 Md€ « en année pleine ») au titre du « coût de l'immigration ».
La v3.0 les traduisait par une baisse de 15 Md€ des prestations versées à l'ensemble des ménages résidents, sans
conséquence démographique. L'audit montre que ce montant n'est atteignable par aucune politique représentable.
\begin{itemize}
\item \textbf{Prestations.} Les prestations familiales, de logement et les minima versés aux étrangers hors UE
représentent environ 8 Md€ ; avec la suppression de l'AME, la borne absolue est d'environ 9 Md€ [F Cnaf, H part].
Compte tenu des protections constitutionnelles et européennes, la valeur défendable est d'environ 4 Md€.
\item \textbf{Flux migratoires.} Même l'arrêt total des entrées hors UE ne produirait que 5,9 Md€ d'économies directes
en 2031 et 12 Md€ en 2036, avec 1,9 million d'habitants de moins.
\end{itemize}
La v4.0 retient un paquet migratoire explicite [H] :
\begin{itemize}
\item entrées familiales et humanitaires réduites de moitié dès 2028 ;
\item 15 000 éloignements supplémentaires par an pendant cinq ans ;
\item prestations familiales, de logement et minima réservés aux nationaux et aux Européens, avec une part
juridiquement protégée de 60 % ;
\item suppression de l'AME, dont 35 \% de la dépense se reporte sur l'hôpital.
\end{itemize}
Ses effets sur la population (−600 000 personnes en 2036), la population active, l'emploi, la consommation, les
recettes et les dépenses par usager passent par le modèle. Les économies directes atteignent 4 Md€ en 2028 et
7,7 Md€ en 2036.

Dans la microsimulation, faute de nationalité dans l'échantillon, la baisse des prestations est répartie au prorata des
prestations perçues [H]. Le niveau de vie est mesuré sur les ménages présents dans les deux mondes.
\end{encadre}

## Philippe

| Mesure | Traduction dans le modèle | Représenté | Absent ou simplifié | Biais | Solidité |
|---|---|---|---|---|---|
| Fonction publique −250 000 agents | emploi public × coût moyen | dépense, emploi | gains de productivité annoncés | — | [O] |
| Retraite à 65 ans, 180 trimestres | règle d'âge progressive, emploi des seniors | actifs, emploi, pensions | — | voir chapitre \ref{ch:dette} | [E]/[H] |
| **Durée du travail 37 heures** | **[v4]** hausse de 5,7 % des heures pour la moitié de l'emploi [H 0,35-0,65], production par tête +0,7 × heures [H, Pencavel 2015], heures payées en totalité, exonération de cotisations ; plus de baisse implicite de l'emploi public | production, salaires, prix, exonération | dimension « heures » dans le modèle (emploi en personnes) | **effet sur l'emploi non interprétable** (encadré) | [H] |
| RSA −30 % des allocataires | effectifs, un tiers des sortants en emploi | transfert, population active, chômage structurel | — | favorable | [H] |
| **Bascule impôts de production / cotisations** | −25 Md€ d'impôts de production (effet prix permanent et IS **[v4]**), +25 Md€ de cotisations employeurs | cotisations : courbe de salaire et chômage structurel ; impôts de production : prix, marges, IS | coût d'usage du capital, effet en cascade (C3S) ; composition des aides supprimées | défavorable (emploi) ; intervalle de 0 à −730 000 emplois selon la composition | [H] |
| Investissement public | investissement des APU | demande, capital public | — | — | [O] |
| Allocation 350 €/mois et autres mesures non chiffrées | non représentées | — | — | défavorable au niveau de vie des familles | — |

\begin{encadre}{Philippe : pourquoi l'effet des 37 heures sur l'emploi n'est pas interprétable}
Le modèle ne connaît pas la durée du travail : il raisonne en personnes employées et en production par tête. Une hausse
des heures y devient une hausse de la production par personne. À demande donnée, il faut alors moins de personnes pour
produire la même quantité, et le modèle ne réabsorbe ce surcroît d'offre que lentement (49 \% en dix ans).

Le test de falsification le montre : plus les heures supplémentaires sont productives, plus le modèle détruit d'emplois
et plus la dette augmente. Une amélioration de l'offre qui dégrade durablement les finances publiques signale un défaut
de mécanisme, pas une propriété de la mesure. Les évaluations des 35 heures ne trouvent pas d'effet durable de la durée
légale sur l'emploi en personnes (Chemin et Wasmer 2009 ; Estevão et Sá 2008).

Le rapport publie donc l'effet de cette mesure sur la production et les finances publiques avec cette réserve, et ne
retient pas son effet sur l'emploi en personnes.
\end{encadre}

## Mesures non représentées ou non chiffrées

Des mesures sans montant ni contenu suffisant ne sont pas traduites :

- Le Pen : les économies sur les retraites (15-20 Md€) annoncées comme financement de la retraite à 62 ans, et la
  capitalisation ;
- Philippe : l'allocation familiale de 350 € par mois et plusieurs mesures non chiffrées ;
- Mélenchon : la planification écologique au-delà des montants d'investissement déclarés.

Le résultat compare donc le coût des mesures traduites à un financement nul pour les mesures non représentées.
L'absence des économies de retraite de Le Pen joue contre son programme, d'environ −2,5 à −3 points de dette en 2036
si elles étaient de 17,5 Md€.
