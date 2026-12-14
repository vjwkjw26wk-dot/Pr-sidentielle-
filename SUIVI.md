# Suivi de la feuille de route post-audit (décembre 2026)

Fichier de suivi centralisé demandé par le mandat du 9 décembre 2026. Mis à jour à chaque étape.
Branches : `v40-reconstruction` (point de restauration v4.0), `lot0` (travail courant, lots 0 et 1).
Registre des lacunes : `labo/registre_lacunes.yaml` (entrées L0-*, L1-*, L2-*).

## Tableau de bord

| Lot | État | Critère de passage | Validé ? |
|---|---|---|---|
| 0 Sécurisation | **terminé** | v4.0 reproductible, configurations isolées | oui : tableau du doc 38 reproduit (écarts ≤ 0,1 pt), isolation, figeage, non-régression, temps |
| 1 Dette | **largement fait** | taux endogènes, référence crédible | taux endogènes : oui ; écart à la Commission décomposé (L1-06) ; vieillissement (p7) ; règle D corrigée |
| 2 Croissance | en cours | décomposition EU KLEMS | décomposition reproduite ; L2-00/L2-02 : critère atteint dans pE8 ; capital humain branché (pF1 : seniors par éducation ; pF1_hc : composition dans la référence) ; R&D, capital public : forfaits de traduction (à endogénéiser) |
| 3 Métiers | commencé | tensions et apprentissage | matrice et départs (Métiers 2030 : ordre de grandeur) |
| 4 Ménages | **commencé** (13 déc.) | micro-macro < 1 %, niveau de vie élargi | M43 : services publics par décile (Insee CND 2023) ; patrimoine financier des ménages suivi (m42) |
| 5 Incertitude | **commencé** (13 déc.) | intervalles, émulateur | émulateur additif des conventions structurelles (ρ, Z, φ, commerce) : intervalles et probabilités d'ordre |
| 6 Optimisation | non commencé | MVPF, Pareto | — |
| 7 Interface | non commencé | trois niveaux | — |

## D8 (13 décembre 2026)

Audit de cohérence (rapport `labo/fiches/D8/RAPPORT.md`, audits A1 et A2 dans `labo/fiches/D8/agents/`). Écart
Mélenchon retrouvé et corrigé à la source (hors APU porté par S11, prélèvements sur le patrimoine, SMIC, seniors, TVA
sur Z) ; PEN dans le moteur avec revenus tirés des stocks (v3). Candidate comptable **pE8** (non validée) ; allocation
de Z et ρ restent déterminants (L2-D8b, L2-E1) ; Le Pen et Philippe gardent un écart (L2-D8a).

Registre des configurations E : pE1 (φ, p) → pE2 (commerce) → pE3 (ρ 0,20) → pE6 (Z en consommation, comptes
extérieurs v2) → pE7 (routage des flux des mesures) → **pE8** (comptes extérieurs v3, TVA sur Z) ; sensibilités pE8_r10,
pE8_r35, pE8_sansZ, pE8_zf (60/40 sans capital), pE8_zk (écartée) ; pE4, pE5 écartées. Toutes conservées.

## D7 (13 décembre 2026)

ρ = 0,20 central provisoire (arbitrage de Jean), 0,10 et 0,35 en sensibilité. Sensibilité à ρ décomposée (PIB nominal
et recettes pendant la transition ; pas de seuil). Chômage de référence R2 9,8 % expliqué par l'effort de la règle
(R0 au chômage structurel). Comptes bouclés pour la référence dans **pE6** (Z attribué à la consommation, revenus
secondaires) ; PEN suivie. pE3/pE6 **non validées** : écart comptable Mélenchon (L2-D7c), revenus de la PEN, référence
RD (L2-D7d), ρ (L2-E1). Rapport : `labo/fiches/D7/RAPPORT.md`.

## Consolidation E (11 décembre 2026)

Candidate provisoire **pE3** = pC5 + φ 0,25 et participation p 0,65 sur l'emploi public (D4) + demande mondiale et
tendances de commerce cohérentes (D6) + vitesse de Z ρ = 0,20 (D5). p13 et pC5 inchangées ; non-régression p5 : 0,0.
Synthèse : `labo/fiches/D4/SYNTHESE_E.md`. Point à arbitrer : ρ (Mélenchon +2 à +37 points de dette 2046 selon
ρ = 0,10-0,35 ; L2-E1). Ne pas lancer deux comparaisons en parallèle pendant une recalibration de référence (L2-E4).

## Organisation parallèle (mandat du 10 décembre, 8 h 55)

Cinq chantiers simultanés dans le même dépôt, avec des fichiers attribués à chacun (consignes :
`labo/AGENTS_DEC2026.md`). Seul le directeur technique intègre, teste et commite. Les propositions d'entrées au
registre arrivent dans `labo/propositions/registre_<chantier>.yaml`.

