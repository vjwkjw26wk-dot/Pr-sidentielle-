# Fiche IMM — Les effets économiques, démographiques et budgétaires des migrations en France

Chantier ouvert le 29 novembre 2026 (lacunes IMM-01, IMM-02, IMM-03). Module : `src/m29_migrations.py` (v0.1).
Statut des informations : [F] fait, [E] estimation, [H] hypothèse, [O] opinion (`labo/REGLES.md`). Sources : clés de
`labo/sources.yaml`.

## 1. Question et principe

Il s'agit d'un **cadre général** qui doit évaluer n'importe quelle politique migratoire ou n'importe quel scénario
démographique, et pas de traduire un programme. Aucun résultat n'est posé a priori : selon les populations, les
mécanismes et les horizons, les effets peuvent être positifs, négatifs ou ambigus. On simule toujours un **écart à la
référence** (projection Insee 2026 centrale : solde migratoire +150 000 par an à partir de 2030 [E, insee_proj_2026]).

## 2. Faits de base

| Grandeur | Valeur | Statut |
|---|---|---|
| Immigrés (2025) | 8,0 M, 11,6 % de la population ; 33 % sont devenus français | [F, insee_entrees_2024] |
| Étrangers (2025) | 6,3 M (9,1 %) ; étrangers hors UE au recensement 2022 : 3,9 M | [F] ; [F, rp2022] |
| Entrées d'immigrés | 313 200 en 2024 (347 000 en 2023) ; 46 % nés en Afrique, 27 % en Europe | [F] |
| Profil des entrants | âge médian 26 ans, un quart de moins de 19 ans, 53 % de femmes | [F] |
| Premiers titres (pays tiers) | 343 000 en 2024 ; 384 000 en 2025 (étudiants 31 %, familial 24 %, humanitaire 23 %, économique 14 %) | [F, dgef_titres_2024] |
| Solde migratoire | +271 000 en 2022 (+348 000 immigrés, −78 000 non-immigrés) ; hypothèse centrale Insee +150 000 | [F] ; [E] |
| Taux d'emploi des 15-64 ans | immigrés 62,4 %, descendants 58,1 %, sans ascendance migratoire 71,4 % (2024) | [F, insee_emploi_2024] |
| Selon la durée de séjour (RP 2022, 25-54 ans) | hommes : 64 % (< 5 ans), 77 % (5-9), 82 % (10-19), 81 % (20-29) ; femmes : 41, 53, 62, 66 % ; non-immigrés : 86 % (H), 82 % (F) | [F, rp2022] |
| Logement social (RP 2022, 15-64 ans) | 32 % des immigrés en HLM contre 14 % des non-immigrés | [F, rp2022] |
| Territoires | 37 % des immigrés en Île-de-France | [F, rp2022] |

## 3. Ce que dit la littérature

**Finances publiques.** Les approches comptables convergent vers une contribution nette **faible en valeur absolue**,
de l'ordre de ± 0,5 à 1 % du PIB, dont le signe dépend surtout du **traitement des biens publics purs** et de la
**structure par âge et par qualification**. Pour la France, l'OCDE trouve +1,0 % du PIB hors biens publics et
−0,85 % lorsqu'on impute aux immigrés une part des biens publics au coût moyen [E, ocde_2021_budget]. Le CEPII trouve
entre −0,5 % et +0,05 % sur 1979-2011 [E, cepii_2018_budget]. Le CAE souligne qu'une structure par âge favorable
compense une contribution individuelle plus faible, et que le résultat dépend fortement des qualifications
[E, cae_2021_focus]. Ce sont des estimations **de stock** : elles ne disent pas directement l'effet **marginal** d'une
variation de flux, que le module calcule.

**Marché du travail.** Pour la France, il n'y a pas de consensus sur les effets sur les natifs. Avec des salaires
rigides, Edo (2015) trouve des effets défavorables sur l'emploi des natifs en concurrence directe, sans effet sur leurs
salaires [E, edo_2015]. Borjas et Edo (2021) estiment, après correction de la sélection dans l'emploi, une élasticité
salariale de −0,7 à −1,0 pour les natifs du même groupe de qualification [E, borjas_edo_2021]. Ortega et Verdugo
trouvent une baisse des salaires des ouvriers natifs exposés à l'immigration peu qualifiée, hétérogène selon les
secteurs, sans effet négatif sur leur emploi, et une réallocation des natifs entre zones [E, ortega_verdugo]. Ces
effets sont **distributifs et locaux**. À l'échelle agrégée et à long terme, l'ajustement du capital les atténue (le
modèle bouclé le représente) ; ils ne sont pas encore représentés par groupe de qualification (lacune à ouvrir, voir §7).

