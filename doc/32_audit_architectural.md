# 32 — Audit architectural global du modèle (29 novembre 2026)

Base auditée : branche `labo`, commit `0d98bf3` (référence v1.2). Aucun code, paramètre ni calibrage modifié.
Sources : code (`src/`, `simulateur/`, `labo/`), docs 21-31, registre des lacunes, banc d'essai (`labo/confrontation/ecarts.md`).

Convention : **[F]** fait vérifié dans le code (fichier : ligne) ; **[H]** hypothèse à confirmer par un test désigné ;
**[R]** recommandation.

---

## 0. Synthèse

1. **[F]** À court terme, le modèle est un modèle de demande sectoriel bien construit : un tableau entrées-sorties A64
   (tableau qui décrit les achats de chaque branche aux autres branches), des équations estimées sur 1996-2019, une
   boucle prix-salaires, des comptes publics qui respectent l'identité dette-solde et une dette par cohortes.
2. **[F]** Son long terme est **verrouillé par une offre exogène**. L'emploi structurel vaut N\* = population active
   Insee centrale × (1 − u\*), où u\* est le chômage structurel (7,5 % ramené à 7 % en 2031, fixé à la main). L'écart
   au potentiel est refermé par un supplément de demande **non modélisé** (Z). Le salaire est rappelé vers u\* par
   l'effet du chômage sur les salaires.