| Chantier | Objet | Fichiers attribués | État |
|---|---|---|---|
| A macro | L2-02 : investissement ancré sur le potentiel, revenu permanent, configuration p9 | `src/m8_modele.py`, `m7_equations`, `m21`, p9 dans `m23` | intégré (p9) le 10 déc. 17 h 40 |
| B finances publiques | charge d'intérêts, pensions face au COR, trajectoire face à la Commission | `m17`, `m9`, `m8_reference` (options) | première vague intégrée (10 déc.) |
| C travail | lot 3 : métiers ↔ branches, sorties de formation, apprentissage, tensions, leviers | `m36`, `m37` | première vague intégrée (10 déc.) |
| D énergie-industrie | flux énergétiques par branche, dépendances (FIGARO), capacités, souveraineté | `m38`, `m39` | première vague intégrée (10 déc.) |
| E audit | erreurs des lots 0-2, tests de cohérence macro | lecture seule + `tests/test_E_*` | première vague intégrée (10 déc.) |

Livrables transverses du directeur : `doc/CARTOGRAPHIE_MODELE.md` (modules, variables, équations, flux),
`doc/REVUE_MECANISMES.md` (21 mécanismes notés et classés), `tests/niveaux.py` (six niveaux de tests).

### Bilan de la première vague (10 décembre, 17 h 40 ; commit `abb2eb1`)

Les chantiers ont été arrêtés par la limite d'utilisation avant leurs rapports ; leur travail a été repris, testé et
intégré directement. Décision : **plus de chantiers parallèles par défaut** (coût d'utilisation) ; travail séquentiel au
juste besoin, reprise automatique programmée si la limite est atteinte.

| Résultat | Valeur | Statut |
|---|---|---|
| p9, choc de productivité de niveau +1 % (2046, R2) | PIB +1,07 → +0,59 % ; potentiel +1,35 → +0,74 % ; emploi −139 → −62 k ; dette +6,6 → +1,4 pts | l'ancienne convention majorait la productivité par tête (π/(1−σ)) |
| p9, absorption (PIB/potentiel à 19 ans) | 79 % → 80 % ; chômage encore +0,18 pt | L2-02 **partiellement** résolu |
| p9, chocs de demande | inchangés (conso publique, TVA, transferts) | conforme |
| B, charge d'intérêts 2025 | 2,80 % → 2,26 % du PIB avec l'OAT observée (publié 2,20 %) | erreur de série corrigée en option |
| B, pensions M9 | masse 2024 +4,4 % au-dessus de l'observé ; croissance réelle 1,5 %/an contre 0,9 % (COR) ; +6,1 pts de dette en 2036 | **prochaine priorité** |
| C, pénuries → salaires (panel UE) | effet faible et non significatif (0,0002 par point) | [E] |
| D, gaz importé +50 % (p8) | PIB −0,2 %, emploi −57 k, dette +6 pts en 2046 | coefficients énergétiques fixes [A] |
| D, prix du carbone +50 €/t | PIB −0,2 %, dette −7 pts (recettes non recyclées) ; recyclé aux ménages : PIB −0,1 % | [H] |
| E, règle D | clause réarmée une année sur trois, report à double compte : corrigés ; référence doc 38 inchangée | corrigé |
| Non-régression | p5 identique au bit ; programmes v4.0 et règle D de référence inchangés | OK |

### Finances publiques : configuration p10 (10 décembre, soir)

p10 = p9 + corrections du chantier B (OAT et Euribor observés, λ de M17 estimé sur la charge publiée) + régimes de
retraite en points (M9). Écart de dette 2036 avec la Commission (DSM 2025, 144,0 %), récurrence de Shapley :

| Monde | Dette 2036 | Écart | Taux | Croissance | Inflation | Solde primaire (niveau 2026 / dérive) |
|---|---|---|---|---|---|---|
| p8 (avant) | 162,2 | +18,8 | +9,6 | −1,8 | +2,8 | +7,9 (−1,6 / +9,5) |
| p10, prime endogène | 167,4 | +24,0 | +6,5 | −1,8 | +2,9 | +16,1 (+6,8 / +9,3) |
| p10, taux exogènes | 163,8 | +20,3 | +3,1 | −1,8 | +2,9 | +15,9 (+6,7 / +9,2) |

Lecture : la charge d'intérêts est désormais juste (2025 : 2,09 % contre 2,20 publié ; 2026 : 2,59 contre 2,6). Le
niveau du solde primaire 2026 (+6,7 pts) vient du point de départ de la Commission (déficit 2026 ≈ 4,8 %), révisé
depuis à 5,4 % par le PLF 2027 : ce n'est pas une erreur du modèle. Reste la dérive 2026-2036 (+9,2 : pensions +5,8,
prestations +2,8, consommation publique +1,5) et la prime souveraine endogène (+3,6 pts en 2036, dette 296 % en 2046
sans règle) dont la pente estimée est fragile → **arbitrage méthodologique** signalé (registre L1-10).

### Prime souveraine : scénarios retenus (arbitrage du 10 décembre, option 2)

