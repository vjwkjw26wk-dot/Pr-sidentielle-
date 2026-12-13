# Phase 2 — Investigation complémentaire avant arbitrages C1-C4 (13 déc. 2026)

Aucune équation, aucun paramètre ni résultat publié modifié. Scripts : `a202_investigation.py` (simulations : pG2,
pG2_b, pG2_zf ; Z endogène / figé ; goulots), `a203_ustar.py` (u*), `a204_analyse.py` (analyse). Résultats :
`resultats/a204_*.csv`, `a203_ustar.csv`. Contrôles : référence identique après chaque bloc « figé » (assertion),
configuration par `env.spec` (AUD-10), configurations existantes uniquement (pG2, pG2_b, pG2_zf).

## 1. Z : formule, demi-vie, sens de « Z figé », effet sur la dette

**Formule exécutée** (`m8_modele.py` l. 1105-1122, fermeture en écart à la référence) :
g_{t−1} = (u − u*)_{t−1}^{var} − (u − u*)_{t−1}^{réf} + φ · 100 · ΔN_pub,{t−1} / PA_{t−1} (φ = 0,25 : la part de
l'emploi public créé qui n'est pas « à refermer ») ; Zdev_t = Zdev_{t−1} + ρ · OKUN/100 · g_{t−1} ;
Z_t = Z_t^{réf} + Zdev_t × (Σ VA + Σ impôts sur produits de base), avec ρ = 0,20, OKUN = 1,5. C'est un correcteur
**intégral** sur l'écart de chômage de l'année précédente.
Vérification (`a204_mecanique_Z.csv`) : choc de productivité, ΔZ observé 0,129 contre ρ·OKUN·g = 0,135 point de PIB
(écart dû à l'unité de Z et à φ) ; choc de dépense publique, 0,115 contre 0,199 : la différence est le terme φ.

**Demi-vie.** Le correcteur pur (gain unitaire, sans délai) donnerait ln 2 / −ln(1 − ρ) = 3,1 ans. Dans le modèle,
la part de l'écart refermée (1 − écart avec Z / écart sans Z) atteint 50 % en **≈ 6 ans** pour un choc d'offre
(productivité : 42 % en 2032, 68 % en 2034) et en **≈ 9 ans** pour un choc de dépense publique (52 % en 2036). Écart
au calcul pur : multiplicateur inférieur à 1 (importations, impôts), délais de l'emploi, et φ pour les chocs publics.
**Correction** : la demi-vie « ≈ 5 ans » annoncée pour ρ = 0,20 (D5, choc différent) doit être lue « 6 ans (choc
d'offre) à 9 ans (dépense publique) ».

**« Z figé »** = Zdev = 0 : la demande de fermeture des variantes est **celle de la référence**, pas zéro. La référence
elle-même s'appuie sur Z = +1,7 % du PIB en 2036 et +4,1 % en 2046 (demande sans agent qui soutient la croissance de
la référence, imputée à la consommation des ménages) — constat nouveau (AUD-12).

**Effet de Z sur la dette** (endogène − figé, décomposition exacte, résidu nul ; `a204_decomposition_dette_Z.csv`) :

| 2046, points de PIB | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| Effet total de Z | +73,1 | +14,6 | −25,2 |
| Recettes induites (PIB nominal) | +53,2 | +8,5 | −16,0 |
| Taux de prélèvement (dont TVA sur Z) | +6,8 | +1,3 | −2,1 |
| Allocations chômage | +6,4 | +1,2 | −2,0 |
| Indexation (prix) | −16,6 | −1,8 | +4,3 |
| Dépenses directes | −8,6 | −1,6 | +2,8 |
| Intérêts (stock + taux) | +20,2 | +2,4 | −6,3 |
| Dénominateur (PIB nominal) | +11,7 | +4,6 | −5,9 |

Z agit d'abord par le PIB nominal (recettes et dénominateur), puis par la boule de neige des intérêts.

## 2. Canal comptable de Z (`a204_canal_comptable.csv`)

| Représentation | Agents | Assiettes fiscales | Importations | Capital |
|---|---|---|---|---|
| a) Consommation taxée (pG2) | ménages (épargne en contrepartie) | TVA sur 100 % de Z | contenu en importations d'un panier **60 % consommation / 40 % FBCF** (vecteur de demande codé en dur, voir AUD-11) | aucun |
| b) 60/40 sans capital (pG2_zf) | ménages 60 %, sociétés 40 % (FBCF financée par leur capacité de financement) | TVA sur 60 % | même panier 60/40 | **aucun** : la FBCF de fermeture ne crée pas de capital (`fermeture_capital` faux) : ce n'est pas un investissement au sens économique, seulement une dépense de biens d'équipement |
| c) Sans incidence fiscale directe (ex post) | comme a) | aucune TVA sur Z | comme a) | aucun |

