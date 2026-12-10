# Chantier Z1 — fermeture résiduelle Z : diagnostic et scénarios de fermeture (10 décembre 2026)

Configuration : `G.Environnement.charger("p13", "part_constante")`, régime `G.regime_central("R2", "centrale")`, effort
budgétaire de la référence imposé aux variantes, écarts à la référence du même monde. Programmes : traductions v4.0
(`v802_sensibilites.traductions`, cache `traductions_p5.pkl`), comme `l109_scenarios_prime.py`. Chocs simples (à partir
de 2027) : productivité par tête +1 % en niveau (définition de `a6`), population active −1 % (composante « autres » de
M30), consommation publique +1 pt de PIB de base en volume. Toutes les valeurs sont des sorties de simulation du modèle
[NV] ; les paramètres cités portent l'étiquette du registre du dépôt.

Décision de Jean respectée : **p13 n'est pas modifié** ; Z n'est attribué à aucun secteur ; les configurations de ce
chantier sont des diagnostics expérimentaux.

## 0. Rappel : ce qu'est Zdev

`src/m8_modele.py` (fermeture en écart à la référence, p5 à p13) :

    Zdev_t = Zdev_{t−1} + ρ · OKUN/100 · g_{t−1},     g = (u − u*) − (u − u*)_réf,     ρ = 0,10 [C], OKUN = 1,5 [L]
    u − u* = 100 (N* − N)/PA,   N* = PA (1 − u*/100),   u* = u_base + (σ_W·coin + smic_ws)/(β·ASYM)
    β = γ/λ = 0,0183 [C/L, Mésange 2017], ASYM_SALAIRES = 0,5 [L], σ_W = 1 [L]

Zdev est un terme intégral sans saturation, servi à la production (60 % consommation, 40 % investissement) sans
contrepartie dans les comptes d'agents. ρ a été calibré pour reproduire la variante « population active » de Mésange
(PIB −0,88 % à long terme, `labo/fiches/MAC/calibrage_rho.md`) : **Z contient donc par construction la cible d'offre de
long terme de Mésange.**

## 1. Options et configurations créées (désactivées par défaut)

| Élément | Valeur par défaut | Effet | Étiquette |
|---|---|---|---|
| `M8.SPEC["fermeture_variantes"]` | `"z"` (inchangé) | `"aucune"` : Zdev = 0 (Z gelé à la référence) ; `"bornee"` : état intégral borné (anti-emballement) | [H] |
| `M8.SPEC["fermeture_borne"]` | `None` | borne de \|Zdev\| en % du PIB en volume de t − 1 | [H] |
| `pZ0` | — | p13 + `fermeture_variantes = "aucune"` | expérimental |
| `pZb05`, `pZb1` | — | p13 + Zdev borné à 0,5 % / 1 % du PIB | expérimental |
| `pZr05` | — | p13 + ρ = 0,05 | expérimental |

Les deux clés sont dans `SPEC_DEFAUTS_V2` (hors clé du cache) : les pZ* partagent la référence calibrée de p13 (test
`test_reference_identique`). Non-régression : `non_regression.py comparer v40_lot0 p5` → écart 0,0 ; `test_lot0.py`
+ `test_non_regression_programmes.py` : 7 passés ; `tests/test_Z1_fermeture.py` : 9 passés (défauts, référence
identique, Zdev nul en pZ0, signe du choc de productivité, borne respectée et atteinte, ordre ρ, **identité : une borne
non atteinte reproduit p13 au bit près**, reconstruction de u*).

## 2. Diagnostic de Z dans p13 (mission 1)

### 2.1 Origine de l'écart u − u*

Décomposition exacte (milliers, points ; tableaux complets 2031/2036/2046 dans `resultats/z1_tableaux.md` § 1).
Δu = 100 (N_réf − N)/PA (emploi) + 100 N_réf (1/PA_réf − 1/PA) (offre de travail).