`G.regime_central(code, prime)` ; `regime_lot1` et les résultats historiques sont inchangés. Référence p10 :

| Scénario | Pente / solde (pb/pt) | Dette 2036 R0 / R2 | Dette 2046 R0 / R2 |
|---|---|---|---|
| sans prime | 0 / 0 | 163,8 / 154,7 | 248 / 203 |
| **centrale** | 1,0 / −13,7 (2SLS) | 166,8 / 156,7 | 280 / 218 |
| haute | 2,7 / −13,7 | 168,6 / 158,2 | 310 / 236 |
| historique (lot 1) | 3,1 / −4,0 | 167,4 / 157,6 | 296 / 232 |

Programmes (R2, écart de dette 2036 / 2046, centrale) : Mélenchon −4,2 / +10,8 ; Philippe +7,0 / +13,7 ; Le Pen
+8,5 / +17,7. Activité insensible au scénario ; classement 2036 stable ; en 2046 Philippe passe devant Mélenchon sans
prime. Détail : `labo/fiches/L1/resultats/l109_scenarios_prime.md`, registre L1-11.

### Consolidation C : configuration candidate pC5 (11 décembre 2026)

pC5 = p13 + comptes (C1) + travail_v1 + commerce_v1 + finance_v1 + référence calée sans les exportations. Synthèse,
tableau comparatif, historique des choix, évolution de Z et anomalies classées : `labo/fiches/C/SYNTHESE_C5.md`.
Dette 2046 (R2) Mélenchon / Le Pen / Philippe : p13 +10,8 / +17,0 / +13,3 → pC5 +4,8 / +17,5 / +5,4. Z réduit de
25-35 % pour les chocs standards mais maintenu (ρ 0,10) : critères de suppression non remplis.

### Pensions : configuration p13 (10 décembre, soir ; chantier P)

p13 = p10 + six corrections de M9 (prix observés, liquidation suivant l'AOD et la durée requise, lissage des
générations, régimes en points depuis 1996, montée en charge des 25 meilleures années, revalorisations Agirc-Arrco
2025-2026). Masse réelle des pensions 2025-2030 : 1,50 → 1,04 %/an (COR 0,9) ; retraités 0,90 → 0,71 (COR 0,5) ;
2030-2045 : 1,11 (COR 0,9). Dette 2036 (R0, taux exogènes) : 163,8 → 159,4 % après recalibrage complet. Écart résiduel
(fonction publique, carrières des migrants, champ SESPROS) : L1-09a. Rapport : `labo/fiches/P/RAPPORT.md`.

### Cohérence globale : la fermeture des variantes (L2-03, 10 décembre, soir)

Les variantes reviennent au chômage structurel par un supplément de demande Z sans contrepartie sectorielle. En 2046,
Z retire 7,6 % du PIB pour Mélenchon (baisse de l'emploi structurel de 1,75 million : départ à 62 ans, SMIC), ajoute
1,0 % pour Philippe et 0,7 % pour un choc de productivité. Selon le secteur auquel on l'attribue (`a6`) :

| 2046, R2 centrale | p10 hors comptes | p11 ménages et entreprises | p12 extérieur |
|---|---|---|---|
| Mélenchon : PIB / dette | −4,1 % / +10,8 | −4,7 % / +20,4 (capital −33 %) | −4,2 % / −9,6 |
| Philippe | +1,3 % / +13,7 | +1,4 % / +13,0 | +1,6 % / +14,9 |
| Le Pen | −3,2 % / +17,7 | −3,2 % / +17,4 | −3,2 % / +17,8 |

**Arbitrage de Jean (10 déc., 20 h)** : pas d'attribution automatique au commerce extérieur (p11 et p12 restent des
diagnostics) ; Z conservé dans p13 comme fermeture résiduelle provisoire, à décomposer en mécanismes explicites puis à
borner, mesurer et documenter ; le commerce extérieur reste déterminé par ses propres équations. p13 = configuration de
référence pendant les travaux ; nouveaux mécanismes dans des configurations expérimentales `pZ*`.
Chantiers Z1 et Z2 terminés (rapports `labo/fiches/Z1/RAPPORT.md`, `labo/fiches/Z2/RAPPORT.md`) : sans Z, l'écart
u − u* ne se résorbe presque pas (hystérésis complète) ; Z porte 94 % de l'effet PIB de Mélenchon et 55-57 % des
chocs d'offre ; dette Mélenchon 2046 : +10,8 (p13), −9,7 (ρ/2), −28,4 (borne 1 %), −39,3 (sans Z). Les canaux
existants, recalibrés aux valeurs de Mésange, remplaceraient 43-76 % de Z ; le reste : transmission offre de travail →
emploi (L2-03a). Configurations expérimentales : pZ0, pZb05, pZb1, pZr05. Plan de transition : Z2 §4.

## Lot 0 — sécurisation (9 décembre 2026)