3. **[H forte]** MAC-03 (absorption lente des chocs d'actifs) et MAC-04 (baisses de cotisations sans effet durable) ont
   **une seule cause** : le marché du travail n'a pas d'équilibre propre.
   - Rien ne relie u\* aux prélèvements, au SMIC ou à l'indemnisation : à long terme, l'effet du chômage sur les
     salaires ramène toujours le chômage à u\*, ce qui annule les mesures de coût (MAC-04).
   - La fermeture referme l'écart de **PIB**, pas l'écart d'**emploi**. L'emploi ne rejoint N\* que par l'usure du
     capital et par un canal salaire faible (σ = 0,45 ; cible de part salariale constante). D'où l'absorption de
     76 % seulement à 18 ans (MAC-03).
   - Le même verrou explique un résultat de la doc 27 (critère C7) : σ ne pèse que 0,05 point de PIB à 20 ans.
     **Une partie de la robustesse affichée en C6-C7 vient de ce verrou.**
4. **[F]** Le couplage micro-macro est **à sens unique et statique**. Les montants de la microsimulation OpenFisca
   entrent une fois dans M8 ; la distribution M16 est calculée après coup, sur une population figée. Les comportements
   individuels ne reçoivent aucun retour.
5. **[F]** Une part importante de l'économie des mesures se trouve dans la **couche de traduction**
   (`simulateur/executer.py`, environ 575 lignes, 34 types de mesures, des constantes ad hoc) et non
   dans le modèle. On y trouve u\* déplacé à la main, l'incidence salariale, la diffusion du SMIC et les effets R&D.
6. **[R]** Avant les migrations et les retraites, il faut reconstruire un **socle d'offre** : marché du travail
   structurel endogène, emploi ancré sur N\*, population active endogène. Les chantiers M29 et RET produiraient sinon des
   résultats biaisés par construction.

---

## 1. Architecture actuelle

### 1.1 Schéma (chaîne effectivement exécutée)

```
  DONNÉES OUVERTES (121 fichiers, SHA-256)          CORPUS M27 (66 mesures)
          │                                                │
  M1 démographie ──✗──┐                          simulateur/executer.py  ← économie « cachée » :
  (cohortes, Insee)   │ rupture IMM-01            (34 types de mesures)     u* à la main, incidences λ,
                      ▼                                    │                diffusion SMIC, R&D, formation…
  Insee central ─► M9 activité/seniors ─► POPULATION ACTIVE (exogène) ◄─ M15 (ajout ad hoc) ◄─ M29 (variante)
                      │                                    │
                      └─ pensions (1 fois, trajectoire centrale)
                                                           ▼
  M4/M10 OpenFisca (statique 2024) ─ montants ─► ┌──────────── M8 (annuel, 2023-2047) ────────────┐
  M13 (hauts revenus) ─ rendement corrigé ─────► │ prix (M18) ⇄ salaires (M19, Phillips sur u−u*)  │
  M14 (PMC par décile) ─ revenu effectif ──────► │ C, I (coût d'usage), X, M, logement (lot 7)     │
                                                 │ Leontief A64 (coefficients 2022 figés)          │
                                                 │ emploi par branche (CES heures, à Q donnée)     │
                                                 │ APU (taux apparents), M17 dette, M21 sociétés   │
                                                 │ POTENTIEL = f(K, N*=PA(1−u*)) ──► écart ──► Z   │
                                                 └─────────────┬───────────────────────────────────┘
          M23 régimes (R2 figé, BCE/M24 en variante, M26) ─────┤
          M25 programmes (écarts transférés entre environnements)
                                                               ▼
                         M16 distribution (après coup, population figée) ─► rapports
                         M12 Monte-Carlo (paramètres estimés + 3 calibrés)
```

### 1.2 Modules : fonction, entrées → sorties, statut

Statut : **O** opérationnel et utilisé par la référence ; **S** opérationnel mais simplifié de façon structurante ;
**X** expérimental ou variante ; **E** envisagé, absent du code.

| Bloc | Module | Fonction | Entrées → sorties | Statut | Lien avec M8 |
|---|---|---|---|---|---|
| Démographie | M1 | cohortes par âge et sexe (reproduit Insee 2026) | hypothèses de fécondité, mortalité, migrations → population | O | **non branché** (IMM-01) |
| Comptes | M3 | matrice des opérations 2019-2025 | Eurostat → identités, stocks | O | calage seulement, pas de compte stock-flux simulé |
| Ménages (micro) | M4, M10 | IR et prestations (OpenFisca, RP 2022) | législation → montants, déciles | S (statique 2024) | montants indexés (`mesure_menages`) |
| | M13 | réactions des hauts revenus | rendement statique → rendement corrigé | O (calibré) | montant central |
| | M14 | propension à consommer par décile | ΔR par décile → revenu « effectif » | S (calibré, preuve C) | terme additif dans C |
| | M15 | offre de travail (cas types) | leviers → Δ population active, heures | S | ajout ad hoc à PA (`executer` l. 676-684) |
| | M16 | distribution dynamique | écarts macro + microdonnées → revenus par ménage | S (après coup, population figée) | aucun retour |
| | M28 | cas types 2026 | — | O | outil |
| Production | M5 | tableau entrées-sorties A64, Leontief | demande finale → production, importations | S (coefficients figés, volumes aux prix de 2022) | cœur |
| Comportements | M7 | C, I, X, M, emploi, prix, salaires, logement | séries → coefficients | O (estimé) | cœur |
| | M18, M19 | prix et marges ; salaires, SMIC | — | O (P4) | cœur |
| | M20 | boucle prix-salaires trimestrielle | — | X (estimation seulement) | dérive un paramètre |
| Bouclage | M8 | modèle annuel bouclé, potentiel, fermeture Z | exogènes → trajectoires | O | — |
| | M8_reference | calage 2023-2025, FMI 2026-2031 | — | O | — |
| APU | M17 | dette par cohortes | — | O | cœur |
| | M9 | âge légal → actifs seniors ; pensions par génération | règles → PA, masse des pensions | S (pension moyenne ; calcul unique) | PA, `ajust_prestations` |
| Sociétés | M21 | compte des sociétés non financières | — | O (P4) | cœur |
| Monnaie, Europe | M11, M24 | règle BCE, taux long, prime souveraine | — | X (variantes ; taux exogènes au central) | via M23 |
| | M26 | contraintes de l'UE | — | O (qualitatif + traduction) | via M23 |
| Orchestration | M23, M25 | environnement × régime × programme | — | O | — |
| | `executer.py` | traduction des mesures | curseurs → exogènes | O (**porte des hypothèses économiques**) | — |
| Incertitude | M12 | Monte-Carlo | paramètres estimés, σ_emploi, Phillips, ρ | S (ni traduction, ni u\*) | — |
| Validation | M22, banc, confrontation | rétrosimulation, ex ante, CICE, cibles | — | O (3 cibles Mésange chiffrées) | — |
| Migrations | M29 | flux par motif, cohortes, finances publiques | leviers → Δ PA, dépenses | X (variante) | via PA, conso publique |
| Optimisation | phase3, phase31 | recherche de stratégies | — | X (**obsolète** : v0.7-0.8) | — |
| — | logement et territoires, services par usager, capitalisation, énergie en volume, productivité endogène, dynamique individuelle | — | — | E | — |

### 1.3 Ruptures, dépendances fragiles, doublons (faits vérifiés)

| # | Constat | Localisation | Effet |
|---|---|---|---|
| R1 | La population active vient de la projection Insee centrale, pas de M1 simulé | `m8_reference.py` l. 155-159 | un scénario démographique ne change pas l'offre (IMM-01) |
| R2 | u\* exogène (7,5 % puis 7 % en 2031), déplacé à la main par certaines mesures (formation, SMIC v1.2) | `m8_reference` l. 93-103 ; `executer` l. 371-378, 401-422 | emploi de long terme fixé hors modèle |
| R3 | Le potentiel utilise N\* et le capital installé ; la demande de travail (CES en heures en P4, conditionnelle à la production) ne connaît ni N\* ni le capital désiré | `m8_modele` l. 1107-1118 et l. 946-948 | fermer l'écart de PIB ne ferme pas l'écart de chômage ; le retour passe par la dépréciation du capital (MAC-03) [H] |
| R4 | Fermeture Z : demande ajoutée (60 % C, 40 % I) proportionnelle à l'écart de production, sans canal économique | l. 818, 1041 | remplace la monnaie, le crédit, la richesse et la compétitivité ; double emploi possible avec M24 [H] |
| R5 | Anticipation : 75 % de l'écart de potentiel de l'année précédente passe dans la demande | l. 822 | PIB trop rapide après un choc d'offre (MAC-03 : environ 10 fois Mésange à 1 an) |
| R6 | Pensions M9 calculées une fois, avec les prix et salaires de la trajectoire **centrale**, puis figées en euros | `m8_reference` l. 181-207 | ne réagissent pas aux salaires du scénario ; contribue à MAC-01 [H] |
| R7 | Recettes à taux apparents proportionnels, sans progressivité ni lien avec M4 dans le temps | `m8_modele` l. 1292-1335 | pas de recettes induites par la progressivité (fiscal drag) ; élasticités unitaires |
| R8 | Consommation sans patrimoine ; revenus du patrimoine proportionnels au PIB nominal (hors M21) ; épargne des ménages non accumulée | l. 1018, 1272-1279 | aucun effet de richesse ; pas de cohérence stock-flux pour les ménages |
| R9 | Volumes aux prix de l'année de base, sans chaînage, coefficients techniques 2022 jusqu'en 2047 | docstring l. 4-5 | prix relatifs et structure productive figés sur 25 ans |
| R10 | M25 transfère des écarts calculés dans un environnement et reprend la microsimulation de caches v0.8 | `m25_programmes` | dépendance à des caches anciens ; non-linéarités entre régimes ignorées |
| R11 | Configurations superposées : SPEC (15 interrupteurs), AUDIT (13 drapeaux), 14 points d'application de termes de calage, scripts de campagne par phase (7, 8, 9) | — | combinatoire non testée ; coût de chaque changement |
| R12 | Doublons et restes : copie divergente de M8 (`phase32/exp_src/m8_modele.py`, 988 l.) ; `VERSION_MODELE = "0.8"` dans `executer` (l. 800) alors que la référence est la 1.2 ; trois voies modifient la population active (M9, M15, M29) sans arbitrage commun | — | risque d'incohérence silencieuse |

Écart supplémentaire au banc **[F]** (`ecarts.md`) : multiplicateur de l'investissement public trop faible à 1 an (0,66
contre 1,31 pour Mésange) et trop fort à 10 ans (1,13 contre 0,57). Explication probable [H] : l'effet de productivité
ajouté (élasticité 0,08) se cumule pendant que le terme Z soutient la demande.