| 2046, p13 | ΔPA | ΔN* dû à PA | ΔN* dû à u* | Δu* | dont u_base | coin | SMIC | ΔN | Δu | dont PA | dont N | Δ(u − u*) | Zdev % PIB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mélenchon | −659 | −613 | −1 133 | +3,43 | +1,06 | +1,06 | +1,31 | −1 078 | +1,46 | −1,80 | +3,26 | −1,97 | −7,61 |
| Le Pen | −1 463 | −1 361 | +34 | −0,11 | −0,11 | 0 | 0 | −1 073 | −0,77 | −4,10 | +3,33 | −0,66 | −0,41 |
| Philippe | +653 | +607 | −730 | +2,12 | −0,28 | +2,40 | 0 | −213 | +2,34 | +1,72 | +0,62 | +0,21 | +1,05 |
| Productivité +1 % | 0 | 0 | 0 | 0 | 0 | 0 | 0 | −64 | +0,19 | 0 | +0,19 | +0,19 | +0,69 |
| Pop. active −1 % | −337 | −313 | 0 | 0 | 0 | 0 | 0 | −225 | −0,24 | −0,91 | +0,67 | −0,24 | −1,11 |
| Dépense +1 pt | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +121 | −0,36 | 0 | −0,36 | −0,36 | −1,95 |

Même décomposition **sans Z (pZ0)**, 2046 : Mélenchon ΔN = −37 k, Δu = −1,69 (dont PA −1,80), Δ(u − u*) = −5,12 ;
pop. active −1 % : ΔN = −83 k, Δ(u − u*) = −0,66 ; productivité : ΔN = −150 k, +0,45 ; dépense : ΔN = +424 k, −1,26.

Lecture :
- **Mélenchon** : l'écart qui alimente Z est aux deux tiers un déplacement de u* (+3,43 pts : SMIC +1,31, coin
  +1,06, composition des migrations dans u_base +1,06) et pour un tiers la baisse de la population active (retraite à
  62 ans, −659 k) que l'emploi ne suit pas. Sans Z, l'emploi est inchangé (−37 k) : rien dans le modèle ne transmet la
  baisse de l'offre de travail ni la hausse de u* à l'emploi effectif. C'est Z qui retire 1 041 k emplois.
- **Philippe** : u* +2,12 pts vient de l'entrée `coin_socio_fiscal` de la traduction (2,2 %, « coin_socio_fiscal_cotisations »)
  et le chômage effectif suit presque (+2,74 sans Z) : Z est petit et positif.
- **Le Pen** : la traduction migratoire (M29) retire directement emplois et actifs ; u* ne bouge pas ; Z marginal.
- **Chocs simples** : u* inchangé ; Z naît de l'écart entre l'offre de travail (PA, productivité) et un emploi déterminé
  par la demande.
- Le déplacement de u* est **doublé par le facteur d'asymétrie** : 1 % de coin → Σ/(β·ASYM) = 0,01/(0,0183 × 0,5) =
  1,09 pt (Mésange, β = 0,018 sans asymétrie : 0,56 pt). Proposé au registre (L2-03b).

### 2.2 Résultat imputable à Z : p13 − pZ0

| 2046 | Zdev % PIB | PIB % p13 / pZ0 / **Z** | Emploi k p13 / pZ0 / **Z** | Chômage pt **Z** | Prix % **Z** | Solde ext. pt **Z** | Dette pt p13 / pZ0 / **Z** |
|---|---|---|---|---|---|---|---|
| Mélenchon | −7,61 | −4,19 / −0,25 / **−3,94** | −1 078 / −37 / **−1 041** | +3,15 | −1,65 | +2,86 | +10,8 / −39,3 / **+50,1** |
| Le Pen | −0,41 | −3,22 / −2,97 / **−0,25** | −1 073 / −1 030 / **−43** | +0,13 | +0,02 | +0,25 | +17,0 / +17,1 / **−0,1** |
| Philippe | +1,05 | +1,33 / +0,80 / **+0,53** | −213 / −353 / **+140** | −0,41 | +0,16 | −0,41 | +13,3 / +18,4 / **−5,1** |
| Productivité +1 % | +0,69 | +0,58 / +0,26 / **+0,32** | −64 / −150 / **+86** | −0,25 | +0,12 | −0,25 | +1,1 / +5,1 / **−4,0** |
| Pop. active −1 % | −1,11 | −0,91 / −0,39 / **−0,52** | −225 / −83 / **−141** | +0,42 | −0,21 | +0,40 | +0,4 / −6,6 / **+7,0** |
| Dépense +1 pt | −1,95 | −0,21 / +0,92 / **−1,13** | +121 / +424 / **−303** | +0,90 | −0,41 | +0,85 | +13,5 / −0,6 / **+14,1** |