**État réel du dépôt.** Dernier commit poussé avant le lot 0 : `cf2b18b` (v3.0, 30 novembre). Les commits de la v4.0
(`6093b15`, `c276473`, `f338c43`) n'ont jamais atteint GitHub : la commande d'envoi de la session du 1er décembre
masquait sa sortie (`| tail`) et l'échec est passé inaperçu.

**Reconstruction (branche `v40-reconstruction`, commit `1427459`).** Rejeu, dans l'ordre et à l'identique, des
39 opérations de modification écrites par la session principale (scripts de remplacement avec assertions, fichiers écrits
en entier), extraites de la transcription. Toutes les assertions passent sauf 4 (fichiers écrits par des agents absents).
- Retrouvé : corrections micro (point d'indice, pensions, SMIC par rang), macro (`patch_m8_v7.py` : D2, u*, point
  d'indice dans le PIB, variante loyers), traduction (productivité en écart, consommation publique, impôts de production,
  logements sociaux, successions, population active par composantes, RSA, paquet migratoire M29, 37 h, R&D), scripts V8,
  tests V7, textes des chapitres du rapport v4.0 (premier jet).
- Perdu : règle d'or D (code des agents) → réimplémentée (L1-03) ; audits V7 détaillés ; entrées V7 du registre
  (synthèse conservée : `labo/fiches/V7/registre_v7_synthese.md`).
- Contrôle : la règle D réimplémentée redonne exactement les chiffres du doc 38 (effort 15,2 pts, dette 189,0 % en 2046).

**Corrections.**

