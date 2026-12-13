# L4 — Niveau de vie élargi : valeur des services publics par décile (veille du 13/12/2026)

Objet : ajouter aux effets monétaires des programmes par décile (M16, `src/m16_distribution_dynamique.py`) la valeur
des services publics individualisables reçus par les ménages. Aucune simulation n'a été lancée ; seules des données
publiées ont été lues et réagencées (`l401_services_publics_deciles.py` → `services_publics_deciles.csv`).

Niveaux de preuve : **[D]** donnée publiée (statistique publique) ; **[L]** estimation publiée / littérature (y
compris les imputations de l'Insee, qui sont des modélisations) ; **[H]** hypothèse proposée ici.

## 1. Données

### 1.1 Sources retenues (toutes A, `labo/sources.yaml`)

| Clé `sources.yaml` | Année | Contenu utile | Fichier |
|---|---|---|---|
| `insee_ia118_cnd_2023` | 2023 (base 2020) | Md€ par fonction et par vingtième (tableau complémentaire) ; €/UC et Md€ par dixième (fig. 2a, 2b) | `data/raw/insee_IA118_cnd_2023_deciles.xlsx` |
| `insee_ia88_cnd_2019` | 2019 | €/UC par fonction (santé, éducation, autres) et par vingtième (tabl. compl. 4) ; par âge (fig. 7) | `data/raw/insee_IA88_redistribution_elargie_2019.xlsx` |
| `insee_rpm2021_redistribution_elargie_2018` | 2018 | parts par dixième par fonction (fig. 2), enseignement par filière (fig. 4), variantes des collectives (fig. 3) | `data/raw/insee_RPM2021_D2_redistribution_elargie_2018.xlsx` |
| `insee_note_methodo_cnd_2025` | — | clés d'imputation par fonction | `data/raw/insee_note_methodo_CND_2025_2026.pdf` |
| `eurostat_gov_10a_cofog_2023` | 2017-2024 | P31/P32 des APU, P31 par fonction COFOG, P3 des ISBLSM | `data/raw/eurostat_*` (3 fichiers JSON) |

Les fichiers ont été téléchargés par `src/telechargement.py` (empreintes dans `data/raw/_registre.json`). Les `.xlsx`
sont exclus par `.gitignore` (`data/raw/*.xlsx`) : ils sont reproductibles par le registre, mais ne seront pas versionnés.

### 1.2 Montants par décile, 2023 (€ par UC ; dixièmes de personnes classées par niveau de vie usuel)

Calcul : somme des deux vingtièmes (Md€, IA118, tableau complémentaire) ÷ UC du dixième. Les UC par dixième
(4,64 à 4,79 M ; total 47,07 M) sont la médiane des rapports Md€ (fig. 2b) / €/UC (fig. 2a) sur sept grandes lignes, ce
qui lisse les arrondis de publication. [L]

| Fonction | D1 | D2 | D3 | D4 | D5 | D6 | D7 | D8 | D9 | D10 | Moy. | Masse (Md€) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Santé | 3 768 | 6 025 | 5 070 | 5 722 | 4 131 | 4 512 | 4 573 | 3 310 | 3 973 | 3 378 | 4 449 | 209,4 |
| Enseignement (y c. transport scolaire) | 4 027 | 3 247 | 3 148 | 2 694 | 2 605 | 2 448 | 2 307 | 2 313 | 2 233 | 2 210 | 2 722 | 128,1 |
| Action sociale (dépendance, handicap, petite enfance…) | 2 455 | 3 375 | 2 197 | 2 088 | 1 716 | 1 511 | 1 313 | 976 | 880 | 680 | 1 717 | 80,8 |
| Culture et loisirs | 1 120 | 1 111 | 1 098 | 1 086 | 1 101 | 1 107 | 1 101 | 1 103 | 1 117 | 1 105 | 1 118 | 52,6 |
| Aides au logement + chèque énergie | 1 637 | 961 | 359 | 188 | 106 | 85 | 42 | 42 | 43 | 42 | 342 | 16,1 |
| Frais de fonctionnement de la Sécurité sociale | 366 | 449 | 422 | 418 | 381 | 383 | 381 | 382 | 408 | 446 | 402 | 18,9 |
| **Total individualisable** | 13 372 | 15 168 | 12 273 | 12 196 | 10 062 | 10 067 | 9 717 | 8 084 | 8 632 | 7 883 | 10 749 | 505,9 |
| Dépenses collectives (hors « autres transferts ») | 5 469 | 5 063 | 4 985 | 4 928 | 4 893 | 4 938 | 4 996 | 5 007 | 5 175 | 5 864 | 5 131 | 241,5 |

Contrôle : le total individualisable reconstruit reproduit la fig. 2a d'IA118 (13 400, 15 200, …, 7 900 €/UC) à
40 €/UC près. Parts de la masse, 2018 et variantes : `services_publics_deciles.csv` (230 lignes).

### 1.3 Masses correspondantes dans les comptes nationaux (2023) [D]

| Agrégat | Md€ | Source |
|---|---|---|
| Dépense de consommation finale des APU (P3, S13) | 682,1 | Eurostat gov_10a_main |
| dont individuelle (P31, S13) | 440,6 (64,6 %) | gov_10a_exp, TOTAL |
| dont collective (P32, S13) | 241,5 (35,4 %) | gov_10a_exp, TOTAL (242,1 dans gov_10a_main) |
| Consommation finale des ISBLSM (P3 = P31, S15) | 65,4 | nasa_10_nf_tr |
| P31 S13 + P3 S15 | 506,0 | ≈ transferts en nature des CND (505,9) |
| P31 S13 par fonction COFOG : santé / enseignement / protection sociale / culture | 221,6 / 114,5 / 81,9 / 22,6 | gov_10a_exp |
| dont protection sociale : logement / famille-enfance / vieillesse / invalidité / exclusion | 15,6 / 22,8 / 19,2 / 9,8 / 7,9 | gov_10a_exp (GF1006, 1004, 1002, 1001, 1007) |
| P32 par fonction : services généraux / défense / ordre public / affaires économiques / environnement / équipements collectifs | 61,6 / 49,3 / 45,1 / 41,2 / 18,1 / 14,9 | gov_10a_exp |

**Point d'attention** : les 505,9 Md€ des CND comprennent ≈ 65 Md€ de consommation des **ISBLSM**, qui ne sont pas de
la dépense publique. C'est surtout le cas pour la culture et les loisirs : 52,6 Md€ dans les CND, contre 22,6 Md€ de
P31 des APU. Les fonctions CND et COFOG ne se recouvrent pas exactement (santé 209,4 contre 221,6 ; enseignement 128,1
contre 114,5) : les écarts ne sont pas réconciliés ici.

## 2. Clé de répartition par fonction pour imputer une variation de dépense

| Fonction | Clé Insee (note méthodologique CND 2025-2026) | Nature | Clé proposée pour M16 |
|---|---|---|---|
| Enseignement primaire et secondaire | élèves par niveau × coût moyen DEPP | **usage observé** (effectifs) × coût moyen [L] | parts par dixième 2018 (fig. 4) : D1 14,6 % … D10 7,4 % ; ou, en micro, enfants de 3 à 17 ans du ménage [L/H] |
| Enseignement supérieur | étudiants cohabitants dans le ménage ; non-cohabitants imputés selon l'enquête ENRJ 2014 | usage observé + imputation [L] | parts 2018 : D1 16,1 %, D2 8,4 % … D10 11,9 % (profil en U) [L] |
| Enseignement (ensemble) | — | — | parts 2023 : D1 14,6 % … D9-D10 8,1 % [L] |
| Santé | consommation moyenne par catégorie (âge, niveau de vie, PCS, diplôme, unité urbaine), Ines-Omar, EHIS 2019 × SNDS | **usage moyen de catégorie**, non individuel [L] | parts 2023 ; variante : profil par âge (IA88 fig. 7) [L/H] |
| Action sociale | crèches → enfant de moins de 3 ans ; EHPAD/USLD → personne de plus de 70 ans ; handicap → profil de l'AAH ; difficulté sociale → minima sociaux ; APA et CMG simulés par Ines | règles « guidées par des considérations pratiques » (selon la note) → **hypothèse** [H/L] | parts 2023 |
| Culture, loisirs, associations | uniforme par personne | **hypothèse** (absence d'information) [H] | par personne (`npers`) |
| Aides au logement | simulées par Ines | prestation observée [L] | **exclues** : `aide_logement` est déjà dans le niveau de vie de base de M10 (`PRESTATIONS`), risque de double compte |
| Frais de gestion de la Sécurité sociale | au prorata des prestations et des transferts en nature | hypothèse [H] | à exclure ou à répartir comme le total |
| Collectives nationales (défense, affaires étrangères) | uniforme par personne | **hypothèse normative** [H] | par personne |
| Collectives localisables (police, justice, administration) | masse salariale publique par bassin de vie | proxy géographique [L] | par personne, faute de bassin de vie dans M16 [H] |

Exemple : +3,6 Md€ d'enseignement réparti avec la clé 2023 donne D1 +113 €/UC, D2 +91, D3 +88, D4 +76, D5 +73, D6 +69,
D7 +65, D8 +65, D9 +63, D10 +62 (moyenne ≈ 76 €/UC). Avec la clé « primaire-secondaire 2018 », D1 reçoit 14,6 % et D10
7,4 % ; avec la clé « supérieur 2018 », D10 reçoit 11,9 %. Le profil dépend donc du **niveau d'enseignement visé** par
la mesure. [L pour les clés, H pour l'attribution de la mesure à une filière]

## 3. Consommation collective

- **Part** : 35,4 % de la consommation finale des APU en 2023 (241,5 Md€ sur 682,1) [D]. Elle représente 10,2 % du RNN
  d'après la note CND [D].
- **Convention de l'Insee** : les CND l'intègrent au niveau de vie élargi. La part nationale (≈ 20 % des collectives
  d'après le Courrier des statistiques n° 9) est répartie par tête ; la part localisable l'est selon la masse salariale
  publique du bassin de vie. Le profil obtenu est quasi plat, en U léger : 5 469 €/UC au D1, 4 893 au D5, 5 864 au D10
  en 2023 [L].
- **Autres conventions** : l'OCDE (Verbist et al., 2012) et la plupart des études s'arrêtent aux services
  individualisables (santé, éducation, logement social, garde d'enfants, dépendance) et **excluent** les collectives.
  La note de l'Insee rappelle deux hypothèses « polaires » : répartition forfaitaire ou proportionnelle au revenu.
  Variantes 2018 (RPM 2021, fig. 3) : en répartissant les dépenses nationales selon le revenu disponible, le D1 passe
  de 4 310 à 3 500 €/UC et le D10 de 5 140 à 6 640 [L].
- **Recommandation pour M16** [H] : publier le niveau de vie élargi **hors collectives** comme indicateur principal
  (les services individualisables ont une clé d'usage). Les collectives seraient données en variante, réparties par
  personne (convention Insee pour la part nationale), avec la variante proportionnelle au revenu comme borne.

## 4. Méthode d'imputation proposée pour M16 (sans modifier le code ici)

Notations : ménage *i* de la microsimulation (poids *w_i*, *uc_i*, décile M16 *d(i)*) ; fonction *f* ; *ΔG_f(t)* la
variation de dépense publique de la fonction *f* due au programme (M€ de 2025, indexés sur le PIB nominal comme les
`transferts` actuels de M16) ; *s_{f,d}* la part du décile *d* dans la masse de *f* (`part_de_la_masse`, 2023) ;
*UC_d = Σ_{j∈d} w_j uc_j*.

1. **Clé par décile** (option A, immédiate) : uniforme par UC à l'intérieur du décile.

   ΔS_{f,i}(t) = ΔG_f(t) · 10⁶ · s_{f,d(i)} · uc_i / UC_{d(i)}

2. **Clé micro d'usage** (option B, plus précise si les variables existent dans `m`) :

   ΔS_{f,i}(t) = ΔG_f(t) · 10⁶ · k_{f,i} / Σ_j w_j k_{f,j}

   avec k_enseignement = nombre d'enfants de 3 à 17 ans (**à ajouter** à M10 : seul `enfants` < 18 ans existe) ;
   k_culture = k_collectives = `npers` ; k_santé = Σ_personnes p(âge), avec p un profil par âge (aucune source ouverte
   par personne retenue ici : IA88 fig. 7 donne un profil par âge de la personne de référence, en €/UC).

3. **Variation de consommation publique non affectée** (règle budgétaire, `conso_publique` de M8) [H] : structure
   constante de 2023.

   ΔG_indiv = 0,646 · ΔG ; ΔG_coll = 0,354 · ΔG ;
   ΔG_f = ΔG_indiv · π_f, avec π = santé 0,503, enseignement 0,260, protection sociale 0,186, culture 0,051 (P31 COFOG 2023).

   Pour la protection sociale, utiliser la clé « action sociale » des CND, hors logement.

4. **Volume ou valeur** [H] : valoriser la variation **en volume au coût de base**, soit
   ΔG_f(t) = G_f,2023 · (g_vol,scn(t) / g_vol,ref(t) − 1) · indexation nominale. Ainsi, une hausse du point d'indice ne
   compte pas comme davantage de service (elle passe déjà par le canal `salaires` de M16). La variante « en valeur »
   reprend la convention des CND.

5. **Indicateurs publiés** (en plus des sorties actuelles, sans modifier `reel`) :
   - ΔNVE_i = reel_i + Σ_f ΔS_{f,i} (€ ; reel_i = effet monétaire réel actuel de M16) ;
   - par décile : €/UC et en % du niveau de vie élargi de base, NVE_d = nv_d + Σ_f S_{f,d}, où S_{f,d} vient du
     tableau 1.2 indexé sur le PIB nominal ;
   - classement des déciles **inchangé** (niveau de vie usuel, comme l'Insee) ;
   - contrôle : Σ_i w_i ΔS_{f,i} = ΔG_f · 10⁶ (transfert exact).

## 5. Ce que dit la littérature

- **Consensus** : en France, les services publics individualisables sont **progressifs en niveau** et quasi
  proportionnels par tête. En 2023, ils valent 13 400 €/UC au D1 contre 7 900 au D10 [L, IA118]. Ils contribuent pour
  51 % à la baisse du pseudo-Gini (−0,57 point dans la décomposition de la fig. 3a), contre 36 % pour les prestations
  en espèces [L, IA118]. Ce résultat se retrouve pour 2018 (« deux fois plus ample » en intégrant les services, RPM
  2021), 2019 (IA88) et 2023. Il est comparable à l'ordre de grandeur OCDE : réduction des inégalités d'un cinquième à un
  tiers selon Verbist et al. (2012) [L, B]. L'enseignement est le plus stable d'une année à l'autre (ratio D1/D10 de
  1,8 à 1,9 en 2018, 2019 et 2023), avec un supérieur en U.
- **Désaccords et fragilités** :
  1. **Santé**. Le profil par décile change selon la méthode : D1/D10 = 1,29 en 2018 et 2019, 1,12 en 2023 avec un pic
     au D2 (6 025 €/UC). L'imputation par consommation moyenne de catégorie ignore l'état de santé ; la note Insee
     indique qu'une imputation sur l'état réel ne changerait les indicateurs qu'« à la marge ». La littérature
     internationale oppose valeur d'assurance et consommation effective : non vérifié dans une source lue ici.
  2. **Valorisation au coût de production** : c'est une convention comptable (le Courrier des statistiques parle d'une
     « valorisation comptable, et non un montant » reçu). Elle ne mesure ni la qualité, ni l'efficience, ni la valeur
     pour l'usager. Une hausse de coût sans hausse de service apparaît comme un gain.
  3. **Unités de consommation** : l'échelle OCDE modifiée sert aussi aux services, alors qu'une échelle « ajustée des
     besoins » (plus de poids aux enfants et aux personnes âgées) est discutée dans la littérature OCDE et Eurostat.
     Non vérifié ici dans le texte des études.
  4. **Collectives** : répartition par tête ou selon le revenu, voir § 3. L'écart au D10 atteint +1 500 €/UC en 2018.
- **Absence de preuve** : **aucune estimation trouvée** de l'incidence **marginale** par décile d'une variation de
  dépense publique en France. Toutes les clés ci-dessus sont des **incidences moyennes** (répartition du stock). Les
  appliquer à une variation suppose que l'usage marginal suit l'usage moyen [H]. Aucune estimation trouvée non plus de
  la valeur pour l'usager (consentement à payer) des services publics par décile.

## 6. Non quantifiable avec les données disponibles

- **Incidence marginale** des créations ou suppressions de services (ciblage effectif d'un plan, par exemple
  l'éducation prioritaire contre le supérieur) : traitée par le choix de la clé de filière, en variante [H].
- **Qualité et productivité** des services : non traitées. Une baisse de dépense compensée par des gains de
  productivité serait comptée comme une perte. Mention qualitative.
- **Effets de long terme** (capital humain, santé) : hors champ du niveau de vie élargi courant ; ils passent par les
  modules de productivité s'ils existent.
- **Localisation fine** (bassins de vie) des dépenses collectives : absente de M16, d'où une répartition par personne [H].

## 7. Limites

- **Déciles différents** : M16 classe les **ménages** (poids `poids`) selon un niveau de vie approché à partir du
  revenu fiscal de référence (`nv_base`), alors que l'Insee classe les **personnes** selon le niveau de vie usuel
  ERFS/Ines. Appliquer *s_{f,d}* aux déciles M16 suppose que ces deux classements sont proches [H]. Mieux vaut l'option
  B (clés micro), puis un contrôle de la répartition obtenue avec le tableau 1.2.
- Arrondis de publication : les Md€ par vingtième sont donnés à 0,1 près, ce qui fait une erreur de ± 20 à 40 €/UC par
  dixième. Pour le logement des dixièmes aisés, l'erreur relative est forte.
- Statistiques expérimentales de l'Insee, révisées d'une édition à l'autre (base 2014 puis base 2020, ISBLSM intégrées).
- Ces travaux mêlent APU et ISBLSM. Pour un programme public, la clé est bonne, mais la masse de base doit être celle
  des APU (P31 S13).

## 8. Questions restées sans réponse

1. Profil de dépense de santé remboursée **par personne et par âge** en données ouvertes (DREES, Ines-Omar) : non
   recherché ou non trouvé ici. Il serait nécessaire pour la clé micro « santé ».
2. Ventilation 2023 de l'enseignement **par filière** et par dixième : seule l'édition 2018 la publie.
3. Réconciliation exacte des fonctions CND et COFOG (santé −12 Md€, enseignement +14 Md€).
4. Fichier `donnees_ia88.xlsx` (vingtièmes 2019) : erreur HTTP 500 au téléchargement ; le xlsx IA88 principal contient
   déjà les tableaux par vingtième.
5. Incidence marginale d'une variation de dépense (contre incidence moyenne) : aucune estimation trouvée pour la France.
6. Échelle d'équivalence ajustée des besoins appliquée à la France : aucune estimation trouvée dans les sources lues.
