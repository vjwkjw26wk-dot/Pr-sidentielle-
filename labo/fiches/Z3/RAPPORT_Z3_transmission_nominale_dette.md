# Mandat Z3 — transmission nominale et dette publique (14 déc. 2026)

> **Erratum (Z3 bis, 14 déc. 2026)** : (1) en pG2, les rémunérations publiques suivent les prix de t−1 et une dérive réelle, pas le salaire privé (tableau §1 et réponse 3b corrigés ci-dessous par cette note) ; (2) le test T4 (indexation des prestations) n'agissait que sur le revenu des ménages ; refait avec un indice commun : −7,3 / −7,4 / −7,5 (et non −7,3 / −5,5 / −3,9). Voir `labo/fiches/Z3b/RAPPORT_Z3bis_indexations.md`.

Aucun changement du central publié : non-régression p5 = 0,0 ; référence centrale reproduite (assertion dans z302). Une option de test ajoutée, inactive par défaut (`SPEC["indexation_prestations_k"] = 1`).
Scripts : `z301_decomposition_dette.py` (décomposition exacte), `z302_tests_isoles.py` (tests). Environnement des tests : architecture B de Z2 avec ν = 0 (R2, effort central imposé, sans fermeture, γ −0,66, β fixé), pour que la fermeture ne réagisse pas aux chocs.

## 1. Chaîne de transmission (code : `m8_modele._finances`, `_charge_cohortes`, `m17_dette`, `m24_monetaire`)

| Poste | Base / indexation | Délai |
|---|---|---|
| Impôts sur les produits | 41 % consommation nominale des ménages, 59 % PIB nominal | aucun |
| Impôts des ménages | revenus nominaux (salaires, EBE, revenus de la propriété, prestations) ; progressivité sur le revenu **réel** par actif seulement (barème indexé sur les prix) | aucun |
| IS | compte des sociétés (résultat), taux d'IS | aucun |
| Cotisations | masse salariale nominale × taux | aucun |
| Autres recettes | PIB nominal | aucun |
| Rémunérations publiques | salaire moyen du privé × emploi non marchand | aucun |
| Consommation publique hors rémunérations | volume exogène × prix à la consommation | aucun |
| Prestations (hors chômage) | volume exogène × prix à la consommation de **t−1** | 1 an |
| Allocations chômage | chômeurs × allocation | aucun |
| Autres dépenses (investissement, subventions, transferts) | ratio × **PIB nominal** | aucun |
| Intérêts | portefeuille par cohortes : durée de vie 7 ans, 7 % de BTF, **11 % d'OATi** (provision d'inflation de l'année) ; émissions au taux de marché de l'année | refinancement progressif |
| Taux | OAT = OAT de base + Δ Bund + Δ écart souverain ; directeur BCE : lissage 0,73, inflation 0,39, activité 0,30, appliqués à l'écart **de la zone euro** = 0,2 × écart français (reste de la zone exogène) ; Bund adaptatif 0,39 ; prime souveraine (scénario « centrale », 2SLS) : 1,0 pb par point de dette au-delà de 90 %, −13,7 pb par point de solde ; **pas d'effet de l'inflation française relative** sur l'OAT (estimé nul en panel : −1 ± 3 pb) | t−1 |
| Dette | D_t = D_{t−1} − solde_t (+ calage, nul en projection) ; ratio = D / PIB nominal | — |

## 2. Réconciliation des résultats de Z2

Identité exacte : Da/Ya − Db/Yb = (Da − Db)/Ya + Db·(1/Ya − 1/Yb). Chaque flux est séparé en part **neutre** (flux de référence × g_t, croissance relative du PIB nominal) et part **réelle ou relative** (le reste). Résidu : 0,00 dans tous les cas.

**Mélenchon, architecture B, 2046 (pts de PIB)** :