---

## 2. Cohérence économique globale

| Dimension | Appréciation | Raison principale |
|---|---|---|
| Micro ↔ macro | **faible** | la micro fournit des montants statiques ; aucun retour du macro vers les comportements individuels |
| Revenus → consommation → investissement → emploi → salaires → prix (court terme) | **bonne** | équations estimées, testées hors échantillon (M22) |
| Le même enchaînement à long terme | **verrouillée** | u\*, population active et productivité exogènes ; Z referme l'écart |
| Finances publiques | **bonne en comptabilité, fragile en dynamique** | taux apparents, pensions figées, dépenses indexées sur le potentiel et non sur les usagers (IMM-03), dette en points de PIB réduite par l'inflation (MAC-01) |
| Temps (délais, stocks, générations) | **partielle** | dette APU et SNF en stock ; ménages sans stock ; générations seulement dans les pensions ; horizon 2047 trop court pour les flux démographiques (IMM-RT-07) |
| Secteurs, énergie, commerce | **correcte, figée** | A64 et capacités industrielles ; énergie représentée par ses seuls prix ; coefficients techniques constants ; demande mondiale exogène |

**Phénomènes absents ou trop simplifiés, classés par effet sur les résultats [H, ordre de grandeur]**

1. **Chômage d'équilibre endogène** : coin socio-fiscal, SMIC relatif, indemnisation, appariement, composition. Il
   détermine le long terme de toutes les mesures d'offre (cotisations, SMIC, assurance chômage, RSA, âge de départ).
   Écart au banc : environ 1 point de multiplicateur à 10 ans.