2031 et 2036 : `resultats/z1_tableaux.md` § 2 (Mélenchon : dette imputable à Z +4,0 en 2031, +15,6 en 2036).
Z porte plus de la moitié du gain de PIB d'un choc de productivité, 57 % de l'effet de long terme d'un choc de
population active, 94 % de l'effet sur le PIB de Mélenchon, et la totalité du signe de son effet sur la dette.

## 3. Mélenchon : pourquoi la dette 2046 passe de +10,8 (p10) à −9,6 (p12) (mission 2)

Décomposition comptable exacte (`z1_dette.py`, contrôle : somme − total = 0,00) :
d_a − d_b = (D_a − D_b)/Y_a + D_b (1/Y_a − 1/Y_b), D_a − D_b = Σ_{2027-2046} (Δdépenses − Δrecettes).
Points de PIB 2046 ; recettes : signe − = davantage de recettes.

| Poste (cumul 2027-2046) | p10 | p12 | **p12 − p10** |
|---|---|---|---|
| TVA et impôts sur les produits | −10,87 | −15,65 | **−4,78** |
| Impôts courants des ménages (IR, CSG…) | −14,92 | −18,60 | **−3,68** |
| IS | −2,86 | −3,85 | **−0,99** |
| Cotisations | −12,73 | −17,71 | **−4,97** |
| Autres recettes (∝ PIB nominal) | −4,85 | −7,37 | **−2,51** |
| Recettes nouvelles du programme (calage) | −20,49 | −20,45 | +0,04 |
| Rémunérations publiques | +32,03 | +34,50 | +2,48 |
| Consommation publique hors rémunérations | +14,51 | +15,55 | +1,04 |
| Prestations (pensions, ARE…) | +22,75 | +20,20 | −2,55 |
| Intérêts | −0,19 | −4,95 | **−4,76** |
| Autres dépenses (∝ PIB nominal) | +14,56 | +19,23 | +4,66 |
| Dénominateur : volume du PIB | +8,90 | +9,01 | +0,11 |
| Dénominateur : prix du PIB | −15,04 | −19,54 | **−4,51** |
| **Total** | **+10,78** | **−9,64** | **−20,43** |

Grandeurs 2046 (p10 / p12) : PIB volume −4,13 / −4,23 ; **PIB nominal +2,85 / +4,95** ; prix à la consommation
+3,05 / +4,10 ; consommation nominale des ménages +2,34 / +2,38 ; **emploi −1 088 k / −747 k** ; salaire nominal
+5,96 / +6,66 ; importations −3,3 % / −11,0 % ; Zdev −7,56 / −10,11 % du PIB ; chômage +1,49 / +0,46 (u* +3,43 dans les
deux) ; OAT −0,09 / −0,41 pt.

Explication (comptable) : l'écart de −20,4 pts se partage en recettes plus élevées (−16,9), intérêts plus faibles
(−4,8, dont l'OAT via la prime souveraine) et dénominateur plus grand par les prix (−4,5) ; rémunérations, consommation
et autres dépenses publiques pèsent +8,2 (indexées sur le nominal) et les prestations −2,6 (moins de chômeurs). **Ce n'est pas un effet de la TVA
sur la consommation** : la consommation nominale des ménages est identique dans les deux configurations (+2,34 / +2,38) ;
l'écart de TVA vient de la part de D2 indexée sur le PIB nominal (59 %). La cause est **un niveau nominal et un emploi
plus élevés en p12** : la demande retirée tombe sur les exportations, dont le contenu en importations est élevé
(importations −11 % contre −3,3 %), si bien qu'une unité de Zdev réduit moins la production et l'emploi intérieurs ;
le terme intégral accumule davantage (−10,1 contre −7,6 % du PIB) mais ferme moins l'écart de chômage (u − u* −2,97
contre −1,97 en 2046) ; le marché du travail reste plus tendu (+340 k emplois), salaires et prix sont plus élevés, et
toutes les assiettes nominales avec eux. L'explication de L2-03 (« la demande retirée frappe la consommation taxée »)
est à corriger.

## 4. Scénarios de fermeture (mission 3)

Tableaux complets (2031/2036/2046, 6 chocs × 5 fermetures) : `resultats/z1_tableaux.md` § 3. Synthèse 2046 :

