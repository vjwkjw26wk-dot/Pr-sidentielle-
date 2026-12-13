# L6 — Évaluation des mesures et optimisation : note méthodologique (veille du 13/12/2026)

Objet : fixer, **avant toute implémentation**, les conventions du lot 6 (SUIVI.md : « 6 Optimisation — MVPF, Pareto ») :
(1) calcul d'une valeur marginale des fonds publics (MVPF) pour chaque mesure du catalogue à partir du modèle dynamique
(M8 + M16 + M43 + M44) ; (2) recherche de combinaisons de mesures non dominées (frontières de Pareto).

Statut : note de veille. **Aucune simulation n'a été lancée**, aucun chiffre du modèle n'est produit ici. Les seuls
chiffres sont ceux des sources (avec clé `labo/sources.yaml`) et deux résultats déjà versés au dépôt (validation
d'additivité v0.4, lot 5), signalés comme tels. Étiquettes : [F] fait, [E] estimation publiée, [H] hypothèse ou
convention, [O] opinion (REGLES.md §1). Chaque convention est donnée sous la forme **choix recommandé / variantes à
présenter** ; toutes sont des [H] : ce sont des choix normatifs ou de méthode, pas des mesures.

---

## 1. Ce que dit la littérature

### 1.1 Consensus

- **Définition.** Le MVPF d'une politique est le rapport entre la disposition à payer (WTP) de ses bénéficiaires et son
  coût net pour les finances publiques, ce coût incluant les effets budgétaires des réactions comportementales
  (« externalité fiscale ») (Hendren et Sprung-Keyser, 2020, `hendren_sprung_keyser_2020` ; Finkelstein et Hendren,
  2020, `finkelstein_hendren_2020`). Les institutions françaises qui l'utilisent reprennent cette définition (IPP,
  `ipp_mvpf_methode` ; CAE, `cae_note84_education_2025`, qui la nomme « indice d'efficience de la dépense publique »).
- **MVPF infini.** Bénéfice positif et coût net nul ou négatif : la mesure s'autofinance, MVPF infini, amélioration
  au sens de Pareto (Hendren et Sprung-Keyser 2020 ; 2022, `hendren_sprung_keyser_2022` ; CAE Focus 111 ; Bastani 2025).
- **Mesures de recettes.** Le MVPF d'une hausse d'impôt est le coût en bien-être par euro de recette nette ; une
  dépense de MVPF A financée par un impôt de MVPF B améliore le bien-être (à bénéficiaires de même poids social) si
  A > B. Le MVPF n'intègre **pas** de coût d'opportunité des fonds publics forfaitaire (φ) : le coût de la levée est
  porté par le MVPF de l'instrument de financement (Hendren et Sprung-Keyser 2022 ; Bastani 2025, `bastani_2025`).
- **Pas de pondération dans le ratio.** Le MVPF est une somme non pondérée de WTP ; les jugements distributifs
  s'introduisent ensuite par des poids sociaux (Hendren et Sprung-Keyser 2022 ; Bastani 2025 ; Saez et Stantcheva 2016,
  `saez_stantcheva_2016` ; Hendren 2020, `hendren_2020_inverse_optimum`).
- **Ordres de grandeur [E, États-Unis].** 133 politiques évaluées ; les investissements directs dans la santé et
  l'éducation des enfants modestes ont les MVPF les plus élevés (moyenne supérieure à 5, souvent autofinancés) ; les
  politiques destinées aux adultes sont en général entre 0,5 et 2 (Hendren et Sprung-Keyser 2020). Champ : évaluations
  quasi expérimentales américaines, équilibre partiel ; **non transposable** tel quel au modèle (borne de contrôle).
- **France [E].** Le CAE (Grenet et Landais, note n° 84, 2025) classe des politiques éducatives par MVPF : réduction
  de la taille des classes en primaire et tutorat autofinancés, redoublement proche de zéro ou négatif. Internat
  d'excellence de Sourdun : MVPF 4,5, taux d'actualisation 3 %, externalité fiscale limitée aux gains salariaux (Focus
  n° 111, `cae_focus111_sourdun_2025`). Champ : mesures ciblées, équilibre partiel, extrapolation de gains salariaux.

### 1.2 Désaccords

- **Critère de classement.** García et Heckman (2022, `garcia_heckman_2022`) reprochent au MVPF de juger une dépense
  à budget agrégé donné, sans compter le coût social de la levée des fonds ni l'échelle du programme ; Hendren et
  Sprung-Keyser (2022) répondent que ce coût est porté par le MVPF de l'instrument de financement et qualifient une
  partie de la critique de malentendu de définition. Almlund et Andersen (2025,
  `almlund_andersen_2025`) montrent que le MVPF classe correctement des hausses marginales de dépense **nette**, mais
  que pour une hausse de dépense **brute** le bon critère est le bénéfice social net marginal, l'équivalence supposant
  des rendements d'échelle constants. Conséquence pour le modèle : les mesures du catalogue ne sont pas marginales ;
  vérifier la linéarité par une variante à échelle réduite (§3.6).