2. **Population active endogène** (démographie, participation par âge, sexe et origine) : migrations, retraites,
   natalité.
3. **Attracteur de l'emploi vers N\*** (capital désiré et cible d'emploi cohérents avec u\*) : condition de cohérence de 1 et 2.
4. **Taux et prime endogènes au central, richesse des ménages** : trajectoires de dette à 10-20 ans (jusqu'à 15 points
   selon le régime, doc 27, C7).
5. **Dépenses par usager et par âge, pensions endogènes aux salaires simulés** : effets du vieillissement et de tout
   choc démographique.
6. **Progressivité fiscale** (élasticités des recettes différentes de 1) : soldes à 10-20 ans.
7. **Hétérogénéité des carrières** (RET-01) : distribution et coût des réformes de retraites.
8. **Productivité endogène** (capital humain, R&D, capital public) : aujourd'hui des forfaits dans la traduction.
9. *Secondaire pour le corpus actuel* : logement (prix, loyers), énergie en volume et transition, chaînage des prix,
   territoires.

---

## 3. Architecture cible

### 3.1 Schéma

```
 [A] Comptes et données (M3 étendu : stocks des ménages, cohérence stock-flux contrôlée chaque année)
 [B] Démographie M1 ──► [C] PARTICIPATION unifiée (M9 seniors + M15 incitations + M29 origine) ──► population active
                                                                     │
 [D] MARCHÉ DU TRAVAIL STRUCTUREL (nouveau) : u* = f(coin socio-fiscal, SMIC relatif, indemnisation, composition)
                                                                     │
 [E] OFFRE : CES existante, mais emploi et capital désirés ancrés sur N* (l'écart d'emploi se referme, pas seulement celui du PIB) ;
     productivité = tendance + capital public, R&D, capital humain (sous-module expérimental, toujours en variante)
                                                                     │
 [F] DEMANDE et PRIX (M7, M18, M19, M21 conservés) ; consommation avec richesse
 [G] FERMETURE explicite : règle BCE + prime (M24) au central ; Z réduit à un résidu borné et publié
 [H] APU : recettes par assiette avec élasticités calées sur M4 ; dépenses par usager (âge) ; pensions M9
     recalculées sur les salaires et prix du scénario
 [I] MICRO : M4/M10 repondérés sur la pyramide de M1 et revalorisés sur M8 ; boucle aux années jalons
     (2028, 2032, 2037, 2047) jusqu'à convergence des taux apparents et des propensions ; M16 sur cette population
 [J] PROGRAMMES : une mesure = des paramètres du modèle, enregistrés au registre (plus d'économie dans la traduction)
 [K] ÉVALUATION et RECHERCHE : niveau de vie réel par unité de consommation (déciles, catégories, générations),
     contraintes (dette, droit de l'UE) ; plan d'expérience → métamodèle → recherche multi-objectifs
```