c) est calculé ex post au premier ordre (TVA apparente sur la consommation × ΔZ, cumulée au taux apparent de la
dette ; sans rétroaction macroéconomique). Dette 2046, écart à la référence :

| | a) actuel | b) 60/40 | c) sans fiscalité |
|---|---|---|---|
| Mélenchon | +22,2 | +15,9 | +6,3 |
| Le Pen | +22,3 | +21,2 | +19,3 |
| Philippe | −9,8 | −7,8 | −4,7 |

La TVA sur la demande fantôme explique ≈ 16 points de l'écart de Mélenchon ; a) et b) ne diffèrent que par cette
fiscalité (une fois neutralisée : +6,3 et +6,4). **Justification des clés** : 60/40 est une convention historique de
M8 (vecteur de demande), sans estimation ; la part de la consommation des ménages dans la demande privée intérieure
est d'environ 75 % (comptes nationaux) ; une clé fondée sur les canaux de rappel supposés dépendrait du canal (taux
→ investissement ; richesse → consommation ; compétitivité → exportations nettes) : aucune n'est établie.
**AUD-11 (anomalie avérée)** : dans pG2, le vecteur de demande réelle répartit Z à 60/40 (l. 1378, codé en dur) alors
que les comptes et l'assiette de TVA le traitent à 100 % en consommation (`fermeture_part_investissement` = 0) :
incohérence entre le côté réel et le côté comptable.

## 3. u* : chaîne de calcul (`a203_ustar.csv`)