- **Coût d'opportunité des fonds publics.** La doctrine française d'évaluation socioéconomique des investissements
  multiplie la dépense publique nette par 1 + COFP, avec COFP = 0,20 (Complément opérationnel E, Maurice et Quinet,
  2019, `fs_guide_ese_2017`) ; l'approche MVPF l'exclut et le remplace par le MVPF du financement. Les deux ne doivent
  pas être cumulés (§2.7).
- **Taux d'actualisation.** 3 % dans les applications MVPF (Hendren et Sprung-Keyser 2020 ; CAE) ; 1,2 % + β × 2 % dans
  la doctrine française depuis 2021 (§2.4). Pas de consensus sur le taux applicable aux flux budgétaires.
- **Poids distributifs.** Aucun consensus sur leur valeur : poids généralisés fondés sur des principes (Saez et
  Stantcheva 2016) ; poids « inverses » révélés par le système fiscal existant (Hendren 2020) ; pour l'Allemagne,
  Isaak et Jessen (2024, `isaak_jessen_2024`) trouvent que le système de 2019 serait optimal si un euro du premier
  décile valait environ trois fois un euro médian (statique, une période) [E, Allemagne].

### 1.3 Absence de preuve

- **Aucune estimation trouvée** de MVPF calculé à partir d'un **modèle macroéconomique dynamique bouclé** (effets de
  demande, prix, taux d'intérêt, dette) pour la France ; les MVPF publiés sont d'équilibre partiel. La littérature du
  « dynamic scoring » (Mankiw et Weinzierl 2006, `mankiw_weinzierl_2006` : environ la moitié d'une baisse d'impôt sur
  le capital s'autofinance dans un modèle néoclassique standard [E, modèle théorique]) traite l'autofinancement, pas
  la WTP.
- **Aucune estimation trouvée** de MVPF pour des mesures macroéconomiques françaises (TVA, IS, âge de la retraite,
  droits de douane, emploi public). L'IPP présente la méthode sans application chiffrée sur la page lue.
- **Aucune estimation trouvée** de poids sociaux révélés pour la France (l'équivalent d'Isaak et Jessen 2024).
- Aucune étude trouvée sur l'optimisation multi-objectifs de **programmes** de politique économique par métamodèle
  d'un modèle macro ; les méthodes (ε-contrainte, NSGA-II, plans d'expérience, émulateurs) viennent de la recherche
  opérationnelle et de l'analyse des modèles numériques (§4).

---

## 2. Conventions du MVPF

### 2.1 Définition et signes

MVPF_H = WTP_H / C_H, où WTP_H est la variation actualisée de bien-être des ménages exprimée en euros, et C_H la
variation actualisée du coût net pour les administrations publiques, sur l'horizon H (§3.1 pour les formules).

| WTP | C (coût net) | Lecture | Restitution |
|---|---|---|---|
| > 0 | > 0 | dépense « ordinaire » | ratio |
| > 0 | ≤ 0 | s'autofinance : **MVPF = +∞** | « ∞ » + afficher WTP et −C séparément |
| < 0 | < 0 (recette) | mesure de recettes ou d'économie : coût en bien-être par euro gagné | ratio (comparé aux MVPF de dépenses) |
| < 0 | ≥ 0 | perd de l'argent et du bien-être | « dominée » (pas de ratio) |
| ≈ 0 | ≈ 0 | non interprétable | afficher les deux termes |

**Recommandé** : ne jamais publier le ratio seul ; toujours le triplet (WTP, C, MVPF), car le ratio est instable quand
C tend vers zéro et son signe est ambigu (Hendren et Sprung-Keyser 2022 insistent sur le cas infini). [H]

### 2.2 Externalité fiscale

**Recommandé** : C inclut **tous** les effets budgétaires que le modèle représente : comportements (M13), emploi et
salaires (M8, M31), prix, revenus du patrimoine, croissance (M44 : capital public, R&D, capital éducatif), pensions
(M9), et effet des taux sur la charge d'intérêts de l'encours (§3.3). Variantes : (a) **statique** (microsimulation
seule, coût mécanique) ; (b) **équilibre partiel** (statique + comportements M13 ; c'est le champ comparable aux MVPF
publiés) ; (c) **bouclé** (modèle complet, central). Présenter les trois : l'écart (c) − (b) est la contribution du
bouclage macroéconomique, que la littérature ne mesure pas (§1.3). [H]

### 2.3 Horizons

