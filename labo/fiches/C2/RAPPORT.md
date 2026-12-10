# Chantier C2 — marché du travail : population active → emploi → salaires → production (11 décembre 2026)

Mécanisme `travail_v1` (`src/m41_travail.py`), actif dans `pC2` = pC1 + travail_v1. `m8_modele.py` et `m23_regimes.py`
ne sont pas modifiés ; aucun crochet n'a manqué (pas de `labo/propositions/C2_crochets.md`). Pas de commit.
Étiquettes : [D] donnée, [E] estimé, [L] littérature, [H] hypothèse, [A] approximation, [NV] non vérifié.
Toutes les valeurs de simulation sont des sorties du modèle [NV].

## 0. Résumé

1. **Objectif 1 atteint.** La pression salariale porte sur u − u* avec u* ENDOGÈNE (`u_star_courant`). u* est
   symétrique : u* = u_b + Σ/β. Pour −1 pt de PIB de cotisations employeurs, u* baisse de 1,46 pt (Mésange 2017 :
   −1,51 ; cœur : −2,93). Z2-09 est donc corrigé. La pente de Phillips est celle de Mésange (β = 0,018). Elle n'est
   plus divisée par deux dans toutes les variantes : l'asymétrie ne joue que sur les baisses de salaire nominal
   (C2-01, voir §1.2).
2. **Objectif 2 atteint en partie seulement.** Z neutralisé, −1 % d'actifs retire 65 k emplois en 20 ans (cœur :
   35 k) au lieu d'environ 310 k. Le salaire réel monte de 1,2 % (β·|g|, comme attendu) et les prix de 0,75 %. La part
   de l'écart u − u* résorbée en 20 ans passe de 13 % à 23 %. Le canal salaires-prix est désormais calibré comme dans
   Mésange, mais il ne suffit pas à ramener l'emploi vers son équilibre : il faut un canal de compétitivité de niveau
   (C3) ou une cible salariale en prix de VA (§5). Le crochet `dp` n'est pas utilisé : je n'ai trouvé aucune
   estimation française qui justifierait de renforcer les prix.
3. **Objectif 3 atteint.** La référence est plausible. R0 est quasiment inchangée. En R2 (chômage 9-10 % contre
   u* = 7 %), la pente pleine ralentit les salaires : salaire réel cumulé 2025-2046 +4,8 % (pC1 : +6,7 %), inflation
   −0,05 pt par an, dette 2046 +7 pts (205 contre 198).
4. **Part de Zdev expliquée** : 2 à 6 % pour les chocs standards (productivité, population active, dépense, demande
   mondiale), à 10 et 20 ans. Pour les chocs qui déplacent u* (cotisations, programmes), Zdev change beaucoup :
   cotisations −65 %, Mélenchon −24 %, Philippe +145 %. Mais c'est la **cible de Z** qui est corrigée, pas Z qui est
   remplacé par un canal explicite.
5. Non-régression : `non_regression.py comparer v40_lot0 p5` → écart relatif max 0,0 (384 séries).
   `tests/test_C2_travail.py` : 10 passés.

## 1. Équations

Notations de M8 : u en points, logs, Σ = σ_W·coin + smic_ws (`_deplacement_ws`), β = γ/λ_w (`beta_ws`).

### 1.1 Chômage structurel (crochet `decalage_ustar`)

    cœur :       u*_t = u_b,t + Σ_t / (β · ASYM)       (ASYM = 0,5, quel que soit le signe de Σ)
    travail_v1 : u*_t = u_b,t + Σ_t / β

### 1.2 Salaire (crochet `dlw`)

    cœur :       Δln w = … + γ · a(u₋₁ − u_b) · (u₋₁ − u_b) + λ_w [ln w − ln pc − ln prod − Σ]₋₁ + …
    travail_v1 : Δln w* = … + γ · (u₋₁ − u*_t)            + λ_w [ln w − ln pc − ln prod]₋₁ + …
                 Δln w = Δln w*            si Δln w* ≥ 0
                       = ASYM · Δln w*     si Δln w* < 0      (rigidité nominale à la baisse)