u*_t = u_base,t + Δ_WS,t ; u_base = chômage structurel exogène + effets directs de la traduction (composition du
SMIC, assurance chômage) ; Δ_WS = (Σ·Δcoin + SMIC_ws) / β, Σ = 1, β = γ/λ = 0,0183 (pente de Phillips γ = 0,0025
divisée par la vitesse de rappel λ de l'équation de salaire). Le mécanisme `travail_v1` impose la forme **symétrique**
(Σ/β, sans le facteur d'asymétrie 0,5 du cœur, qui donnerait le double) — vérifié : sans lui, la reconstruction donne
3,43 et 2,12 points au lieu des valeurs simulées.

| Écart permanent (points) | Mélenchon | Philippe |
|---|---|---|
| Δcoin (log) | 0,0097 (prélèvements sur le travail de la traduction) | 0,0220 (cotisations employeurs +25 Md€) |
| SMIC_ws (log, part permanente de la cible) | 0,0119 (SMIC +15 % ; 8 % de la masse) | 0 |
| Δ_WS = (0,0217 ; 0,0220) / 0,0183 | +1,186 | +1,202 |
| SMIC, effet de composition (coût relatif, élasticité 0,6) | +1,012 | — |
| Assurance chômage +7,5 % (0,063 × 0,75) | +0,047 | — |
| RSA −30 % des effectifs (reprises d'emploi) | — | −0,279 |
| **u* reconstruit / simulé** | **2,245 / 2,244** | **0,923 / 0,922** |

β = 0,044 : Δ_WS = 0,49 (Mélenchon) et 0,50 (Philippe) ⇒ u* +1,55 et +0,22. **pG2_b ne change pas β dans la
dynamique des salaires** : il multiplie par 0,41 (= 0,018/0,044) les déplacements de long terme (coin, SMIC_ws), pas
l'effet de composition du SMIC ni la pente de court terme : c'est une approximation du long terme seulement.
Le SMIC agit par deux canaux (composition +1,01 ; cible WS +0,65) : leur recouvrement n'est pas démontré mais doit
être examiné (incertitude, AUD-13).
**Pondération 50/50 de l'émulateur** : elle n'intervient que dans les distributions de l'émulateur (`l5_emulateur_v3`) ;
tous les résultats centraux publiés utilisent β = 0,018 (pG2).

## 4. Matrice de robustesse (`a204_robustesse.csv`, 2046)

| Hypothèse | Dette réf. | Écarts M / LP / P (points) | Niveaux M / LP / P (% PIB) | Classement dette (du plus haut) | Classement PIB |
|---|---|---|---|---|---|
| pG2, Z endogène | 203 | +22 / +22 / −10 | 225 / 225 / 193 | LP ≈ M > P | P > M > LP |
| pG2, Z figé | 203 | −51 / +8 / +15 | 152 / 210 / 218 | P > LP > M | P > M > LP |
| β 0,044, Z endogène | 203 | +10 / +22 / −21 | 213 / 225 / 182 | LP > M > P | P > M > LP |
| β 0,044, Z figé | 203 | −50 / +8 / +17 | 153 / 210 / 220 | P > LP > M | P > M > LP |
| Z 60/40, Z endogène | 206 | +16 / +21 / −8 | 222 / 227 / 198 | LP > M > P | P > M > LP |

Robustes : **PIB 2046** (Philippe > Mélenchon > Le Pen, partout) ; **Le Pen : dette en hausse** partout (+8 à +22) ;
**niveaux absolus > 150 % du PIB** partout (référence R2). Dépendent de Z : **le signe et le rang de la dette de
Mélenchon et de Philippe** — avec Z figé, Mélenchon a la dette la plus basse et Philippe la plus haute. **Correction** :
l'affirmation « Philippe est le plus favorable à la dette dans toutes les hypothèses testées » (rapport v2, planches
v3) est fausse hors du domaine de l'émulateur (qui ne contient pas Z figé) ; elle est conditionnelle à la fermeture.

## 5. Capacités (`a204_capacites.csv`)

Goulots → importations (μ = 0,5 ; 1,0) et pente des prix ×2 (κ = 0,20), référence et variantes avec le même réglage.
Effets sur les écarts 2046 : PIB ≤ 0,3 %, dette ≤ 1,3 point (Mélenchon −1,1 avec μ = 1 ; Philippe +1,2), prix ≤ 0,3 %.
L'absence de goulots n'est pas une source de biais importante pour la comparaison. La référence change de −1,7 point
de dette (non recalée : lecture en écarts seulement).

## Synthèse

- **Arbitrages qui peuvent être rendus** : C4 (capacités : statu quo, effets faibles) ; C3 à court terme (publier β
  Mésange et β 0,044, en sachant que pG2_b n'approxime que le long terme) ; C2 dans son principe (la fiscalité de Z
  pèse jusqu'à 16 points : il faut décider si une demande sans agent porte une assiette fiscale).
- **Insuffisamment documentés** : C1 (aucune donnée ne dit par quel canal réel l'économie revient vers u*, ni à quelle
  vitesse pour des chocs de demande publique) ; clé de répartition de Z (aucune estimation) ; recouvrement des deux
  canaux du SMIC (AUD-13) ; β et Σ (réestimation nécessaire).
- **Incohérences à résoudre** : AUD-11 (vecteur de demande 60/40 codé en dur contre comptes à 100 % consommation) ;
  AUD-12 (la référence repose sur +4,1 % du PIB de demande de fermeture en 2046) ; demi-vie annoncée à corriger ;
  affirmation de robustesse de la dette de Philippe à corriger dans le rapport v2 et les planches v3.