Les mesures démarrent en 2027 (convention des programmes). **Recommandé** : trois horizons, cohérents avec
`rapport/livrables/mesures_impacts.csv` : **court 2029** (3 ans), **moyen 2037** (10 ans), **long 2047**.
Variante : **régime permanent** pour les mesures pérennes : flux annuels de 2047 prolongés à l'infini à croissance g,
avec r > g (valeur terminale), présentée séparément car elle dépend d'une extrapolation [H]. Les MVPF publiés sur
l'éducation reposent sur des horizons de vie active (gains de carrière de 23 à 64 ans dans le Focus 111 du CAE,
carrière de 30 ans dans la note n° 84 ; extrapolation jusqu'à 65 ans chez Hendren et Sprung-Keyser) : un MVPF 2029 d'une mesure d'éducation est mécaniquement bas et ne doit pas être comparé à
ces valeurs. Restituer l'**année d'autofinancement** (première année où la somme actualisée de C devient ≤ 0), si elle
existe avant 2047.

### 2.4 Actualisation

Valeurs vérifiées (doctrine française, taux réels, euros constants) :

| Texte | Taux sans risque | Prime de risque | Taux pour β = 1 | Source lue |
|---|---|---|---|---|
| Lebègue (2005) | — (taux unique 4 %, décroissant au-delà de 30 ans) | aucune | 4 % | via `geerolf_taux_actualisation` [C, contrôle] |
| Quinet (2013) | 2,5 % jusqu'en 2070, 1,5 % au-delà | 2 % × β jusqu'en 2070, 3 % × β au-delà | **4,5 %** | via `cgdd_actualisation_2025` |
| Révision 2021 (Complément opérationnel I, avis du comité présidé par R. Guesnerie) | **1,2 %** | 2 % × β | **3,2 %** | `cgdd_actualisation_2025` ; β = 1 si β inconnu |

La valeur 4,5 % de la question est donc celle de Quinet (2013), **remplacée en 2021** par 3,2 % (β = 1). Au-delà de
2070 la révision n'a pas fixé de nouvelle valeur (« modifications en cours d'examen ») ; sans objet pour un horizon 2047.