| Problème | Correction | Résultat |
|---|---|---|
| Dépendances libres (pandas 3) | `requirements-lock.txt` | simulation 4,9 s (pandas 2.2) contre 6,9 s (pandas 3), résultats identiques |
| État global partagé | `m23.configuration_active` (restauration même en cas d'erreur) | tests d'isolation, d'exception, de déterminisme |
| Calage O(T²) | reprise de l'état de fin d'année (`M8.simuler(reprise, points)`) | 247 s au lieu de 1 700 s, identique au bit près |
| Pas de contrôle numérique | `labo/reference/non_regression.py` + empreinte `non_regression_v40_lot0.json` | test < 1e-9 |
| Recensement tronqué au téléchargement | contrôle des empreintes de tout le registre, retéléchargement | 125 fichiers conformes |

**Comparaison au doc 38 (2036, lecture dynamique, campagne relancée le 9 décembre).**

| | Doc 38 | Reconstruit |
|---|---|---|
| Mélenchon : niveau de vie / PIB / emploi / dette | +2,1 % / −2,8 % / −679 000 / −16,2 | +2,09 % / −2,84 % / −683 000 / −15,9 |
| Le Pen | −0,8 % / −2,5 % / −857 000 / +9,5 | −0,77 % / −2,47 % / −858 000 / +9,6 |
| Philippe | 0,0 % / +0,9 % / −757 000 / +11,2 | −0,03 % / +0,93 % / −749 000 / +10,9 |
| Règle d'or D, référence 2046 : effort / dette | 15 pts / 189 % | 15,2 pts / 189,0 % |

Les petits écarts d'emploi et de dette viennent de la lecture : macro R2 figé (L1-04) au lieu de la trajectoire après
boucle de consommation. **Critère du lot 0 rempli.**

**Pandas.** Les fichiers des campagnes antérieures ont été écrits avec pandas 2.3 : la version figée est 2.3.3
(résultats identiques à 2.2.3 au bit près).

**Tests** (9 décembre) : `test_lot0` 5/5 ; `test_refonte_v2` + `test_v7_corrections` 20/20 (+1 échec attendu documenté,
MAC-03).

**Décision technique.** Les globales de configuration restent lues par M7/M8 : les retirer imposerait de réécrire le
cœur (1 500 lignes) sans gain de résultat. L'isolation est garantie au niveau de la simulation, seule porte d'entrée
des campagnes.

## Lot 1 — dette endogène (en cours)

| Tâche | État | Résultat |
|---|---|---|
| Prime souveraine (L1-01) | fait | +3,1 pb/pt au-delà de 90 % ; solde −4 pb ; inflation relative : 0 |
| Trajectoire de référence des taux | fait (p6) | OAT 4,4-5,0 % en 2028-2036 au lieu de 4,89 % gelé ; dette R2 2036 : 151 % au lieu de 156 % |
| Régime central proposé | fait (`regime_lot1`) | BCE + prime ; Fisher en contrôle |
| Test de l'inflation mondiale | fait (L1-02) | la dette réelle ne baisse plus : −164 Md€ (p5) → −29 Md€ (2036), +337 Md€ (2046) |
| Règle d'or D | réimplémentée (L1-03) | concordance doc 38 |
| Indicateurs de restitution | partiel | dette nominale et réelle, intérêts % PIB et € par ménage ; par génération : lot 4 |
| Référence « vieillissement » (dépenses par usager) | à faire | IMM-03 |
| Confrontation de la référence aux projections externes | partielle | voir ci-dessous |

Confrontation de la référence (non forcée) : la dette R2 du modèle (151 % en 2036, p6) est au-dessus des projections
centrales publiées (Oxford Economics ≈ 125 % en 2035 ; Scope ≈ 129 % en 2031) et proche des scénarios défavorables
(ABN AMRO ≈ 150-160 % au milieu des années 2030). Décomposition : croissance nominale ≈ 2 % (volume 0,2-0,7 %,
inflation 1,8 %), taux apparent 4,2 % en 2036, déficit primaire ≈ 2 points. Les leviers d'écart sont la croissance
potentielle (productivité 0,7 % du COR, population active en baisse) et le niveau des taux.

## Séquence du 10 décembre

Configurations : `p6` (taux lot 1) → `p7` (+ vieillissement dans la référence) → `p8` (+ cible salariale en prix à la
consommation). **Configuration de travail proposée : p8 avec `regime_lot1("R2")`.** p5 reste la référence v4.0
reproductible.

| Sujet | Résultat | Confiance |
|---|---|---|
| Prime souveraine (L1-05) | seuil mal identifié (60-100 %) ; pente au-delà de 90 % : 3,3 (OLS) ; 1,0 ± 1,7 (2SLS) ; intervalle [1 ; 4,2] pb | moyenne |
| Persistance de l'écart OAT-Bund | ρ annuel 0,54 (panel), 0,42 (France mensuel) : 0,5 désormais estimé | bonne |
| Écart à la Commission 2036 (L1-06) | 161,0 % contre 144,0 % : taux apparent +9,5, solde primaire +6,9, inflation +2,9, croissance −1,8 | bonne (décomposition) |
| Vieillissement (p7) | besoins d'éducation et de santé par habitant +0,9 % d'ici 2046 ; dette +0,6 pt en 2036 | moyenne |
| Défaut de productivité (L2-01) | cause 1 : boucle prix-salaires sans ancrage ; corrigée par la cible en prix à la consommation (p8) ; choc de niveau : dette +15,4 → +6,7 pts en 2046 | bonne |
| Absorption des chocs d'offre (L2-02) | encore lente : la demande ne rejoint pas le potentiel ; à corriger à la source (investissement et consommation) | — |
| Règle d'or D (L1-07) | clause de récession réservée au conjoncturel, avec report ; Mélenchon (p5) : dette +16,6 → −6,7 pts | bonne |
| Effet de p8 sur les programmes (dette 2046) | Mélenchon −26,4 → −8,6 ; Le Pen +21,9 → +21,1 ; Philippe +29,7 → +23,6 | la spécification salariale est déterminante |
| Capital humain (M36) | composition, rendement (EU KLEMS) et part causale (0,8 [L]) séparés ; effet de composition qui s'épuise d'ici 2046 | moyenne |
| Métiers (M36) | 622 000 départs par an (Métiers 2030 : ≈ 700 000) | moyenne |

## Difficultés

- Les calculs longs n'avancent que pendant les commandes en cours : les campagnes dynamiques (plusieurs heures) sont
  lancées en arrière-plan et suivies par des commandes d'attente.
- Le gain de productivité augmente la dette (L2-00) : à traiter au début du lot 2.

## Prochaines actions (mise à jour du 10 décembre)

1. L2-02 : ancrer l'investissement sur la production potentielle et la consommation sur le revenu permanent ;
   ré-estimer ; confronter aux chocs d'offre de Mésange. Condition pour utiliser les canaux de croissance.
2. Lot 3 : demande par métier reliée aux branches du modèle ; offre par les sorties de formation ; tensions.
3. Lot 1 : réconcilier la charge d'intérêts 2025 (2,8 contre 2,3 % du PIB) et les pensions M9 avec le COR.
4. Lot 4, énergie, industrie : à engager après le point 1.

## Prochaines actions (9 décembre)

2. Lot 1 : dépenses liées à l'âge dans la référence ; campagne des trois programmes sous `regime_lot1` (p6).
3. Lot 2 : corriger L2-00, puis module de croissance (EU KLEMS).

## 13 déc. 2026 (après-midi) — L2-F1, lot 4, lot 5 v2, corrections A3, lot 3

- **L2-F1 terminé** : M44 (capital public, R&D, capital éducatif endogènes) ; test d'une règle budgétaire qui coupe
  l'investissement public : dette 2046 +18 pts, productivité −3,3 % (RAPPORT_capital_humain.md).
- **Lot 4** : niveau de vie élargi par décile (M43, services publics) et évaluation distributive complète (RAPPORT_lot4.md).
- **pF3** : point d'indice corrigé + fuite des dividendes ; **pF4** : corrections A3 (contribution UE, heures
  supplémentaires, impôts de production) — résidus Le Pen ≤ 0,13, Philippe ≤ 0,27 (avant +0,63 / −1,27).
