# Qui gagne, qui perd ? Les effets distributifs {#sec:distribution}

## Ce que l'on peut mesurer, et ce que l'on ne peut pas

Le modèle mesure la répartition des mesures par la **microsimulation des ménages** (OpenFisca-France sur un
échantillon du recensement 2022, revenus de 2024) : pour chaque ménage, on calcule l'impôt sur le revenu et les
prestations avant et après réforme. C'est un effet **statique** : à revenus, emploi et prix inchangés. Il ne couvre
que les mesures qui modifient l'impôt sur le revenu, les prélèvements sur les revenus du capital, la TVA ou les
prestations sous condition de ressources.

::: {.attention titre="une couverture très incomplète"}
Pour les trois programmes, les mesures dont la répartition est mesurée ne sont qu'une petite partie des mesures qui
modifient les revenus des ménages :

| | Mesures microsimulées | Mesures importantes non réparties par décile |
|---|---|---|
| LFI | suppression du prélèvement forfaitaire unique, impôt sur la fortune | SMIC à 1 700 €, point d'indice, revalorisation de 10 % de prestations, garantie d'autonomie des jeunes, cantine gratuite, niches fiscales, retraite à 62 ans |
| RN | TVA à 5,5 % sur l'énergie (approchée par le taux normal) | retraite à 62 ans, exonération d'impôt des moins de 30 ans, part fiscale pleine au deuxième enfant, économies sur l'immigration |
| Horizons | baisse de 30 % du RSA (approximation d'une baisse des effectifs) | 37 heures et heures supplémentaires, 65 ans, suppression de postes publics |

Les graphiques suivants ne décrivent donc **pas** la répartition des programmes : ils décrivent celle de leurs
mesures microsimulées. Les transferts non ciblés de LFI et du RN (jeunes, familles) sont traités en masse, sans
répartition.
:::

## Les résultats statiques par décile

!!FIG:r_distribution_deciles|Les mesures microsimulées touchent des populations très différentes : les 10 % les plus aisés (LFI), tous les ménages de façon presque proportionnelle (RN), les 20 % les plus modestes (Horizons).|Variation du niveau de vie par décile due aux seules mesures microsimulées (%), effet statique, revenus 2024. Source : modèle (M4, M10, OpenFisca-France).!!

- **LFI** : la suppression du prélèvement forfaitaire unique et l'impôt sur la fortune réduisent le niveau de vie du
  dernier décile de 3,2 % (environ 2 300 € par unité de consommation et par an) ; les neuf autres déciles ne sont pas
  touchés par ces deux mesures. L'indice de Gini passe de 0,349 à 0,342.
- **RN** : la baisse de la TVA sur l'énergie augmente le niveau de vie de 0,4 à 0,5 % pour tous les déciles, un peu
  plus en proportion pour les plus modestes (l'énergie pèse plus dans leur budget), davantage en euros pour les plus
  aisés (265 € par unité de consommation pour le dernier décile, 28 € pour le premier). Les inégalités et la pauvreté
  varient très peu (taux de pauvreté de 17,3 % à 17,1 % à seuil inchangé).
- **Horizons** : la baisse de 30 % du RSA réduit le niveau de vie du premier décile de 8,3 % (environ 450 € par unité
  de consommation et par an) et du deuxième de 3,5 % ; un tiers des ménages de ces déciles est concerné. Le taux de
  pauvreté passe de 17,3 % à 17,6 % et le Gini de 0,349 à 0,353. Le programme décrit une baisse du **nombre**
  d'allocataires par l'accompagnement vers l'emploi, non une baisse du montant : la microsimulation, qui ne sait
  représenter qu'une baisse du montant, exagère probablement la perte des ménages restant au RSA et ignore les gains
  de ceux qui retrouveraient un emploi.

## Les effets macroéconomiques sur les revenus

Au-delà de l'effet statique, les programmes modifient l'emploi, les salaires, les prix et les transferts, donc le
revenu de tous les ménages. Le modèle ne les répartit pas par décile ; il en donne la moyenne (pouvoir d'achat,
chapitre \ref{sec:resultats}) : +2,7 % à cinq ans pour LFI, −0,9 % pour le RN, −0,7 % pour Horizons. Quelques
éléments de répartition peuvent néanmoins être déduits des mécanismes :

- les **retraités** bénéficient des réformes qui avancent l'âge de départ (plus de pensions versées plus tôt) et, pour
  LFI, de la revalorisation de prestations ; ils perdent avec le report à 65 ans (pensions versées plus tard) ;
- les **salariés au voisinage du SMIC** gagnent avec la hausse du SMIC de LFI si leur emploi est préservé, ce que le
  modèle suppose largement (effet emploi limité, hypothèse discutée au chapitre \ref{sec:incertitudes}) ;
- les **salariés à temps complet du privé** gagnent avec les heures supplémentaires exonérées d'Horizons, s'ils les
  effectuent ;
- les **actionnaires**, dont une partie importante réside à l'étranger, supportent les prélèvements sur les
  entreprises de LFI.

## Les générations

Les réformes des retraites redistribuent entre générations : avancer l'âge de départ augmente la durée de retraite
des générations concernées et leur pension totale, au prix de cotisations ou d'impôts plus élevés pour les actifs
(ou d'une dette plus forte, payée par les générations futures) ; le report à 65 ans fait l'inverse. Le module des
retraites calcule ces effets par génération (durée de retraite, âge effectif), mais pas leur incidence fiscale par
génération : le rapport ne présente donc pas de bilan générationnel chiffré, qui demanderait une comptabilité
générationnelle complète.