**Recommandé** : **3,2 % réel** central (doctrine en vigueur, β = 1) ; il est aussi proche du 3 % des MVPF publiés,
ce qui préserve la comparabilité. **Variantes** : 1,2 % (taux sans risque : flux budgétaires certains, ou mesures dont
le bénéfice n'est pas corrélé au cycle) ; 4,5 % (Quinet 2013, comparabilité avec les évaluations antérieures à 2021) ;
**contrôle de cohérence** : coût actualisé au taux apparent réel de la dette du modèle, qui rend C égal à la variation
actualisée de la dette à l'horizon (§3.3). Le même taux s'applique à WTP et à C dans la variante centrale ; année de
référence de l'actualisation : 2027 ; unité : euros de 2023 (comme M43). [H]

Non vérifié directement : le texte du Complément opérationnel I (2021) et le guide 2023 de France Stratégie (URL
bloquée pendant la veille) ; les valeurs viennent de la note du CGDD de septembre 2025 qui les reprend (B).

### 2.5 Valorisation des bénéfices (WTP)

| Composante | Recommandé | Variantes | Justification |
|---|---|---|---|
| Revenu disponible monétaire | Δ niveau de vie réel par UC (M16, canaux 1 à 7), par décile, € 2023 | aucune | WTP = variation de revenu pour un transfert monétaire (théorème de l'enveloppe ; Hendren et Sprung-Keyser 2020) [H] |
| Services publics individualisables (santé, éducation, action sociale, culture) | **au coût, en volume** (convention Insee du niveau de vie élargi, M43, `insee_ia118_cnd_2023`) dans une variante « élargie » | WTP < coût : facteur de valorisation [H] dans [0,5 ; 1] faute d'estimation française | l'Insee valorise au coût de production ; les MVPF publiés valorisent l'en-nature à la WTP, qui peut être inférieure au coût (Hendren et Sprung-Keyser 2020, cas des bons alimentaires) |
| Services collectifs (défense, administration…) | **exclus** du central ; variante élargie : par UC, uniforme (M43) | — | aucune WTP mesurable ; l'Insee les répartit par convention |
| Biens publics productifs (capital public, R&D, capital éducatif, M44) | **pas de valorisation séparée** : leur bénéfice passe par les revenus futurs (salaires, emploi) déjà dans M16 | variante : valeur résiduelle du stock en 2047 (stock additionnel × productivité marginale du modèle, actualisé) | sinon double compte ; sans valeur résiduelle, le MVPF 2047 d'un investissement est une borne basse |
| Emploi : retours à l'emploi de chômeurs (chômage involontaire) | gain net (salaire d'embauche − allocation perdue, canal 3 de M16) | variante : moitié du gain (valeur du temps non travaillé) [H] | chômage involontaire : gain de bien-être réel |
| Offre de travail induite (participation, report de l'âge de départ) | **WTP = effet mécanique seulement** : pas de gain pour le revenu supplémentaire choisi ; perte de pension ou de temps libre comptée | variante « revenu » : compter le revenu supplémentaire (borne haute, à signaler) | enveloppe : à la marge, le revenu gagné compense le temps perdu ; seule l'externalité fiscale (impôts sur ce revenu) va dans C (Hendren et Sprung-Keyser 2020 ; Bastani 2025, MVPF = 1/(1+ε) pour un impôt proportionnel) |
| Effets non monétaires (santé, criminalité, environnement) | **non comptés** (le modèle ne les représente pas) ; mentionnés qualitativement | — | §5 |

Pondérations distributives. **Recommandé** : MVPF central **non pondéré** + tableau de la WTP **par décile** (M16,
M43) sans pondération, comme la littérature (§1.1). **Variantes** : (i) MVPF pondéré avec des poids g_d = (y_d /
y_médian)^(−e), e ∈ {0 ; 1 ; 2} [H, aversion à l'inégalité au sens d'Atkinson ; normalisation : moyenne pondérée
des poids = 1] ; (ii) poids « revendiqués » : quels poids rendraient deux mesures équivalentes (approche inverse de
Hendren 2020), présentés comme résultat, pas comme norme. Les poids de Saez et Stantcheva (2016) servent de cadre ; ils
ne fournissent pas de valeurs pour la France. [H]

### 2.6 Trois grandeurs à ne pas confondre

| Grandeur | Ce qu'elle mesure | Dans le modèle | Erreur courante |
|---|---|---|---|
| **Économie / coût budgétaire** | Δ solde public primaire actualisé | M8 (APU) | la présenter comme un bénéfice social |
| **Gain de PIB** | Δ production intérieure | M8 | l'assimiler au bien-être : il inclut l'amortissement, les revenus versés au reste du monde, et ne déduit ni l'effort de travail supplémentaire ni la perte de loisir |
| **Bénéfice social (WTP)** | Δ niveau de vie (élargi ou non) des ménages résidents | M16 + M43 | additionner WTP **et** économie budgétaire **et** PIB : double compte |

Règle : le PIB n'entre jamais au numérateur du MVPF. Il reste un indicateur d'optimisation (§4) à côté du niveau de
vie. Les économies budgétaires n'entrent qu'au dénominateur. [H]

### 2.7 Coût d'opportunité des fonds publics

**Recommandé** : **pas de COFP** dans le MVPF (Hendren et Sprung-Keyser 2022) ; le coût de la levée est porté par
le MVPF des mesures de recettes du catalogue. **Variante** pour comparaison avec la doctrine française : bénéfice
net = WTP − (1 + 0,20) × C (`fs_guide_ese_2017`, COFP = 0,20) — à présenter à part, jamais combinée au MVPF. [H]

---

## 3. Calcul à partir du modèle dynamique

### 3.1 Formules

Notation : écarts variante − référence, euros 2023 (déflateur du PIB pour les grandeurs publiques, prix à la
consommation du ménage pour le niveau de vie, comme M16), δ_t = (1 + r)^−(t − 2027).

- WTP_H = Σ_{t=2027..H} δ_t · Σ_d UC_d,t · ΔNV_d,t, où ΔNV_d,t est la variation du niveau de vie par UC du décile d
  (M16 ; + M43 dans la variante élargie). Les déciles restent ceux de l'année de base (incidence par décile initial,
  convention de M16).
- C_H = −Σ_{t=2027..H} δ_t · ΔSP_t + Σ_t δ_t · Δi_t · D^ref_{t−1}, où SP est le solde primaire des APU et le second
  terme est l'effet de la variation du taux apparent sur l'encours **de référence** (externalité de taux, prime
  souveraine).
- MVPF_H = WTP_H / C_H ; MVPF par décile : WTP_d,H / C_H (part du bénéfice par euro de coût net).

### 3.2 Régime de politique économique

Le régime R2 (règle d'ajustement budgétaire, M23) réagit à la mesure : il corrigerait une partie du déficit
qu'elle crée par d'autres dépenses ou recettes, qui ont leur propre WTP. **Recommandé** : MVPF unitaires calculés
sous **R0** (aucune règle budgétaire) avec le régime monétaire et la prime souveraine centraux (pour que
l'externalité de taux existe). **Variante** : R0 à taux exogènes (externalité de taux nulle, comparable aux MVPF
publiés). Les programmes complets restent évalués sous R2 pour les trajectoires de dette ; le MVPF d'un programme
sous R2 n'est pas interprétable comme celui de ses mesures. [H]

### 3.3 Dette et charge d'intérêts

Identité : ΔD_t = (1 + i_t) ΔD_{t−1} + Δi_t D^ref_{t−1} − ΔSP_t (à la précision des arrondis). En actualisant au
taux apparent i, la somme actualisée des déficits primaires additionnels plus l'effet de taux sur l'encours égale la
variation actualisée de la dette en H. Donc :

- **Recommandé** : ne **pas** ajouter les intérêts payés sur la dette créée par la mesure elle-même à C (double compte
  avec l'actualisation) ; **ajouter** l'effet de taux sur l'encours de référence (externalité de taux, terme de §3.1).
- **Variante de contrôle** : C'_H = δ_H · ΔD_H (dette à l'horizon, actualisée au taux apparent). Écart entre C et C' =
  différence entre taux d'actualisation et taux apparent : à publier, il mesure la sensibilité au choix de §2.4.
- Les mesures permanentes laissent une dette en 2047 qui sera remboursée après l'horizon : elle est dans C (via ΔSP
  passés) mais les bénéfices futurs ne sont pas dans WTP → MVPF_2047 biaisé vers le bas pour l'investissement, vers le
  haut pour les mesures dont les coûts croissent après 2047 (retraites) : variante régime permanent (§2.3). [H]

### 3.4 Mesures de recettes

Pour une hausse d'impôt : WTP < 0 (perte de niveau de vie, y compris indirecte : salaires, prix, emploi), C < 0
(recette nette dynamique). MVPF = |WTP| / |C| = coût en bien-être par euro levé. Cas limite : recette nette ≤ 0
(côté descendant de la courbe de Laffer dans le modèle) → mesure **dominée** (§2.1). Comparaison utile : dépense A
financée par recette B → améliore le bien-être non pondéré si MVPF_A > MVPF_B ; avec poids, si ḡ_A · MVPF_A > ḡ_B ·
MVPF_B (Hendren et Sprung-Keyser 2022). Pour les baisses d'impôt : WTP > 0, C > 0, même lecture qu'une dépense. [H]

### 3.5 Bouclage macroéconomique (demande)

Dans M8, une dépense augmente l'activité à court terme (multiplicateur) et donc les recettes : l'externalité fiscale
de court terme contient un effet de **demande** absent des MVPF publiés, qui dépend de l'écart de production, de la
réaction monétaire et du commerce. **Recommandé** : présenter pour chaque mesure la décomposition C = coût statique +
comportements (M13) + bouclage (M8) ; le MVPF « équilibre partiel » (b) est celui à comparer à la littérature, le MVPF
« bouclé » (c) est le central du projet, conditionnel au régime et aux paramètres structurels (ρ, allocation de Z, φ :
lot 5). Ne pas présenter un MVPF infini qui ne tient qu'au multiplicateur de court terme sans l'horizon 2047. [H]

### 3.6 Taille des mesures

Le MVPF est un concept marginal ; les mesures du catalogue sont de grande taille (dizaines de milliards d'euros).
**Recommandé** : calculer à l'échelle annoncée **et** à 10 % de cette échelle ; si les MVPF diffèrent de plus de
10 % [H], signaler la non-linéarité (Almlund et Andersen 2025 : l'équivalence des critères suppose des rendements
d'échelle constants).

### 3.7 Pièges propres au dépôt

- Aides au logement : dans M10/M16, exclues de M43 (sinon double compte) — à conserver.
- Revalorisation du point d'indice : revenu des agents (M16), pas supplément de service (M43 en volume) — à conserver.
- Incidence des cotisations employeurs, de l'IS et des impôts de production : passe par les salaires, les prix et les
  revenus du patrimoine (M16, canaux 2, 4, 6) ; le résiduel du canal 8 doit être publié avec le MVPF.
- Ménages non résidents et revenus versés au reste du monde : hors WTP (résidents seulement).

---

## 4. Optimisation multi-objectifs

### 4.1 Problème

Variables : ~30 mesures, binaires ou échelonnées (niveaux discrets), avec contraintes d'exclusion (deux réglages de
l'âge légal ne peuvent coexister) et de cohérence (financement). Objectifs (écarts à la référence, R2 pour les
trajectoires, sauf mention) :

| Indicateur | Définition | Horizon |
|---|---|---|
| Niveau de vie médian | Δ niveau de vie réel du 5e décile (M16 ; variante élargie M43) | 2037, 2047 |
| Bas de distribution | Δ niveau de vie D1 (préféré à D1/D10 et au Gini : linéaire, donc compatible avec le métamodèle) ; Gini en contrôle (statique uniquement aujourd'hui) | 2037 |
| Emploi | Δ emploi (milliers) | 2032, 2047 |
| Productivité | Δ productivité horaire ou PIB par emploi | 2047 |
| Dette | Δ dette / PIB | 2047 |
| Solde | Δ solde public / PIB | 2029, 2037 |

**Recommandé** : fronts à **2 ou 3 objectifs** (ex. niveau de vie médian 2047 × dette 2047 sous contrainte « D1 ≥ 0 »),
les autres objectifs étant traités en contraintes. Au-delà de trois objectifs, la plupart des combinaisons deviennent
non dominées et le front perd son pouvoir de discrimination. [H]

### 4.2 Métamodèle additif avec interactions

y_k(x) = Σ_i β_k,i(x_i) + Σ_{(i,j) ∈ P} γ_k,ij(x_i, x_j), avec β_k,i(x_i) l'effet simulé de la mesure i seule à son
niveau x_i (un coefficient par niveau, pas d'interpolation linéaire non vérifiée) et P l'ensemble des paires
d'interaction retenues.

Justification : 30 mesures → 435 paires ; le modèle complet ne peut pas évaluer 2^30 combinaisons. Le dépôt a déjà
**deux preuves que l'additivité échoue par endroits** :
- `resultats/validation_additivite.md` (interface v0.4, ancienne version du modèle) : additivité très bonne pour la
  redistribution et la baisse des prélèvements (écarts de dette 2032 ≤ 0,11 pt), mais **mauvaise** pour le bloc
  « protection commerciale et production » (écart de dette 2032 de −3,91 pts, de PIB +0,84 pt) [E, modèle v0.4] ;
- lot 5 (`labo/fiches/L5/RAPPORT_lot5.md`) : interactions entre paramètres structurels ρ × allocation de Z de l'ordre
  de 20 % de l'effet sur la dette pour un programme [E, modèle].

**Recommandé** :
1. Effets principaux : une simulation par mesure et par niveau (sous R0 pour les MVPF, R2 pour les trajectoires).
2. Interactions : **repérage par canaux** (paires partageant un canal : commerce × relocalisation × énergie ×
   TVA ; âge de la retraite × emploi des seniors × assurance chômage ; prélèvements × règle budgétaire), puis plan
   factoriel fractionnaire de **résolution V** (effets principaux et interactions d'ordre 2 non confondus ; Box,
   Hunter et Hunter 2005) sur les blocs à risque seulement.
3. Validation : ≥ 50 [H] paquets tirés au hasard + **tous** les points des fronts retenus simulés par le modèle
   complet ; tolérances = seuils du banc d'essai (REGLES.md §5 : 0,1 % de PIB, 0,05 pt de chômage, 0,5 pt de dette
   pour les effets des programmes). Un bloc qui dépasse la tolérance est modélisé en interaction ou exclu de
   l'optimisation additive.
4. **Aucun point de front n'est publié sans simulation jointe** par le modèle complet.

Alternative si les interactions sont nombreuses : émulateur statistique (processus gaussien, Kennedy et O'Hagan 2001)
et analyse de sensibilité globale (Saltelli et al. 2008) ; plus coûteux, moins lisible.

### 4.3 Algorithme

- Taille : 2^30 ≈ 1,07 × 10^9 combinaisons binaires ; avec des niveaux échelonnés (ex. 3 niveaux), 3^30 ≈ 2 × 10^14.
- Avec un métamodèle **additif**, les objectifs sont **linéaires** en variables binaires (un binaire par mesure et par
  niveau) ; avec interactions d'ordre 2, ils se linéarisent (une variable par produit de binaires). **Recommandé** :
  front **exact** par la méthode de l'ε-contrainte (Haimes, Lasdon et Wismer 1971 ; version AUGMECON, Mavrotas 2009)
  en programmation linéaire en nombres entiers : on maximise un objectif sous contraintes de niveau sur les autres,
  en balayant les niveaux. Énumération exhaustive vectorisée possible en contrôle pour un sous-ensemble (≤ 20-25
  mesures binaires).
- **NSGA-II** (Deb et al. 2002) : en **contrôle** ou si des objectifs non linéaires (Gini, D1/D10) sont gardés ; il
  donne une approximation du front sans garantie d'exhaustivité.

### 4.4 Pièges

- **Additivité** : §4.2 ; le front additif peut contenir des combinaisons infaisables en simulation jointe (cas du bloc
  commerce v0.4).
- **Effets de seuil** : règles budgétaires (R2 réagit aux écarts), prime souveraine non linéaire en dette, plafonds
  et planchers fiscaux, âge de départ discret. Un effet de seuil invalide l'additivité au voisinage du seuil : tester
  les paquets proches des fronts autour de ces seuils.
- **Incertitude des paramètres** : un front calculé dans la configuration centrale peut changer d'ordre sous d'autres
  conventions (lot 5 : l'ordre des programmes sur la dette n'est pas certain). **Recommandé** : recalculer les fronts
  pour chaque scénario de l'émulateur du lot 5 et publier, pour chaque paquet, la **probabilité d'être non dominé**
  sous les poids documentés du lot 5 (conditionnelle à ces poids, qui sont des [H]).
- **Lecture normative** : un front de Pareto ne désigne pas un programme ; il exclut seulement les combinaisons
  dominées. Le choix sur le front relève des pondérations politiques, à laisser à l'utilisateur (interface, lot 7).

---

## 5. Non quantifiable avec les données disponibles

| Mécanisme | Raison | Traitement |
|---|---|---|
| WTP pour les services publics en nature (France) | aucune estimation trouvée | au coût (Insee) + variante facteur [0,5 ; 1] [H] |
| Valeur du temps libre / pénibilité (retraite, durée du travail) | pas d'estimation transposable trouvée dans cette veille | convention de l'enveloppe ; variante borne haute |
| Effets sur la santé, la criminalité, l'environnement | non représentés dans le modèle | mention qualitative ; jamais mis à zéro silencieusement |
| Poids sociaux révélés pour la France | aucune estimation trouvée | variantes e ∈ {0 ; 1 ; 2} [H] |
| Bénéfices après 2047 | hors horizon du modèle | variante régime permanent [H] |
| Externalités entre générations (dette héritée) | pas de module générationnel complet (lot 4) | dette 2047 publiée à côté du MVPF |

---

## 6. Récapitulatif des conventions

| Convention | Recommandé | Variantes à présenter |
|---|---|---|
| Ratio | triplet (WTP, C, MVPF), ∞ si C ≤ 0 < WTP | — |
| Externalité fiscale | bouclée (modèle complet) | statique ; équilibre partiel (M13) |
| Horizons | 2029, 2037, 2047 ; année d'autofinancement | régime permanent |
| Taux réel | 3,2 % (FS 2021, β = 1) | 1,2 % ; 4,5 % (Quinet 2013) ; taux apparent de la dette |
| Base | 2027, euros 2023 | — |
| WTP monétaire | Δ niveau de vie M16 par décile | — |
| Services en nature | hors central ; variante élargie au coût (M43) | facteur WTP/coût 0,5-1 |
| Biens publics productifs | via revenus (pas de valeur séparée) | valeur résiduelle des stocks 2047 |
| Offre de travail induite | enveloppe (pas de gain) | revenu compté (borne haute) |
| Pondération | aucune + tableau par décile | e = 1, 2 ; poids inverses |
| COFP | aucun | WTP − 1,2 × C (doctrine FS) |
| Dette | ΔSP + effet de taux sur l'encours ; pas d'intérêts sur la dette propre | ΔD_H actualisée |
| Régime | R0, monétaire et prime centraux | R0 taux exogènes |
| Taille | échelle annoncée | 10 % de l'échelle |
| Optimisation | métamodèle additif + interactions par blocs, ε-contrainte exacte, validation jointe | NSGA-II ; émulateur GP |

## 7. Données

Aucune nouvelle donnée n'est nécessaire : le lot 6 utilise les sorties du modèle et les données déjà enregistrées
(M43 : `insee_ia118_cnd_2023`). Rien n'a été téléchargé.

## 8. Références (clés `labo/sources.yaml`)

- Hendren N., Sprung-Keyser B. (2020), « A Unified Welfare Analysis of Government Policies », *QJE* 135(3),
  1209-1318. https://www.nber.org/papers/w26144 — `hendren_sprung_keyser_2020`
- Finkelstein A., Hendren N. (2020), « Welfare Analysis Meets Causal Inference », *JEP* 34(4), 146-167.
  https://www.aeaweb.org/doi/10.1257/jep.34.4.146 — `finkelstein_hendren_2020`
- Hendren N., Sprung-Keyser B. (2022), « The Case for Using the MVPF in Empirical Welfare Analysis », NBER WP 30029.
  https://www.nber.org/papers/w30029 — `hendren_sprung_keyser_2022`
- García J. L., Heckman J. J. (2022), « Three Criteria for Evaluating Social Programs », *Journal of Benefit-Cost
  Analysis* 13(3), 281-286. https://nber.org/papers/w30507 — `garcia_heckman_2022`
- Bastani S. (2025), « The marginal value of public funds: a brief guide and application to tax policy »,
  *International Tax and Public Finance* 32(4), 919-956. https://link.springer.com/article/10.1007/s10797-024-09860-x
  — `bastani_2025`
- Almlund M., Andersen T. M. (2025), « Ranking Public Expenditure Programs », *Economics Letters*.
  https://www.vive.dk/en/publications/ranking-public-expenditure-programs-lxmp151x/ — `almlund_andersen_2025`
- Saez E., Stantcheva S. (2016), « Generalized Social Marginal Welfare Weights for Optimal Tax Theory », *AER* 106(1),
  24-45. https://eml.berkeley.edu/~saez/saez-stantchevaAER16.pdf — `saez_stantcheva_2016`
- Hendren N. (2020), « Measuring economic efficiency using inverse-optimum weights », *Journal of Public Economics*
  187. https://ideas.repec.org/a/eee/pubeco/v187y2020ics0047272720300621.html — `hendren_2020_inverse_optimum`
- Isaak N., Jessen R. (2024), « Normative Judgments Implicit in the Tax System: A Simulation Approach », IZA DP 17566.
  https://docs.iza.org/dp17566.pdf — `isaak_jessen_2024`
- Grenet J., Landais C. (2025), « Éducation : comment mieux cibler la dépense publique », Note du CAE n° 84.
  https://cae-eco.fr/static/pdf/CAE084_Education_250618_EN.pdf — `cae_note84_education_2025`
- Fajeau M., Grenet J., Landais C., Fougère C., Laveissière E. (2025), Focus du CAE n° 111 (internat de Sourdun).
  https://cae-eco.fr/static/pdf/Focus_111_MVPF_Sourdun_250521.pdf — `cae_focus111_sourdun_2025`
- IPP, « Marginal value of public funds » (fiche méthode). https://www.ipp.eu/en/method/marginal-value-of-public-funds-2/
  — `ipp_mvpf_methode`
- CGDD (2025), « Taux d'actualisation pour les projets de prévention d'inondation : mise à jour des recommandations »
  (Maurice, Ni, Quinet et al.), reprenant Quinet (2013) et le Complément opérationnel I (2021).
  https://www.ecologie.gouv.fr/sites/default/files/documents/Note_taux_actualisation_VF.pdf — `cgdd_actualisation_2025`
- France Stratégie et DG Trésor (2017), *Guide de l'évaluation socioéconomique des investissements publics* ;
  Complément opérationnel E (Maurice et Quinet, 2019), COFP = 0,20. — `fs_guide_ese_2017`
- Geerolf F., « Le taux d'actualisation public » (page de synthèse). https://fgeerolf.com/taux-actualisation.html —
  `geerolf_taux_actualisation` (contrôle)
- Mankiw N. G., Weinzierl M. (2006), « Dynamic Scoring: A Back-of-the-Envelope Guide », *Journal of Public Economics*
  90(8-9), 1415-1433. https://www.nber.org/papers/w11000 — `mankiw_weinzierl_2006`
- Deb K., Pratap A., Agarwal S., Meyarivan T. (2002), « A fast and elitist multiobjective genetic algorithm: NSGA-II »,
  *IEEE Transactions on Evolutionary Computation* 6(2), 182-197. https://dblp.org/rec/journals/tec/DebAPM02 —
  `deb_2002_nsga2`
- Haimes Y. Y., Lasdon L. S., Wismer D. A. (1971), « On a Bicriterion Formulation of the Problems of Integrated System
  Identification and System Optimization », *IEEE Transactions on Systems, Man, and Cybernetics* SMC-1(3).
  https://cir.nii.ac.jp/crid/1361418521010846464 — `haimes_1971`
- Mavrotas G. (2009), « Effective implementation of the ε-constraint method in Multi-Objective Mathematical
  Programming problems », *Applied Mathematics and Computation* 213(2), 455-465. — `mavrotas_2009`
- Kennedy M. C., O'Hagan A. (2001), « Bayesian calibration of computer models », *JRSS B* 63(3), 425-464.
  https://ideas.repec.org/a/bla/jorssb/v63y2001i3p425-464.html — `kennedy_ohagan_2001`
- Saltelli A. et al. (2008), *Global Sensitivity Analysis: The Primer*, Wiley. — `saltelli_2008`
- Box G. E. P., Hunter J. S., Hunter W. G. (2005), *Statistics for Experimenters*, 2e éd., Wiley (plans
  factoriels fractionnaires). — non versée à `sources.yaml` (manuel de référence, non relu pendant cette veille)
- Insee Analyses n° 118 (comptes nationaux distribués 2023) — `insee_ia118_cnd_2023` (déjà au registre).

## 9. Questions restées sans réponse

1. Texte primaire du Complément opérationnel I (2021) et du guide France Stratégie 2023 non lus (URL bloquée) : les
   taux sont pris dans la note du CGDD de 2025 ; confirmer « réel » et la règle au-delà de 2070.
2. Taux de sensibilité utilisés par Hendren et Sprung-Keyser (2020) autour de 3 % : non lus (texte tronqué).
3. Existe-t-il un MVPF publié calculé dans un modèle macro bouclé (QUEST, Mésange, modèles de l'OFCE) ? Aucun trouvé.
4. Estimation française de la WTP pour les services publics en nature (rapport WTP/coût) : aucune trouvée.
5. Poids sociaux révélés par le système socio-fiscal français (équivalent d'Isaak et Jessen 2024) : aucune estimation
   trouvée ; calculable avec OpenFisca (M10), à proposer comme chantier.
6. Valeur du temps libre pour les réformes de retraite (WTP d'un report de l'âge) : non cherchée en détail.
7. Seuil de 10 % pour la non-linéarité (§3.6) et nombre de paquets de validation (§4.2) : conventions [H] à arbitrer.
8. Le Gini n'existe qu'en statique dans le modèle : faut-il un Gini dynamique (M16) pour l'optimisation ?