### 3.2 Nature de chaque évolution

Types : 1 correction d'un module ; 2 échanges entre modules ; 3 nouveau module ; 4 hypothèse ou analyse de sensibilité.

| Évolution | Type | Commentaire |
|---|---|---|
| u\* endogène (courbe de salaire et règle de prix, coin, SMIC relatif) | 3 + 1 (M8, M19) | cœur de MAC-04 ; garder « u\* exogène » en variante de comparaison |
| Ancrage de l'emploi et du capital désirés sur N\* | 1 (M8) | cœur de MAC-03 ; la CES en heures (`ces_heures`) est déjà active en P4 : il manque l'attracteur, pas la technologie |
| Anticipation θ et fermeture Z | 1 + 4 | θ recalé sur les cibles Mésange ; Z borné et publié |
| Population active endogène, participation unifiée | 2 + 1 (M9, M15, M29) | IMM-01 ; un seul point d'entrée de la population active |
| Pensions recalculées sur la trajectoire du scénario | 2 (M9 ↔ M8) | itération externe ou incrémentale |
| Dépenses par usager | 1 (référence, M8) | IMM-03 ; coûts unitaires DEPP, DREES |
| Élasticités des recettes calées sur M4 | 2 (M4 ↔ M8) | progressivité par assiette |
| Prime souveraine liée à l'inflation anticipée, BCE au central | 1 (M24) + 4 | MAC-01 ; le régime monétaire reste une variante systématique |
| Richesse des ménages dans la consommation | 1 (M7, M8) | estimation sur les comptes de patrimoine |
| Couplage micro bidirectionnel | 2 + 1 (M10, M16) | repondération et revalorisation ; boucle aux années jalons |
| Carrières hétérogènes | 1 (M9) | RET-01 |
| Productivité endogène | 3 expérimental + 4 | relations phénoménologiques, toujours en fourchettes, jamais au central sans validation |
| Logement, énergie en volume, chaînage | 3 ou 1 | secondaire ; à ouvrir seulement si le critère d'arrêt le justifie |

**[R] Principe de couplage micro-macro.** Pas de microsimulation dynamique individuelle : son coût est hors de
proportion et les données ouvertes ne la permettent pas. Retenir un couplage **par agrégats aux années jalons** :
M8 transmet prix, salaires et emploi à la micro repondérée ; la micro renvoie taux apparents, propensions et
participation ; on itère deux à trois fois. Le coût reste de quelques minutes par jalon.

---

## 4. Développements hiérarchisés