**Démographie et retraites.** Un solde migratoire plus élevé accroît immédiatement la population active et les
ressources du système de retraite, puis, beaucoup plus tard, les pensions [E, cor_2026]. À l'horizon de 20 ans du
modèle, l'effet passe surtout par les cotisants.

**Intégration.** La formation linguistique a un effet positif mesuré sur la participation au marché du travail des
immigrés en France [E, lochmann2019]. Les trajectoires d'emploi progressent fortement pendant les 5 à 10 premières
années (ELIPA 2 ; recensement), et plus lentement pour les femmes et les réfugiés [F, elipa2].

## 4. Ce que fait le module (v0.1)

Il suit des **cohortes d'écart** par motif (travail, famille, études, humanitaire, UE, autres), sexe, âge et durée de
séjour : mortalité Insee, réémigration selon la durée, naissances (fécondité des immigrées 2,3 [F/E]), taux d'emploi
selon le motif, le sexe et la durée, chômage d'insertion, efficacité relative des emplois ; dépenses publiques par
usager (éducation, santé), prestations non contributives (familles, logement, minima avec la condition de cinq ans de
séjour du RSA [F]), asile, AME, pensions acquises au prorata de la durée en France. M8 reçoit : population active,
chômage structurel (composition), productivité moyenne (composition), consommation publique (volume) et prestations.
**Impôts et cotisations sont calculés par M8** (emploi, salaires, consommation), sans double compte.

Les quatre leviers sont distincts : **entrées** (par motif), **stock** (départs de personnes présentes, au profil
« séjour irrégulier » ou moyen), **composition** (réallocation entre motifs), **conditions** (prestations, AME, droit au
travail des demandeurs d'asile, intégration). La **variante démographique** (solde net visé) fait le pont avec les
variantes Insee et le COR.

**Calage des trajectoires d'emploi** sur le recensement 2022 : écart absolu moyen de 1,5 point sur 16 cellules (sexe ×
durée × âge), contre 5,0 points avant calage ; constante d'intégration τ = 7,3 ans (`validation_rp2022.md`).

## 5. Ce qui ne peut pas être correctement quantifié avec les données disponibles

| Mécanisme | Raison | Traitement |
|---|---|---|
| Effets sur les salaires et l'emploi des natifs par qualification | estimations divergentes, identification locale, pas de marché du travail segmenté dans le modèle (v1.2 non reconstruite) | non représenté en v0.1 ; à ouvrir avec la segmentation du SMIC (V12-01) ; fourchette publiée [E] |
| Logement : loyers, logement social, suroccupation | pas de bloc logement territorialisé ; élasticités françaises rares | mention qualitative ; données RP 2022 (HLM) à exploiter |
| Réactions des flux aux conditions d'accueil (« aimant social ») | une étude bien identifiée (Danemark : Agersnap, Jensen et Kleven, 2020) trouve une réaction forte des entrées aux prestations ; transposabilité à la France inconnue | non représenté en v0.2 (la restriction des prestations est statique) ; variante à construire |
| Prestations versées aux étrangers hors UE | pas de ventilation publique des montants CAF par nationalité | ordre de grandeur 11 % ± 3 points [H] ; part juridiquement protégée 35 % [H] |
| Séjour irrégulier (stock, emploi non déclaré) | pas de mesure statistique directe ; l'AME en donne une borne | profil [H], signalé comme tel |
| Capital humain des descendants, effets d'agglomération et d'innovation | horizon et identification | hors champ v0.1 |
| Coût administratif des éloignements et des contrôles | données budgétaires partielles | non représenté (à ajouter : coût par éloignement) |

## 6. Résultats

Voir `resultats/scenarios.csv` et la section correspondante du rapport (version 2.0). Les résultats sont présentés
avec leurs fourchettes et leur niveau de robustesse.

## 7. Prochaines étapes

1. Réponses aux critiques du Contradicteur (`IMM_redteam.md`) et confrontation aux cibles (`../confrontation/`).
2. Marché du travail segmenté par qualification (effets distributifs sur les natifs), une fois V12-01 réglée.
3. Ventilation des prestations par nationalité à partir de M4/OpenFisca (le recensement contient la nationalité).
4. Coût des éloignements ; logement social (RP 2022).