| Composante | ν = 0 | ν = 0,005 |
|---|---|---|
| Effet du PIB nominal sur le stock hérité (dette fin 2026) | −8,7 | −15,4 |
| Effet neutre sur les flux et la dette nouvelle de référence | +0,9 | −3,2 |
| Recettes, réel/relatif | −35,8 | −40,5 |
| dont mesures du programme (hors postes, +1,2 pt de PIB par an) | −21,2 | −21,2 |
| dont impôts des ménages / cotisations / IS / impôts sur les produits | −9,4 / −7,5 / −0,6 / +2,9 | −11,0 / −12,3 / +1,3 / +2,7 |
| Dépenses, réel/relatif | +5,9 | −6,0 |
| dont rémunérations publiques / autres dépenses / prestations / consommation / chômage | +7,3 / +5,8 / −5,2 / −1,8 / −0,2 | +3,3 / +5,8 / −12,8 / −5,6 / +3,3 |
| Intérêts, réel/relatif | −44,2 | −61,2 |
| dont moindre stock (effet boule de neige) | −31,7 | −45,9 |
| dont taux apparent (OAT −1,8 pt en 2046 : prime −1,65, directeur −0,44) | −12,6 | −15,3 |
| Stock-flux, résidu | 0,0 | 0,0 |
| **Total** | **−82,0** | **−126,2** |

**Articulation avec les chiffres publiés dans Z2** (−103, +68, −28) : ils sont arithmétiquement exacts mais mal libellés économiquement.
- −103 = recettes de référence × croissance relative du PIB nominal : c'est la part neutre des recettes, compensée presque entièrement par la part neutre des dépenses (+108) et des intérêts (+14).
- +68 = dépenses primaires mises à l'échelle des **prix à la consommation** (+8 %) et non du PIB nominal (+12 %) : l'écart (≈ 40 points) avait été classé en « dépenses directes ».
- −28 = dénominateur sur toute la dette de référence = stock hérité (−8,7) + dette nouvelle de référence (−19,1).
Le libellé « effet de l'inflation » attribué à −103 était donc trompeur : **l'érosion nominale proprement dite ne vaut que −9 à −15 points**.

**Prix relatifs (Mélenchon B, ν = 0, 2046)** : PIB nominal +11,9 %, prix à la consommation +8,2 %, déflateur du PIB +14,4 %, salaires +18,4 %. Les recettes suivent le PIB nominal et les salaires, les prestations suivent les prix à la consommation (avec un an de retard) : ce partage des prix relatifs est l'essentiel du gain « réel/relatif » hors mesures.

## 3. Tests isolés (architecture B, ν = 0 ; taux figés = chemins exacts de taux directeur et d'écart souverain de la référence, contrôlés : écart 0, dette ±10⁻⁵)