- **Lot 5** : émulateur v2, poids documentés, simulations jointes (RAPPORT_lot5.md).
- **Lot 3** : M45 inadéquation → u*, pF5 ; effets ≤ 0,05 pt de chômage, ≤ 0,4 pt de dette (RAPPORT_lot3.md).
- Comparaison centrale pF4 (R2, dette 2046 / PIB 2046) : Mélenchon +25,4 / −3,7 % ; Le Pen +22,8 / −4,6 % ;
  Philippe −9,8 / +2,6 % (pF3 : −5,1, l'écart vient des corrections A3).
- Non-régression p5 : écart 0,0. Configurations antérieures inchangées.
- Prochain jalon : lot 3 leviers (apprentissage, reconversions), microsimulation statique Philippe (L4-01), puis lot 6.

## 13 déc. 2026 (fin d'après-midi) — pG1, lot 4 complet, lot 6, leviers du lot 3

- **pG1** = pF5 + postes publics en effectifs (L2-G2) : Philippe −230 000 emplois non marchands en 2032 (−130 000 en pF5).
- **Lot 4** : microsimulation statique de Philippe ; distribution complète homogène des trois programmes (l403 pG1).
- **Lot 6** : M46 (coût net, CAP, MVPF, déciles, horizons), 23 mesures élémentaires, 4,2 millions de combinaisons,
  fronts de Pareto, additivité validée (≤ 0,5 pt de dette) — RAPPORT_lot6.md. Fronts conditionnels à L6-01.
- **Lot 3** : M47 (apprentissage, formation, reconversions, immigration, mobilité) intégré et testé.
- Comparaison centrale pG1 (R2, 2046) : Mélenchon dette +24,9 / PIB −3,7 % ; Le Pen +22,8 / −4,6 % ; Philippe −4,7 / +2,5 %.
- Non-régression p5 : 0,0. Prochain travail : audit L6-01 (autofinancement des baisses de prélèvements sur le travail),
  L6-02, puis lot 7 (restitution).

## 13 déc. 2026 (soir) — audits L6-01/L6-02/L6-05, configuration pG2, base de résultats (lot 7)

- **pG2** = pG1 + deux corrections : paie publique indexée sur le salaire brut (L6-01) ; terme dividendes de la
  consommation appliqué aussi à la référence (L6-02, biais de −0,1 % de consommation des variantes microsimulées).
- Comparaison centrale pG2 (R2, 2046) : Mélenchon dette +22,2 / PIB −3,7 % ; Le Pen +22,3 / −4,6 % ; Philippe −9,8 / +2,4 %.
- Autofinancement des baisses de cotisations : 98 % → 72 % (correction) ; 54 % avec β = 0,044 ; fronts publiés au
  central et en variante β (pG2b) : âge légal, 37 h, successions, allocations chômage −10 % et formation restent sur le
  front ; cotisations 87 % → 57 %.
- IR des hauts revenus : recette nette 3,8 Md€ actualisée, 1,46 € de bien-être perdu par euro levé.
- Immigration : bénéfice ensemble des résidents +149 Md€, résidents initiaux −36 Md€ (deux périmètres conservés).
- Additivité pG2 : écart de dette jusqu'à 1,4 pt pour 11 mesures combinées : revalider par simulation jointe tout point
  de front retenu.
- Lot 7 : `l701_base_resultats.py` → `livrables/base/` (source unique) ; structure des livrables `livrables/STRUCTURE.md`.
- Prochain jalon : lot 7 (interface du simulateur sur pG2, graphiques de la base), émulateur v2 sur pG2.

## 13 déc. 2026 (soir, suite) — lot 7, émulateur v3, combinaisons jointes

- Lot 7 : `livrables/base/<conf>/` (pG2, pG1, pG2b), `livrables/interface/index.html` (page autonome : sélecteur de
  configuration, programmes, distribution, mesures, combinaisons ; source de chaque bloc indiquée), 20 figures
  `livrables/figures/<conf>/` et `MANIFESTE.csv` (figure → fichier, colonnes, script).
- Émulateur v3 (pG2, `l5_emulateur_v3.py`) : ρ, β (deux calibrages, dépendance ρ|β), allocation de Z, φ, M44, commerce
  (inactif, L5-03). Dette 2046 (p10 / p50 / p90) : Mélenchon 4 / 21 / 41 ; Le Pen 16 / 22 / 28 ; Philippe −31 / −18 / −8.
  Ordre de la dette : Le Pen > Mélenchon > Philippe 0,5 ; Mélenchon > Le Pen > Philippe 0,4 ; Philippe dernier 0,9.
- Combinaisons jointes (12, `l603` COMBOS_CIBLES) : +0,7 à +1,4 pt de dette par rapport au métamodèle (L6-06).
- Prochain jalon : rédaction du rapport et des planches depuis la base.

## 13 déc. 2026 (nuit) — consolidation pG2 avant rapport

- Commerce : variante inopérante expliquée (clé de cache de la référence sans ELAST_COMMERCE) et corrigée sans changer
  les clés historiques ; compétitivité-prix testée (pG2_comb / pG2_comh) : dette 2046 Mélenchon +17 / +32.
- Référence alternative (pG2_p10, prime « aucune ») : niveaux de dette quasi inchangés (déficit primaire structurel) ;
  écarts entre programmes robustes.
- Philippe : cas central à 2,5 % de poids, moyenne − central = −9,6 pts (β −5,3, ρ −2,8, φ −1,6).
- Émulateur v3 complet (216 états, compétitivité incluse). Marge de 1,5 pt suffisante pour les 12 combinaisons vérifiées.
- Livrables : `livrables/rapport/RAPPORT_v1.md`, `livrables/presentation/PLANCHES_v1.md`.
- Prochain jalon : décomposition de la dette sur pG2, figures de sensibilité et d'intervalles, mise en forme.

## 13 déc. 2026 (nuit, suite) — lot final de consolidation pG2

- Décomposition exacte de l'écart de dette (`L8/l802`) ; figure `dette_decomposition_2046.png`.
- Audit commerce (`L8/l804`, pG2_comb2/comh2) : dévaluation interne de la référence et élasticités extrêmes ; FR-BDF
  importations corrigée du périmètre ; émulateur v3 mis à jour.
- PIB et revenu par habitant (`L8/l803`) : Le Pen PIB −4,6 % = −2,6 % par habitant − 2,0 % de population.
- Livrables complets : `livrables/rapport/RAPPORT_v2.md`, `livrables/presentation/PLANCHES_v2.md` ; 23 figures,
  manifeste et références vérifiés automatiquement ; non-régression p5 : 0,0.

## 13 déc. 2026 (soir) — Phase 1 : présentation v3 (mécanismes)

- `livrables/presentation/PLANCHES_v3.md`, `planches_v3.html`, `Presentation_simulateur_v3.pdf` (20 pages 16:9), générés
  par une source unique `labo/fiches/L7/l703_planches.py`.
- `livrables/presentation/CARTOGRAPHIE_MECANISMES.md` : 52 mécanismes classés (endogène / paramétrique / exogène /
  absent) avec leur emplacement dans le code.
- Contrôles : 20 pages, valeurs clés de la base retrouvées, figures et fichiers cités présents, rendu vérifié.

## 13 déc. 2026 (nuit) — Phase 2, P0 : 37 heures (Philippe)

- M48 (`src/m48_temps_travail.py`) : population couverte dans la microsimulation (temps complet, hors forfait jours
  selon Dares 2024, part δ déduite de la couverture) ; M16 : canal « heures » à masse constante ; l403 pG2 mis à jour.
- Philippe 2036 : D10 +549 → +318 €/UC ; macro inchangé ; contribution des 37 h : PIB +1,6 %, dette −2,2 pts (2046).
- Rapport : `labo/fiches/L8/RAPPORT_P0_37h.md` ; base, interface, planches v3 (PDF) et rapport v2 mis à jour.

## 13 déc. 2026 (nuit) — Phase 2 : audit transversal (sans modification du modèle)

- Tests `labo/fiches/A2/a201_fermeture_demande.py` (pG2, R2 ; Z endogène / figé ; ρ 0,10 / 0,35 ; chocs de demande,
  d'offre, programmes) ; diagnostic `labo/fiches/A2/DIAGNOSTIC_phase2.md` (registre AUD-01 à AUD-10, arbitrages C1-C4).
- Constat principal : la fermeture Z et le déplacement de u* (coin, SMIC, β) déterminent l'essentiel des écarts de dette.
- En attente de l'arbitrage avant toute correction.

## 13 déc. 2026 (nuit) — Phase 2 : investigation complémentaire (sans modification)

- `labo/fiches/A2/a202`-`a204` et `INVESTIGATION_complementaire.md` : formule et demi-vie de Z (6-9 ans), effet de Z
  sur la dette décomposé, trois canaux comptables, chaîne de u* reconstruite, matrice de robustesse, goulots.
- Nouvelles entrées : AUD-11 à AUD-14.

## 13 déc. 2026 (soir) — Lot AUD-11/12/13 et matrice de robustesse
- Configurations expérimentales pH1, pH2, pH1_b, pH2_b (drapeaux fermeture_vecteur_coherent, fermeture_sans_fiscalite, défaut inactifs) ; non-régression p5 = 0.
- Rapport : labo/fiches/A2/LOT_AUD11_12_13.md (a205–a208). Recommandation : pH1 au central après instrumentation du résidu ; pH2 borne ; SMIC à arbitrer.

## 14 déc. 2026 — Mandat reconstruction de Z, jalon 1
- labo/fiches/A2/JALON1_reconstruction_Z.md (audit du code, épargne, test a209 du canal prix, cartographie, plan). Aucun changement du central.

## 14 déc. 2026 — Mandat Z, étape 1 (prix et salaires)
- labo/fiches/Z1/ (z101 estimations, z102 configurations R0/R2/RD × 7 spécifications × ρ, rapport). Non-régression p5 = 0. Arbitrages A1 (γ/β) et A2 (dette de référence) soumis.

## 14 déc. 2026 — Mandat complémentaire Z (paramètres salariaux, architectures A/B)
- SPEC beta_ws_fixe (défaut inactif) ; z104-z107 ; données DBnomics data/raw/z1 ; rapport labo/fiches/Z1/RAPPORT_complementaire_salaires_architectures.md. Non-régression p5 = 0 ; A0 reproduit pG2.

## 14 déc. 2026 — Mandat Z2 (convergence chômage → u*)
- SPEC convergence_nu (m41, défaut 0) ; z201-z204 ; rapport labo/fiches/Z2/RAPPORT_Z2_convergence_chomage.md ; non-régression p5 = 0 ; pG2 reproduit.

## 14 déc. 2026 — Mandat Z3 (transmission nominale et dette)
- z301 (décomposition exacte), z302 (tests isolés, taux figés contrôlés), rapport labo/fiches/Z3/RAPPORT_Z3_transmission_nominale_dette.md. Option test SPEC indexation_prestations_k (défaut 1). Non-régression p5 = 0.

## 14 déc. 2026 — Mandat Z3 bis (indexations)
- Options SPEC regle_autres_depenses / regle_achats_publics / regle_salaire_public_theta / regle_prestations_retard (défaut inactif, en écart à l'ancrage ex._ancrage_fp) ; indice des prestations factorisé (_prest_idx). z311, z312 ; rapport labo/fiches/Z3b/RAPPORT_Z3bis_indexations.md ; erratum Z3. Non-régression p5 = 0 ; central et écarts publiés reproduits.

## 14 déc. 2026 — Arbitrage Z3b (architecture candidate C1)
- z321-z323 ; données data/raw/z3b ; option regle_autres_depenses "desagregee" + autres_depenses_parts ; sortie prix_fbcf_idx ; rapport labo/fiches/Z3b/RAPPORT_Z3b_architecture_candidate.md ; non-régression p5 = 0.

## 14 déc. 2026 — Branche z4-identification : C1 formalisée (pAC1), formulations de Z, u* par mesure
- Configuration pAC1 (ancrage automatique sur la référence de la variante) ; labo/ARCHITECTURE_C1.md ; z401-z403 ; dossier labo/fiches/Z4/DOSSIER_Z4_identification.md (matière du rapport ultérieur) ; non-régression p5 = 0.

## 14 déc. 2026 — Z5 (branche z4-identification) : comptabilité de Z, bornes de u*, ρ, interactions
- z501-z506, dossier labo/fiches/Z5/DOSSIER_Z5.md ; aucun changement du code du modèle ; non-régression p5 = 0.

## 14 déc. 2026 — Z6 (branche z4-identification) : arbitrages, u* révisé, résultats consolidés
- labo/fiches/Z6 : z6_commun (traductions révisées sur copies), z601 (9 blocs de simulation, sans produit cartésien), test_z6 ; dossier DOSSIER_Z6.md ; registre Z6-01, Z6-02 ; aucun changement du code du modèle ; non-régression p5 = 0.

## 14 déc. 2026 — Phase G (branche simulation-globale) : simulation globale A1, robustesse, audit, storyboard
- Configuration analytique A1 gelée (labo/CONFIGURATION_A1.md, empreinte labo/fiches/G/empreinte_A1.json, tests/test_non_regression_A1.py) ; central historique p5 inchangé (non-régression = 0).
- labo/fiches/G : g01 (10 variantes, trajectoires annuelles), g02 (couverture), g03 (tableau comparatif, robustesse, classements), g04 (canaux), g06 (pont v40 → A1) ; DOSSIER_G_simulation_globale.md ; STORYBOARD_RAPPORT.md (à valider) ; registre G-01 à G-05.
- 14 déc. (soir) : arbitrages appliqués ; contrôles avant rédaction (CONTROLES_G.md : couverture homogène des 66 mesures, omissions quantifiées g08, portée des écarts — variantes V_prime0 et V_refR0, effet dénominateur —, déciles sous A1 g07) ; correction du regroupement des canaux (emploi des seniors) ; matériaux du rapport (g09 → rapport_materiaux) ; contenu des 20 diapositives et annexes (RAPPORT_CONTENU.md, non figé) ; registre G-06 à G-08.

## 14 déc. 2026 (soir) — Rapport économique final A1 (version de travail)
- Calculs complémentaires sous A1 (sans modification de A1) : g07b (groupes), g10 (23 mesures élémentaires du lot 6, variantes A1/sans Z/ρ 0,10), g11 (3 combinaisons simulées conjointement, 4 variantes), g12 (PIB par habitant, productivité, extérieur), g13 (données de figures), g14 (pôle public bancaire).
- rapport_A1/ : texte (00-08), figures.py (17 figures), entete.tex, encadres.lua, compiler.sh → build/rapport.pdf (54 p.) ; PRESENTATION_SYNTHETIQUE.md (20 diapositives, proposition). Registre G-09 à G-11.