- **Identité.** γ(u − u*) = γ(u − u_b) − λ_w Σ. Sans asymétrie, les deux formes sont donc identiques au bit près
  (test `test_identite_sans_asymetrie`). Σ quitte le terme de rappel pour passer par u*, ce qui évite de le compter
  deux fois.
- **Pourquoi l'asymétrie est déplacée.** ASYM_SALAIRES [L] est justifiée dans le code par la « rigidité nominale à la
  baisse documentée en France ». Or cette rigidité porte sur les baisses de salaire **nominal**. Sur 1996-2024, le
  salaire moyen par tête marchand n'a baissé qu'en 2020 [D, M19.donnees]. Le cœur appliquait pourtant la demi-pente
  dès que u > u_b, même quand les salaires nominaux croissent de 2 à 3 % par an. Comme la référence R2 reste au-dessus
  de u* sur tout l'horizon, toutes les variantes avaient une pente salariale moitié de celle de Mésange (C2-01).
- **Cohérence de l'équilibre.** Avec une pente symétrique, l'équilibre de l'équation de salaire est u* = u_b + Σ/β,
  quel que soit le signe de Σ. 1.1 et 1.2 vont donc ensemble. Le seul « u* symétrique » sans 1.2 serait incohérent
  pour Σ > 0 (cas Mélenchon, Philippe) : voir §4.
- Paramètres : γ = E.PHILLIPS = −0,0025 et λ_w = −0,137 (W4, configuration p10+) ; β = 0,018 [L : Mésange 2017,
  Insee G2017/04, valeur déjà retenue dans le dépôt] ; ASYM = 0,5 [L, cœur] ; σ_W = 1 [L]. **Aucun nouveau
  coefficient.**

### 1.3 Prix

La tension du marché du travail passe aux prix par le coût salarial unitaire : équation des prix de VA du cœur
(transmission de court terme 0,72 [E], frontière de long terme θ_b [E/C]), puis prix de consommation. Le crochet `dp`
n'est pas utilisé. L'effet des tensions estimé dans le dépôt est nul (tucd = 0,002 ± 0,001, Z2) et κ = 0,10 reste
[L]. Augmenter κ ou la transmission pour se rapprocher de Mésange serait un calage sur le résultat, ce qui est
interdit.

## 2. Estimations sur données françaises

`c2_estimation.py` → `resultats/c2_estimation.md`. Données Insee via `m19_salaires.donnees()` (`m7_series`). Équation W4 avec
une pente de Phillips libre, MCO, erreurs HAC :

| Période | Chômage | γ (e.-t.) | λ_w (e.-t.) | β = γ/λ |
|---|---|---|---|---|
| 1997-2019 | u − tendance HP | +0,0060 (0,0044) | −0,186 (0,065) | −0,032 |
| 1997-2024 (sans 2020-21) | u − tendance HP | +0,0042 (0,0038) | −0,159 (0,054) | −0,026 |
| 1997-2024 (sans 2020-21) | u (niveau) | +0,0018 (0,0032) | −0,144 (0,068) | −0,013 |
| 1998-2019 | u (niveau) | +0,0039 (0,0040) | −0,202 (0,080) | −0,019 |

**γ n'est pas identifié** : signe opposé à la théorie et non significatif. C'est la courbe de Phillips plate bien
connue sur données annuelles agrégées. La cible mixte W5 (poids entre prix de VA et prix de consommation) n'est pas
identifiée non plus : tdc_1 = −0,17 (0,22). γ reste donc calibré sur β = 0,018 de Mésange [L] (C2-04). λ_w estimé est
cohérent avec la valeur du modèle (−0,137).

## 3. Chocs simples, Z actif et Z neutralisé (validation a)

`c2_chocs.py` → `resultats/c2_chocs.md|csv`. Écarts à la référence du même monde, R2 centrale, effort de la référence
imposé. Chocs de `c_commun.CHOCS` (dès 2027) plus cotisations employeurs −16 Md€ dès 2027 (traduction m25, p5),
normalisé pour 1 pt de PIB ex ante comme le banc. « Résorbé » = 1 − g_t / g_pic, avec g = (u − u*) − (u − u*)_réf.