| Test | Dette 2046 (pts) | Prix conso 2046 | Lecture |
|---|---|---|---|
| T1a poussée salariale permanente (+0,5 %/an), taux figés | **−7,3** | +1,0 % | sans réaction des taux : stock −1,0, recettes −1,2, dépenses −2,0, intérêts −3,4 |
| T1b idem, régime monétaire central | −10,3 | +1,0 % | la BCE monte peu (poids 0,2) ; la prime baisse avec la dette et le solde |
| T1c idem, contrôle « Fisher » (OAT suit l'inflation française relative) | −12,8 | +1,1 % | l'OAT baisse quand même (−0,45) : la prime l'emporte |
| T1 transitoire (choc 2027-2036 seulement) | −1,1 / −3,5 / −7,4 | −0,1 % | les prix reviennent à la référence (rappel des salaires) |
| T2 refinancement de l'État +1 pt (court et long), crédits privés inchangés | **+32,7** | +0,3 % | taux apparent +1,06 pt ; intérêts +4,4 pts de PIB en 2046 ; effet boule de neige amplifié par une dette de référence de 261 % |
| T3 même choc, durée de vie 4 / 7 / 10 ans | +35,9 / +32,7 / +30,0 | | 2036 : +10,4 / +8,7 / +7,6 : la vitesse de refinancement compte surtout à 10 ans |
| T4 T1a avec indexation des prestations k = 1 / 0,5 / 0 | −7,3 / −5,5 / −3,9 | +1,0 / +0,9 / +0,8 % | désindexer réduit les prestations mais aussi la demande et le PIB nominal : effet net défavorable et petit |

Lecture : une hausse durable de 1 % du niveau des prix réduit le ratio d'environ 7 points à taux figés, dont 1 point seulement d'érosion du stock : le reste vient de l'amplification par les intérêts sur une dette très élevée. Le ratio est **bien plus sensible aux taux qu'aux prix** : +1 point de taux sur la dette publique pèse 4 à 5 fois plus qu'un point de prix.

## 4. Réponses

1. **Origine des résultats de Z2** : ni anomalie comptable (identités exactes, résidu nul, chaînes cohérentes avec le code), ni simple « érosion par l'inflation ». Ils combinent (i) les mesures du programme (−21) ; (ii) un **effet de prix relatifs** cohérent avec le modèle : salaires et déflateur du PIB montent plus que les prix à la consommation, donc les recettes plus que les prestations (−17 hors mesures) ; (iii) une **amplification par les intérêts** (−44 : boule de neige et prime en baisse), proportionnelle au niveau très élevé de la dette de référence B (261 %) ; (iv) une érosion du stock hérité modeste (−9). Ce qui est fragile, ce n'est pas la transmission mais son point de départ : en B, le chômage ne converge pas vers u*, ce qui entretient pendant 20 ans un écart d'inflation et de salaires, que la transmission répercute ensuite fidèlement.
2. **Correctement représentés** : distinction inflation française / zone euro (poids 0,2 ; reste exogène) ; réaction de la BCE à l'agrégat ; absence de prime d'inflation propre à la France (conforme à l'estimation en panel) ; refinancement progressif par cohortes, OATi ; indexations des recettes sur leurs bases nominales ; barème de l'IR indexé sur les prix.
3. **Absents ou insuffisants** : (a) les « autres dépenses » (≈ 8 % du PIB) suivent automatiquement le PIB nominal, sans règle d'indexation propre ; (b) les rémunérations publiques suivent le salaire privé sans délai (politique de point d'indice non représentée) ; (c) les prestations suivent les prix à la consommation avec un an de retard, sans distinction pensions / autres ; (d) aucun lien entre une perte durable de compétitivité ou un déficit extérieur et la prime souveraine ; (e) un écart de taux réel durable (inflation française plus forte, taux nominaux inchangés) est représenté, mais son amplitude dépend entièrement du chemin de prix, lui-même fragile en B.
4. **Réaction des taux longs ou prime de risque** : n'ajoutez pas de réaction de l'OAT à l'inflation française (base empirique contraire en union monétaire ; T1c montre en outre que ce n'est pas le canal dominant). La prime de risque existe déjà ; son coefficient de solde (−13,7 pb par point, 2SLS avec crise) est fort et détermine le tiers des intérêts « relatifs » ; incertitude documentée de 0,1 à 4,2 pb par point de dette au-delà de 90 %. Recommandation : publier les variantes de prime déjà estimées (haute 2,7 pb ; solde hors crise −4,0 pb), pas de nouveau mécanisme.
5. **Métriques à publier** avec le ratio : dette en euros constants (déflatée par les prix à la consommation) ; décomposition de l'écart de ratio en stock hérité / effet neutre / recettes / dépenses / intérêts (tableau §2) ; solde primaire (en points de PIB) ; charge d'intérêts en points de PIB et écart r − g ; dette rapportée aux recettes publiques ; écart de niveau des prix et de salaires à la référence.

## 5. Recommandation
- Intégrer la décomposition réconciliée (z301) comme outil standard de publication et corriger les libellés de Z2 (−103 et +68 ne sont pas des effets de l'inflation).
- Ne pas ajouter de réaction des taux à l'inflation française. Garder la prime estimée, avec ses variantes.
- Avant toute interprétation de la dette en B, résoudre la cause amont (convergence u → u* et prix relatifs) ; la transmission nominale vers la dette n'est pas en défaut.
- Documenter et, à terme, rendre explicites les indexations des rémunérations publiques et des « autres dépenses ».