| Rang | Classe | Chantier | Problème actuel | Amélioration attendue | Impact sur les résultats | Données et validation | Coût | Dépend de |
|---|---|---|---|---|---|---|---|---|
| 1 | **Socle** | **Offre et marché du travail** (MAC-03 et MAC-04 traités ensemble) | long terme fixé hors modèle ; l'emploi n'est pas rappelé vers N\* | u\* endogène ; emploi et capital ancrés sur N\* ; θ et Z recalés | **très fort** : toutes les mesures d'offre, classements possibles | variantes Mésange (cotisations, population active, SMIC, TVA, emploi public), CICE ex post (M22) | élevé (2-3 lots) | — |
| 2 | **Socle** | **Assainissement** de la traduction et des configurations | économie cachée dans `executer` ; 15 interrupteurs, 13 drapeaux, 3 voies vers la population active | une seule configuration de référence ; constantes de traduction versées au registre ; un seul chemin d'exécution | nul en principe, **condition de fiabilité** | tests de non-régression (banc v1.2) | moyen | — (en parallèle de 1) |
| 3 | **Socle** | **Population active endogène** (IMM-01) et participation unifiée | démographie déconnectée | M1 → population active ; M9, M15 et M29 sur une seule entrée | fort pour les migrations, les retraites, la natalité | variantes Insee de solde migratoire (± 80 000 par an), COR | moyen | 1 (sinon MAC-03 contamine) |
| 4 | Structurant | **Finances publiques démographiques** : usagers, pensions endogènes, élasticités | dépenses liées au potentiel ; pensions figées ; recettes unitaires | soldes à 10-20 ans cohérents avec l'âge et l'inflation | fort sur la dette à 20 ans | DEPP, DREES, COR, élasticités de la DG Trésor et de la Commission | moyen | 3 |
| 5 | Structurant | **Fermeture explicite** : BCE et prime au central, richesse | Z non modélisé ; dette réduite par l'inflation | multiplicateurs crédibles ; MAC-01 résolu | fort sur la dette, moyen sur le PIB | cible Mésange de l'investissement public, comptes de patrimoine | moyen | 1 |
| 6 | Structurant | **Couplage micro-macro bidirectionnel** et indicateurs par génération | ex post, population figée | distribution par ménage, catégorie et génération cohérente avec le macro | moyen sur les agrégats, fort sur la distribution | ERFS publique si disponible, sinon RP et calages Insee | moyen à élevé | 3, 4 |
| 7 | Structurant | **Carrières hétérogènes** (RET-01, RET-02) | pension moyenne, coefficient 0,55 | réformes de retraites sans calage ad hoc | fort pour les retraites | chiffrages COR, DREES (EIR, modèle ANCETRE publié) | moyen | 3, 4 |
| 8 | Secondaire | Intégration de M29 au central | variante seulement | — | fort pour les migrations | déjà engagé | faible | 1, 3 |
| 9 | Secondaire | Productivité endogène (expérimental) | forfaits | fourchettes documentées | incertain | littérature | moyen | 1 |
| 10 | Marginal | Chaînage, énergie en volume, logement, territoires | figés ou absents | — | faible sur le corpus actuel | — | élevé | — |

**[R] Critères d'arrêt.** Un développement n'est poursuivi ou intégré que s'il remplit au moins une condition, sur un
panel fixe : les trois programmes et cinq chocs types (cotisations, TVA, dépense publique, population active, âge de
départ).

- Il déplace un résultat de plus de **0,2 point de PIB** ou **0,2 point de chômage** à 10 ans, ou de plus de **2 points
  de dette** à 10 ans.
- Il change un signe ou un classement entre programmes.
- Il réduit de plus de moitié un écart à une cible externe.

On arrête aussi d'affiner un mécanisme dès que l'effet d'un raffinement supplémentaire devient inférieur à la largeur
de la bande d'incertitude M12 sur la même variable. Le mécanisme est alors publié en variante. Chaque chantier fixe
son seuil avant de commencer.

---

## 5. Feuille de route