### 3.1 Part de l'écart u − u* résorbée

| Choc | pC1 Z / 10 ans | pC1 Z / 20 | pC2 Z / 10 | pC2 Z / 20 | pC1 sans Z / 10 | pC1 sans Z / 20 | **pC2 sans Z / 10** | **pC2 sans Z / 20** |
|---|---|---|---|---|---|---|---|---|
| Population active −1 % | 52 % | 70 % | 56 % | 73 % | 11 % | 13 % | **17 %** | **23 %** |
| Productivité +1 % | 50 % | 58 % | 54 % | 61 % | 19 % | 16 % | **24 %** | **23 %** |
| Consommation publique +1 pt | 35 % | 61 % | 40 % | 65 % | 2 % | 6 % | **6 %** | **14 %** |
| Cotisations −1 pt | 67 % | 68 % | 82 % | 72 % | 38 % | 32 % | **59 %** | **47 %** |
| Demande mondiale +1 % | écart < 0,1 pt, ratio non significatif | | | | | | | |

Pour comparaison, Mésange résorbe environ 18 % par an pour une dépense publique (Z2).

### 3.2 Profils comparés à Mésange 2017 (horizons 1, 5, 10, 19 ans)

| Choc | Indicateur | Mésange [L] | pC1 (Z) | **pC2 (Z)** | pC2 sans Z |
|---|---|---|---|---|---|
| Population active −1 % | PIB % | −0,04 / −0,23 / — / −0,88 | 0,00 / −0,47 / −0,75 / −0,86 | **0,00 / −0,48 / −0,75 / −0,83** | 0,00 / −0,12 / −0,20 / −0,25 |
| Cotisations −1 pt PIB | PIB % | +0,20 / +0,97 / +1,29 / +1,73 | +0,71 / +2,34 / +2,65 / +2,67 | **+0,71 / +1,43 / +1,38 / +1,37** | +0,71 / +1,06 / +1,00 / +0,96 |
| | chômage pt | −0,35 / −1,32 / −1,33 / −1,51 | −0,19 / −1,39 / −2,04 / −2,06 | **−0,19 / −0,98 / −1,24 / −1,11** | −0,19 / −0,80 / −0,95 / −0,80 |
| | u* (LT) | −1,51 | −2,93 | **−1,46** | −1,46 |

Lecture :

- **Cotisations.** C'est le choc que C2 corrige directement. Le PIB de long terme était presque deux fois trop élevé
  (2,7 contre 1,7) parce que Z visait un u* deux fois trop bas. Il passe à 1,4, et le chômage à 10 ans à −1,24
  (Mésange −1,33).
- **Population active.** Avec Z, les profils pC1 et pC2 sont presque identiques et trop rapides à 5 ans (−0,48
  contre −0,23) : c'est Z qui ferme, pas le marché du travail. Sans Z, C2 double l'effet sur l'emploi mais reste loin
  du long terme de Mésange.
- **Effet sur la dette sans Z.** La pente pleine rend les variantes sans Z plus « inflationnistes ». Pour la dépense
  publique à 20 ans : prix +1,23 % contre +0,89 %, salaire réel +1,91 % contre +0,83 %. Les assiettes nominales
  montent et la dette baisse (pop. active : −13,6 contre −10,5 pts).

### 3.3 Décomposition et configuration « pZ0 + travail_v1 »

`c2_sensibilites.py` → `resultats/c2_sensibilites.md`. pZ0 + travail_v1 est construite dans le script : `pZ0` puis
`env.spec["mecanismes"] = ("travail_v1",)`, sans modifier m23. Valeurs 2046, sans Z :

| | Pop. active : emploi k / g / résorbé | Dépense : g / résorbé | Cotisations : u* / g / PIB |
|---|---|---|---|
| pC1 | −35 / −0,80 / 13 % | −1,35 / 6 % | −2,93 / 1,86 / 1,52 |
| u* symétrique seul | identique à pC1 | identique | −1,46 / 0,60 / 0,97 |
| + Phillips sur u − u*, asymétrie autour de u* | identique à pC1 | identique | −1,46 / 0,74 / 0,98 |
| travail_v1 complet (rigidité nominale) | −65 / −0,72 / 23 % | −1,21 / 14 % | −1,46 / 0,68 / 0,97 |
| pZ0 (p13) | −18 / −0,86 / 7 % | −1,35 / 6 % | −2,93 / 1,96 / 1,37 |
| pZ0 + travail_v1 | −43 / −0,79 / 15 % | −1,23 / 13 % | −1,46 / 0,78 / 0,82 |