| 2046 | Fermeture | PIB % | Emploi k | u − u* pt | Prix % | Solde ext. pt | Dette pt | Zdev % |
|---|---|---|---|---|---|---|---|---|
| Mélenchon | p13 (Z) | −4,19 | −1 078 | −1,97 | +3,10 | +3,86 | +10,8 | −7,61 |
| | sans Z | −0,25 | −37 | −5,12 | +4,75 | +1,00 | −39,3 | 0 |
| | \|Z\| ≤ 0,5 % | −0,52 | −114 | −4,88 | +4,56 | +1,16 | −33,7 | −0,50 |
| | \|Z\| ≤ 1 % | −0,80 | −192 | −4,65 | +4,38 | +1,32 | −28,4 | −0,99 |
| | ρ / 2 | −2,88 | −711 | −3,08 | +3,77 | +2,90 | −9,7 | −4,73 |
| Le Pen | p13 / sans Z / ρ/2 | −3,22 / −2,97 / −3,09 | −1 073 / −1 030 / −1 049 | −0,66 / −0,80 / −0,74 | −0,57 / −0,58 / −0,57 | +0,36 / +0,12 / +0,24 | +17,0 / +17,1 / +16,9 | −0,41 / 0 / −0,19 |
| Philippe | p13 | +1,33 | −213 | +0,21 | −0,04 | −0,55 | +13,3 | +1,05 |
| | sans Z | +0,80 | −353 | +0,62 | −0,20 | −0,13 | +18,4 | 0 |
| | \|Z\| ≤ 0,5 % / 1 % | +1,05 / +1,31 | −279 / −216 | +0,40 / +0,22 | −0,09 / −0,03 | −0,31 / −0,52 | +15,1 / +13,4 | +0,50 / +1,01 |
| | ρ / 2 | +1,12 | −271 | +0,38 | −0,11 | −0,39 | +15,5 | +0,61 |
| Productivité +1 % | p13 / sans Z / ≤0,5 % / ρ/2 | +0,58 / +0,26 / +0,48 / +0,46 | −64 / −150 / −86 / −98 | +0,19 / +0,45 / +0,25 / +0,29 | −0,26 / −0,38 / −0,27 / −0,31 | −0,64 / −0,39 / −0,55 / −0,55 | +1,1 / +5,1 / +1,6 / +2,8 | +0,69 / 0 / +0,50 / +0,42 |
| Pop. active −1 % | p13 / sans Z / ≤0,5 % / ρ/2 | −0,91 / −0,39 / −0,61 / −0,72 | −225 / −83 / −149 / −172 | −0,24 / −0,66 / −0,46 / −0,40 | +0,26 / +0,48 / +0,35 / +0,35 | +0,93 / +0,54 / +0,69 / +0,80 | +0,4 / −6,6 / −2,3 / −2,5 | −1,11 / 0 / −0,50 / −0,69 |
| Dépense +1 pt | p13 / sans Z / ≤0,5 % / ≤1 % / ρ/2 | −0,21 / +0,92 / +0,63 / +0,35 / +0,20 | +121 / +424 / +341 / +258 / +237 | −0,36 / −1,26 / −1,01 / −0,77 / −0,70 | +0,46 / +0,87 / +0,72 / +0,59 / +0,64 | +1,20 / +0,35 / +0,54 / +0,74 / +0,90 | +13,5 / −0,6 / +4,8 / +9,0 / +7,5 | −1,95 / 0 / −0,50 / −1,00 / −1,24 |