| Phase | Objectif | Contenu | Jalon de sortie |
|---|---|---|---|
| **A** (≈ 4 lots) | Socle économique fiable | A0 assainissement (rang 2) et banc étendu à 6-8 variantes Mésange ; A1 test de décomposition de la cause de MAC-03 et MAC-04 ; A2 bloc marché du travail structurel et ancrage de l'emploi sur N\* ; A3 population active endogène | **v2.0** : 3 cibles du banc dans les tolérances (absorption > 95 % à 15 ans ; multiplicateurs à ± 50 % de Mésange à 1, 5 et 10 ans), non-régression documentée, programmes recalculés avec un tableau avant/après |
| **B** (≈ 3 lots) | Architecture micro-macro intégrée | finances publiques démographiques (rang 4) ; couplage aux années jalons (rang 6) ; indicateurs de niveau de vie par décile, catégorie et génération | v2.1 : écart entre micro et macro (résidu M16) < 1 % du revenu disponible |
| **C** (≈ 3 lots) | Modèle dynamique assez complet | fermeture explicite (rang 5) ; carrières (rang 7) ; M29 intégré ; horizon démographique long (2070) pour les indicateurs de cycle de vie | v2.2 : MAC-01 et MAC-02 traités ; tests de cycle de vie des migrations |
| **D** | Simulations de programmes crédibles | refonte du corpus et des traductions (mesure = paramètres), red team, rapport | rapport v3 |
| **E** | Recherche de combinaisons | objectifs : niveau de vie médian, D1-D3, générations ; contraintes : dette, UE ; plan d'expérience → métamodèle → recherche multi-objectifs ; robustesse exigée sous les 10 régimes | prototype, présenté comme exploration et non comme recommandation |

**Premiers chantiers à lancer (non exécutés ici)**

1. **A1 — test de décomposition**, coût faible, une session. Sur le banc : (a) les chocs de MAC-03 et MAC-04 avec Z
   neutralisé et θ = 0 ; (b) les mêmes chocs avec u\* déplacé de l'effet attendu en WS-PS (courbe de salaire et règle
   de prix) ; (c) le choc d'actifs avec le capital de la référence imposé dans le potentiel, ou avec un taux de
   dépréciation doublé. L'hypothèse de la section 0 est confirmée si (b) rapproche le multiplicateur des cotisations
   de Mésange à 10 ans, et si (c) accélère nettement l'absorption. Si (c) ne change rien, la cause de MAC-03 est
   ailleurs (équation de salaire) et A2 doit être revu.
2. **A0 — assainissement**, en parallèle. Une configuration de référence. Les constantes de `executer` versées au
   registre avec leur statut [D]/[E]/[C]/[H]. Un seul chemin d'exécution (M23/M25). Suppression de la copie
   `phase32/exp_src`. Banc étendu aux variantes TVA, SMIC et emploi public.
3. **Spécification du bloc marché du travail (A2)**. Courte veille sur les sources déjà inscrites (Mésange 2017,
   FR-BDF, évaluations des allègements) : choix entre une courbe de salaire et une courbe de Phillips augmentée, avec
   la courbe retenue au central et l'autre en variante.

Les chantiers « migrations » et « retraites » restent ouverts en laboratoire. Ils ne sont **intégrés** qu'après A2 et A3.

---

## 6. Les trois décisions à prendre

1. **Priorité au socle.** Faut-il placer le chantier « offre et marché du travail » (MAC-03 et MAC-04 traités
   ensemble) avant l'intégration des migrations et des retraites, et accepter un report d'environ quatre lots de ces
   chantiers ? Recommandation : oui. Sans le socle, M29 et RET héritent d'un biais qui touche justement les variables
   qu'ils étudient.
2. **Spécification centrale du long terme.** Faut-il retenir au central un chômage d'équilibre **endogène** de type
   WS-PS (comme Mésange), en gardant le u\* exogène actuel et la variante « courbe de Phillips » comme comparaisons ?
   Ou faut-il conserver le u\* exogène au central, avec des variantes ? Recommandation : endogène au central. Les
   résultats des mesures d'offre changeront nettement, et cette décision touche à la lecture politique des
   programmes.
3. **Publication pendant la phase A.** Faut-il geler les nouvelles publications de résultats de programmes jusqu'à la
   v2.0 ? À défaut, les résultats sur les mesures d'offre (cotisations, impôts de production, SMIC, RN P15, Horizons)
   seraient publiés avec un avertissement explicite de sous-estimation probable des effets de long terme.
   Recommandation : gel des rapports comparatifs et poursuite des notes de laboratoire.