Pour les chocs sans Σ, tout l'effet dynamique vient de la rigidité nominale : la pente pleine s'applique autour d'une
référence au-dessus de u*. Pour les chocs avec Σ, l'effet vient de u*.

## 4. Référence et programmes (validation b : `c1_comptable.py pC1 pC2`)

Sorties : `labo/fiches/C/resultats/c1_pC1_pC2.md|csv` (écrites par le script commun) ; journal
`resultats/c1_pC1_pC2.log` ; détail de la référence dans `resultats/c2_reference.md`.

**Référence (validation c).**

| | pC1 | pC2 |
|---|---|---|
| R0 2046 : chômage / inflation / salaire réel cumulé depuis 2025 | 7,40 / 1,75 / +8,7 % | 7,39 / 1,75 / +8,7 % |
| R2 2031 : chômage / inflation / salaire réel par an | 8,58 / 1,97 / +0,11 % | 8,57 / 1,91 / +0,02 % |
| R2 2046 : chômage / inflation / salaire réel cumulé / dette / Z % PIB | 10,22 / 1,74 / +6,7 % / 197,7 / 4,74 | 10,04 / 1,73 / +4,8 % / 204,9 / 4,62 |

Plausible : inflation de 1,7 à 1,9 %, salaires réels positifs à partir de 2032, chômage inchangé à 0,2 pt près.
L'écart vient de la R2, où le chômage est 3 pts au-dessus de u* : la pente pleine freine les salaires.

**Programmes, 2046** (2036 entre parenthèses) :

| | PIB % pC1 → pC2 | Emploi k | Chômage pt | Dette pt | Zdev % PIB |
|---|---|---|---|---|---|
| Mélenchon | −4,51 → −3,29 (−3,82 → −2,75) | −1 162 → −939 | +1,73 → +1,05 | **+13,1 → −5,1** (−3,9 → −10,6) | −7,59 → −5,78 |
| Le Pen | −3,19 → −3,19 | −1 066 → −1 075 | −0,77 → −0,75 | +16,8 → +16,7 | −0,43 → −0,44 |
| Philippe | +1,31 → +2,33 (+0,31 → +1,33) | −212 → +74 | +2,32 → +1,49 | +13,0 → +9,9 | +1,04 → +2,54 |

- **Mélenchon et Philippe.** Leurs mesures ont Σ > 0 (SMIC, coin). Leur u* passe de Σ/(0,5β) à Σ/β : il est divisé
  par deux. Ce n'est pas une erreur du cœur, qui était cohérent pour Σ > 0 avec sa demi-pente. C'est la conséquence
  de C2-01 : une fois la demi-pente réservée aux baisses nominales, l'équilibre est Σ/β.
- **Le signe de la dette de Mélenchon change** (+13 → −5). Comme dans Z1, ce résultat dépend d'une hypothèse sur la
  rigidité salariale. Il ne doit pas être publié sans la bande « rigidité sur l'écart / rigidité nominale »
  (ou ASYM 0,5 / 1).
- **Le Pen** : inchangé (pas de Σ).

## 5. Ce que C2 n'explique pas, et pourquoi

Sans Z, la boucle salaires-prix atteint son niveau d'équilibre : salaire réel ≈ β·|g|. Mais elle ne ramène pas u
vers u*, pour deux raisons :

1. **Cible salariale en prix de consommation et prix d'importation exogènes.** Un écart g persistant ne coûte qu'un
   niveau fini de prix relatifs pva/pm, pas une dérive cumulative. Un retour intégral, du type Z, demanderait une
   cible salariale (partiellement) en prix de VA. W5 n'est pas identifiée (§2), donc je ne l'impose pas.