(Pour Le Pen, la borne n'est jamais atteinte : pZb05 = pZb1 = p13. Pour la productivité, \|Z\| ≤ 1 % = p13.)

**Plausibilité** (pentes 2041-2046 et résorption de u − u*, `z1_tableaux.md` § 4) :
- **Le chômage ne diverge dans aucun scénario** (pentes de u − u* ≤ 0,13 pt/an en valeur absolue). Mais **sans Z
  l'écart ne se résorbe pas** : résorption en 2046 de 4 % (Mélenchon), 6 % (dépense), 10 % (productivité), 27 %
  (Philippe), 29 % (population active). Le modèle sans Z est un modèle de demande à hystérésis complète.
- **Les prix ne divergent pas** (pentes ≤ 0,1 %/an) : u* est un équilibre de niveau (WS), pas une NAIRU accélérationniste ;
  un écart u < u* durable relève le niveau des salaires et des prix (+4,75 % pour Mélenchon sans Z) sans inflation
  croissante.
- **Le solde extérieur** : avec Z hors comptes, la demande retirée réduit les importations sans contrepartie et crée un
  excédent (Mélenchon +3,9 pts de PIB, population active −1 % : +0,9) qui n'a pas de lecture économique ; sans Z il
  reste modéré (+1,0 / +0,5).
- **La dette diverge avec Z pour la dépense publique** (+1,3 pt/an en fin de période, +13,5 en 2046 pour 1 pt de
  dépense) : la fermeture vise le chômage total, emplois publics compris, et évince plus de 100 % du choc (Zdev −1,95 %
  pour un choc de 1 %). Sans Z, un multiplicateur de 0,9 % persistant 20 ans ramène la dette à −0,6 : invraisemblable
  dans l'autre sens. Proposé au registre (L2-03c).
- **Mélenchon : le signe de l'effet sur la dette dépend entièrement de la fermeture** : +10,8 (ρ), −9,7 (ρ/2),
  −28,4 (≤ 1 %), −33,7 (≤ 0,5 %), −39,3 (sans Z) ; p12 : −9,6. Aucun de ces nombres n'est robuste ; la largeur de la
  fourchette (50 pts) est la mesure de l'incertitude de fermeture.
- Les bornes (0,5 et 1 %) se comportent comme « sans Z » pour Mélenchon (la borne est atteinte dès 2028 à 0,5 %, 2029 à 1 %) et
  coupent la moitié de Z pour les chocs simples ; elles évitent l'emballement mais laissent des écarts u − u* de 4,7 à
  4,9 pts pour Mélenchon.

## 5. Que remplace Z ? (mission 4)

Sensibilités sur des paramètres **existants** (aucune modification de p13 ; `z1_sensibilites.py`), p13 et pZ0, 2046.
« Part remplacée » = 1 − Zdev(sensibilité)/Zdev(central). Tableau complet : `z1_tableaux.md` § 5.

| Canal (paramètre, fourchette) | Productivité +1 % | Pop. active −1 % | Dépense +1 pt | Mélenchon | Remarque |
|---|---|---|---|---|---|
| Compétitivité-prix, Mésange (X −0,73, M 0,35 au lieu de −0,59 / 0,16) [L] | 11 % | 6 % | 7 % | 13 % | |
| Compétitivité-prix, haute (X −1,0, M 0,8) [L/H] | 33 % | 17 % | 22 % | 35 % | canal dominant |
| Pente salariale × 2 (γ : β 0,018 → 0,037) [H] | 4 % | 4 % | 5 % | 25 % | Mélenchon : par u* (3,43 → 2,24), pas par la dynamique |
| Sans rigidité à la baisse (ASYM 0,5 → 1) [L] | 4 % | 4 % | 5 % | 23 % | idem (u* divisé par 2 pour Σ) |
| Pente des prix κ × 2 (0,10 → 0,20) [L] | −3 % | −2 % | −4 % | −3 % | aucun rappel (renforce l'écart) |
| Taux réel sur la consommation (PSI_TAUX 0,2 → 0,4) [L] | 0 % | 0 % | 0 % | 0 % | la BCE ne réagit pas à un choc français isolé |
| Effets de richesse / encaisses réelles | — | — | — | — | absents du modèle : non testables |
| **Combinaison** (salaires × 2, ASYM 1, κ × 2, commerce haut) | **53 %** | **43 %** | **51 %** | **76 %** | |

Sans Z, avec la combinaison, l'écart u − u* 2046 passe de +0,45 à +0,12 (productivité), de −0,66 à −0,18 (population
active), de −1,26 à −0,25 (dépense) : les canaux explicites poussés au haut de leurs fourchettes ferment environ les
trois quarts de l'écart en 20 ans pour les chocs simples. Pour Mélenchon (sans Z), la pente salariale ne relève presque
pas le chômage effectif (Δu −1,54 contre −1,69) : la baisse de Z vient du moindre déplacement de u* (3,43 → 2,24) ;
la compétitivité haute relève le chômage effectif de 0,9 pt (Δu −0,78) et la combinaison de 1,6 pt (Δu −0,06), le
reste venant de u* (+1,65).

Classement de ce que Z remplace (chocs simples, 2046, ordre de grandeur) :
1. **Compétitivité-prix au sein de l'union monétaire** : 10 à 35 % de Zdev selon les élasticités (Mésange → haut).
   Élasticité des importations de long terme actuellement 0,16 (estimée M7, avec tendance), Mésange 0,35 : premier
   chantier de décomposition, sur une estimation, pas un calage.
2. **Réaction des salaires à l'écart u − u*** : 4 à 5 % pour les chocs simples ; pour les programmes, l'effet passe par
   la taille du déplacement de u* (facteur d'asymétrie, L2-03b), qui fixe à lui seul les deux tiers de Z de Mélenchon.
3. **Prix (κ) et taux réels** : nuls ou de mauvais signe dans ce modèle (BCE de zone euro, prime souveraine faible).
4. **Non expliqué (≈ 50 % pour les chocs simples, ≈ 25 % pour Mélenchon après combinaison)** : transmission de l'offre
   de travail à l'emploi (L2-03a : sans Z, −1 % d'actifs ne retire que 83 k emplois sur 337 k), effets de richesse et
   d'encaisses réelles (absents), contrainte d'embauche.

## 6. Hypothèses, limites

- Chocs à partir de 2027 ; effort budgétaire de la référence imposé (pas de réaction budgétaire au choc).
- Les sensibilités du commerce s'appliquent dès 2026 et modifient légèrement la référence du même monde (convention p5x) ;
  la pente salariale × 2 et ASYM = 1 modifient aussi u* (β), ce qui mélange effet dynamique et déplacement d'équilibre.
- La borne est exprimée sur le PIB en volume de t − 1 (même unité que `zdev_pib` de `a6`, au décalage d'un an près).
- u* est reconstruit hors du cœur (`z1_commun.ustar_composantes`) ; l'identité avec 1 − N*/PA est vérifiée (écart 0).
- Le choc de dépense passe par l'indice de volume de la consommation publique (rémunérations et emplois publics compris).
- La référence elle-même n'atteint pas u* (chômage 9,7 % contre 7,0 % en 2046, Z de référence +4,4 % du PIB, L2-03d).
- Saut non expliqué du PIB de Mélenchon en 2043 (+0,9 pt en un an, avec ou sans Z, L2-03e).
- Une seule réalisation par scénario ; pas d'incertitude paramétrique jointe.

## 7. Recommandations

1. Publier avec chaque résultat de programme Zdev (% du PIB) et le résultat sans Z (p13 − pZ0) comme bande
   d'incertitude de fermeture ; pour Mélenchon, ne pas publier de signe de l'effet sur la dette sans cette bande.
2. Décomposer Z dans cet ordre : (a) élasticités-prix du commerce (réestimation des importations de long terme, cible
   Mésange 0,35) ; (b) taille du déplacement de u* (asymétrie, traduction « coin » de Philippe) ; (c) transmission de
   l'offre de travail à l'emploi ; (d) Z limité au secteur marchand (ne pas évincer les emplois publics).
3. Ne pas recalibrer ρ après chaque correction sans revérifier les cibles de Mésange ; garder pZ0 comme borne.

## 8. Fichiers

Modifiés (options désactivées par défaut, écriture atomique par script) :
- `src/m8_modele.py` (patch `labo/fiches/Z1/patch_m8_Z1.py`) : clés `fermeture_variantes`, `fermeture_borne` dans `SPEC`
  et `SPEC_DEFAUTS_V2` ; 5 lignes après la mise à jour de `niv["Zdev"]`.
- `src/m23_regimes.py` (patch `labo/fiches/Z1/patch_m23_Z1.py`) : configurations `pZ0`, `pZb05`, `pZb1`, `pZr05` ;
  liste v2 de `Environnement.charger` ; ρ / 2 pour `pZr05`.

Créés :
- `labo/fiches/Z1/` : `RAPPORT.md`, `z1_commun.py`, `z1_scenarios.py`, `z1_dette.py`, `z1_sensibilites.py`,
  `z1_tableaux.py`, `z1_niveaux_reference.py`, `patch_m8_Z1.py`, `patch_m23_Z1.py` ;
  `resultats/` : `z1_scenarios.csv`, `z1_sensibilites.csv`, `z1_sensibilites_complet.csv`, `z1_dette.csv`,
  `z1_dette_bases.csv`, `z1_dette.md`, `z1_niveaux_reference.csv`, `z1_tableaux.md`, journaux `*.log`.
- `tests/test_Z1_fermeture.py` (9 tests).
- `labo/propositions/registre_Z1.yaml` (complément L2-03 ; nouvelles entrées L2-03a à L2-03e).

Effet de bord : la modification de `m8_modele.py` change l'empreinte des caches `outputs/compte_reference_*.pkl` ; ils
sont revalidés par resimulation (écart 0) et réécrits au premier chargement, sans recalibration.