2. **Frontière des prix θ_b < 1.** Une partie de la hausse du coût salarial ne passe pas aux prix, et la part des
   salaires monte. L'emploi ne baisse alors que par la substitution, avec σ = 0,45 [E] à la vitesse 0,195 : environ
   −0,3 % pour +0,7 % de coût réel. Les exportations et importations réagissent peu (élasticités −0,59 / 0,16, Z2).

Le canal de compétitivité (C3) multiplie l'effet des prix plus élevés que produit désormais C2. La revue croisée
(pC5) doit donc mesurer l'interaction C2 × C3. Ne réduire ρ qu'après cela (règle Z2 §4).

## 6. Limites et incertitudes

- γ n'est pas estimable sur données françaises (§2). Toute la dynamique salariale repose sur β de Mésange [L] et sur
  λ_w [E, e.-t. 0,05].
- L'amortissement × 0,5 des baisses nominales est une forme réduite [H]. La littérature (rigidité nominale à la
  baisse, faible fréquence des baisses de salaire de base) justifie qu'il porte sur le nominal, mais l'ampleur n'est
  pas estimée ici.
- **Mélenchon et Philippe sont sensibles à l'interprétation de l'asymétrie** (u* × 2). C'est l'incertitude majeure
  introduite ou révélée par C2.
- Les profils de Mésange sont repris de `labo/banc/rapports/refonte_v2.md` et Z2 : je ne les ai pas revérifiés dans
  la publication [NV]. Les chocs de c_commun commencent en 2027, ceux du banc en 2028.
- **pC2 réutilise le calage de la référence de pC1** : `mecanismes` est hors clé du cache (`SPEC_DEFAUTS_V2`) et le
  code de m41 n'entre pas dans l'empreinte (C2-05). La trajectoire de référence est resimulée avec travail_v1, mais
  Z de référence n'est pas recalé. Toute modification future de m41 doit être suivie d'une resimulation complète,
  car le cache ne la détecte pas.
- `c2_chocs.md` : le salaire réel, le solde extérieur et la dette du choc de cotisations ne sont pas normalisés
  (PIB, chômage, emploi, prix, u*, g et Zdev le sont).

## 7. Tests

- `tests/test_C2_travail.py` (10 passés, environ 66 s) :
  - enregistrement du mécanisme ;
  - u* symétrique (même ampleur pour Σ de signe opposé) ;
  - **identité algébrique sans asymétrie** pour 4 valeurs de u ;
  - rigidité nominale (amortissement des seules baisses) ;
  - mécanisme neutre ;
  - **identité d'intégration** : PARAMS_NEUTRES reproduit pC1 au bit près, référence et choc ;
  - signes et ordre de grandeur du choc d'actifs sans Z (salaire réel ≈ β|g|).
- `non_regression.py comparer v40_lot0 p5` : écart 0,0.
- `pytest tests/test_lot0.py tests/test_non_regression_programmes.py tests/test_Z1_fermeture.py` : 16 passés
  (`resultats/pytest_lot0.log`).

## 8. Fichiers

Modifiés :
- `src/m41_travail.py` (squelette → mécanisme travail_v1 : `PARAMS`, `PARAMS_NEUTRES`, crochets `decalage_ustar`, `dlw`).

Créés :
- `labo/fiches/C2/RAPPORT.md`, `c2_commun.py`, `c2_diag.py`, `c2_chocs.py`, `c2_sensibilites.py`,
  `c2_reference.py`, `c2_estimation.py`, `registre_C2.yaml` (entrées C2-01 à C2-05, à reporter dans `labo/propositions/`).
- `labo/fiches/C2/resultats/` : `traduction_cotisations.pkl`, `c2_chocs.md|csv|log`,
  `c2_sensibilites.md|csv|log`, `c2_reference.md|csv`, `c2_estimation.md`, `c1_pC1_pC2.log`, `non_regression.log`, `pytest_lot0.log`.
- `tests/test_C2_travail.py`.
- Écrits par le script commun c1_comptable (hors dossier C2) : `labo/fiches/C/resultats/c1_pC1_pC2.md|csv`.

- Estimations du §2 : `labo/fiches/C2/c2_estimation.py` → `resultats/c2_estimation.md`.
