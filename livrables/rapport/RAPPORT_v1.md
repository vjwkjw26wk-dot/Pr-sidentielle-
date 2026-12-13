# Simulateur macroéconomique de la France 2025-2047 — évaluation de trois programmes présidentiels

Rapport, version 1 (13 décembre 2026). Configuration centrale **pG2** (branche `lot0`). Toutes les valeurs citées
proviennent de `livrables/base/<configuration>/` (régénérée par `labo/fiches/L7/l701_base_resultats.py`) ou des fiches
`labo/fiches/*/RAPPORT*.md` indiquées entre crochets. Statut des affirmations : **[M]** résultat du modèle,
**[C]** hypothèse de calibration, **[R2]** conditionnel à la référence R2, **[L]** limite non résolue.

## 1. Objet et lecture des résultats

Le simulateur compare chaque programme à un **compte de référence** à législation inchangée. Les résultats sont des
**écarts conditionnels** à cette référence et aux hypothèses de la configuration, pas des prévisions. Aucune note
globale n'est calculée : les programmes sont comparés dimension par dimension (croissance, finances publiques, emploi,
salaires, distribution, services publics, investissement, comptes extérieurs, soutenabilité). Les trois programmes
(Mélenchon / LFI, Le Pen / RN, Philippe / Horizons) sont traduits mesure par mesure depuis le corpus des propositions
(`src/m27_corpus.py`), avec une seconde traduction pour Philippe (« Philippe alternatif », enveloppe d'économies non
détaillée).

Classement des résultats :
- **robustes** : même signe et ordre de grandeur voisin dans toutes les variantes testées (calibrages, référence) ;
- **conditionnels** : dépendent d'un calibrage identifié (vitesse de rappel ρ, pente de la courbe de salaire β,
  référence) ;
- **exploratoires** : reposent sur des paramètres peu documentés (leviers de compétences, immigration, mesures nouvelles).

## 2. Architecture du modèle

- **Cœur M8** : modèle annuel bouclé, 25 branches marchandes et non marchand (tableau entrées-sorties 64 produits),
  équations de comportement estimées 1996-2019 (consommation, investissement, emploi, prix, salaires, commerce),
  comptes des ménages, des sociétés non financières, des administrations publiques et du reste du monde.
- **Marché du travail** : courbe de salaire (WS) avec chômage structurel endogène (coin socio-fiscal, SMIC relatif) ;
  fermeture de moyen terme par la vitesse ρ de résorption de l'écart de chômage, une part φ passant par l'emploi
  public ; demande supplémentaire de fermeture Z répartie entre consommation et investissement. [C]
- **Finances publiques et dette** : recettes et dépenses par catégorie, pensions (M9), charge d'intérêts par cohortes,
  règle de la BCE et prime souveraine estimée (+3,1 pb par point de dette au-delà de 90 % du PIB). [C]
- **Mécanismes ajoutés en décembre 2026** : commerce (m40, demande adressée et compétitivité-prix), finance des ménages
  (m42, patrimoine et taux), capital public, R&D et capital éducatif endogènes (M44), inadéquations par métier (M45),
  leviers de compétences (M47).
- **Ménages** : microsimulation OpenFisca (M10, revenus 2024), distribution dynamique des effets macroéconomiques
  (M16), services publics par décile (M43, niveau de vie élargi).
- **Évaluation des mesures** : M46 (coût net, bénéfice des ménages, MVPF, frontières de Pareto).
- **Régimes budgétaires** : R0 (sans règle), R2 (trajectoire d'ajustement, régime principal), RD (règle d'or).
  Dans R2, l'effort budgétaire de la référence est imposé à chaque programme : les écarts mesurent donc l'effet du
  programme à effort de consolidation donné.

## 3. Données et calibrages

Comptes nationaux Insee et Eurostat (1995-2025), comptes de patrimoine, projections du COR (productivité 0,7 %,
chômage 7 %), FMI jusqu'en 2031, enquête Emploi 2024, OpenFisca France. Le registre des paramètres
(`modele/20_registre_parametres_v08.md`, `labo/registre_lacunes.yaml`) indique pour chaque paramètre sa source et son
niveau de preuve ([D] donnée, [E] estimation, [L] littérature, [H] hypothèse).

Calibrages qui conditionnent le plus les résultats (section 10) :
- ρ = 0,20 au central (demi-vie d'environ 5 ans) ; estimations historiques 1975-2025 : demi-vies de 0,7 à 3,8 ans,
  d'où ρ = 0,35 pondéré à 0,55 dans l'émulateur [E/H] ;
- β = 0,018 (Mésange 2017) au central ; 0,044 selon l'équation de salaire estimée v1.2 [C] ;
- φ = 0,25 (part de l'emploi public dans le retour à l'équilibre) ; 0 en variante [E/H].

## 4. Compte de référence

[R2] Référence pG2, régime R2 : dette publique 116 % du PIB en 2025, 130 % en 2030, 155 % en 2036, 203 % en 2046 ;
déficit 9,1 % du PIB en 2046 malgré un effort de 6,5 points ; chômage 7,4 % en 2025, 9,8 % en 2046 (effet récessif de
l'effort) ; solde extérieur −7,6 % du PIB en 2046. Cette référence est **nettement plus dégradée que les projections
publiques** (≈ 125-130 % vers 2035) : croissance nominale de 2,2 % par an (productivité 0,7 %) et taux apparent de la
dette de 4,6 % en 2046 (prime souveraine endogène), soit r − g ≈ +2,4 points.

**Dépendance à la référence** (`labo/fiches/L8/resultats/l801_reference_alternative.csv`). Deux conventions des
projections publiques ont été testées, sans cible de dette : productivité de long terme de 1,0 % (scénario du COR) et
absence de prime souveraine endogène. Dette de référence 2036 / 2046 : 155 / 203 % (pG2) ; 156 / 204 % (productivité
1,0 %) ; 153 / 191 % (sans prime) ; 154 / 192 % (les deux). Ni l'une ni l'autre ne rapproche la référence des
projections publiques : l'écart tient au **déficit primaire structurel** de la référence (solde −6,5 % du PIB en 2030
malgré 2 points d'effort), non résolu (L1-REF). Les **écarts entre programmes résistent** : PIB et emploi identiques à
0,1 point près ; dette 2046 : Mélenchon +19 à +22, Le Pen +16,5 à +22, Philippe −8 à −10 points ; la prime endogène
amplifie les écarts de dette (jusqu'à 5 points pour Le Pen). **Les niveaux** (dette de 200 % du PIB) **sont
conditionnels à R2 ; les écarts et leur ordre ne le sont pas.**

## 5. Traduction des programmes

Conventions communes (registre L2-G2, L4-01) : postes publics annoncés traduits en effectifs (Philippe −250 000 en
5 ans ; Mélenchon +20 000) ; économies non ventilées au prorata de la consommation publique (Le Pen, réorganisation de
l'État, 20,7 Md€) ; mesures fiscales et sociales des ménages microsimulées sur la même population (revenus 2024) ;
mesures sans payeur identifié routées vers le secteur qui les finance (patrimoine, dividendes, contribution à l'UE).
Résidu comptable des variantes : moins de 0,4 point de PIB par rapport à la référence.

## 6. Résultats macroéconomiques et budgétaires (R2, écart à la référence)

| | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| PIB 2030 / 2036 / 2046 (%) | −0,5 / −4,3 / −3,7 | −2,0 / −3,3 / −4,6 | −0,1 / +1,6 / +2,4 |
| Emploi 2046 (milliers) | −1 100 | −1 380 | +120 |
| Chômage 2046 (points) | +1,8 | −0,5 | +1,0 |
| Prix 2036 (%) | +3,8 | −0,5 | −0,6 |
| Salaire réel 2046 (%) | +2,1 | +0,4 | +2,6 |
| Solde extérieur 2046 (points de PIB) | +1,0 | +1,7 | −1,3 |
| Dette 2030 / 2036 / 2046 (points de PIB) | −9,8 / −1,7 / +22,2 | +3,2 / +8,3 / +22,3 | +0,2 / +0,4 / −9,8 |

[M] Sources : `programmes_trajectoires.csv`, `programmes_synthese.csv`. Lecture :
- **Mélenchon** : la dette baisse d'abord (recettes nouvelles, inflation), puis remonte nettement après 2036 :
  le PIB est durablement plus bas (−3,7 % en 2046), l'emploi aussi, les taux plus élevés.
- **Le Pen** : PIB et emploi plus bas dès 2030 (retraite à 62 ans et restriction de l'immigration : population active
  plus faible), dette en hausse continue ; chômage légèrement plus bas parce que la population active baisse.
- **Philippe** : PIB plus élevé à long terme (âge de départ, 37 heures), emploi d'abord plus bas (postes publics) puis
  plus élevé ; dette plus basse en 2046.
[L] Le PIB par habitant n'est pas encore calculé : les programmes modifient la population (migrations) ; l'emploi et
la population active sont publiés à la place.

## 7. Effets distributifs (2036, € par unité de consommation, niveau de vie élargi)

| Décile | 1 | 2 | 5 | 9 | 10 |
|---|---|---|---|---|---|
| Mélenchon | +996 | +1 413 | +1 237 | +1 325 | −4 426 |
| Le Pen | −864 | −561 | −374 | −566 | −1 617 |
| Philippe | −659 | −668 | −404 | −218 | +549 |

[M] Somme des effets directs (microsimulation et transferts), indirects (salaires, emploi, prix, revenus du patrimoine,
M16) et des services publics reçus (M43). Moyennes par décile : services publics +721 €/UC (Mélenchon), −460
(Le Pen), −324 (Philippe). Cohérence micro-macro 2036 : écart de 0,8 point (Mélenchon), 0,4 (Le Pen), 0,0 (Philippe)
entre le revenu des ménages macroéconomique et la somme des effets ménage par ménage.
Lecture : redistribution vers les neuf premiers déciles financée par le dernier (Mélenchon) ; perte générale,
plus forte aux extrémités (Le Pen) ; perte pour les déciles 1 à 9 et gain pour le dernier (Philippe : RSA, postes
publics, services publics, cotisations).

## 8. Évaluation des mesures (MVPF)

Conventions (M46, `labo/fiches/L6/NOTE_MVPF.md`) : coût net = valeur actuelle de la dégradation du solde primaire
(effets de retour compris), 2028-2046, taux 3,2 % ; bénéfice = revenu disponible réel des ménages + services publics
au coût ; le PIB et les économies budgétaires ne sont jamais des bénéfices ; régime R0. Résultats pG2 (`mesures_mvpf.csv`) :

- MVPF élevés : CSG activité −1 pt (9,7), cotisations employeurs −10 Md€ (7,0), emploi public +100 000 (5,7),
  formation (3,6), prime d'activité +10 % (3,1), point d'indice (2,6) — **conditionnels à β** : avec β = 0,044, les
  baisses de prélèvements sur le travail tombent à 2,4-2,8.
- MVPF faibles : SMIC +5 % (0,12, −173 000 emplois), investissement public, impôts de production, IS (0,4-0,6),
  RSA +10 % (0,56).
- Mesures de recettes (bien-être perdu par euro levé) : successions +30 % (0,15), âge légal 65 ans (0,19, après
  correction de la valeur du temps libre), allocations chômage −10 % (0,98), IR des hauts revenus (1,46), ISF (1,48),
  baisse des dépenses de fonctionnement (1,81).
- Immigration de travail : deux périmètres (section 9).

Combinaisons (4,2 millions par métamodèle additif, fronts de Pareto contre la dette) : âge légal, 37 heures,
successions, allocations chômage, formation sont présentes sur le front quel que soit β ; la présence des baisses de
cotisations dépend de β (87 % → 57 %). Les 12 combinaisons optimales simulées conjointement coûtent 0,7 à 1,4 point de
dette de plus que le métamodèle (L6-06). Sur les 12 combinaisons vérifiées, l'écart maximal est de 1,4 point : une
marge de 1,5 point suffit **pour ces combinaisons** (10 à 12 mesures) ; elle n'est pas généralisable (l'écart croît avec
le nombre de mesures et leur poids budgétaire). Toute combinaison citée doit être issue d'une simulation jointe
(`pareto_combinaisons_jointes.csv`).

## 9. Leviers structurels

[M, exploratoire] Capital public, R&D et éducation (M44) : une règle budgétaire qui coupe l'investissement public
abaisse la productivité de 3,3 % et relève la dette de 18 points en 2046 (pF2). Compétences (M47) : apprentissage
+100 000 → +19 000 emplois ; formation de 100 000 chômeurs → +13 000 ; effets modestes, paramètres [L/H] à sourcer
(L3-02). Immigration de travail +50 000 par an : gain de 58 Md€ pour les finances publiques ; bénéfice +149 Md€
pour l'ensemble des résidents, −36 Md€ pour la population résidente initiale (revenu des entrants et partage des
services publics), +22 Md€ si le gain budgétaire lui revenait.

## 10. Sensibilités et incertitudes

Émulateur v3 (`incertitude_emulateur.csv`) : grille de 216 états pondérés (ρ, β avec dépendance ρ|β, allocation de Z,
φ, élasticités de M44, compétitivité-prix). **Ces probabilités dépendent des pondérations et du domaine retenu : ce ne sont pas des
probabilités objectives.**

| Dette 2046 (points) | central | p10 | médiane | p90 |
|---|---|---|---|---|
| Mélenchon | +22 | +3 | +22 | +41 |
| Le Pen | +22 | +16 | +21 | +28 |
| Philippe | −10 | −32 | −19 | −8 |

PIB 2046 : Mélenchon −4 à −2,5 % ; Le Pen −5 à −4,5 % ; Philippe +2,5 à +3,5 % (p10-p90). Facteurs de dispersion :
ρ (Mélenchon −26 à +19 points de dette), compétitivité-prix (Mélenchon −5 à +10), β (−11 à −12 pour Mélenchon et
Philippe, 0 pour Le Pen), φ (±2 à 5).
Philippe : le cas central (−9,8) est au bord pessimiste de sa distribution (médiane −18) : l'état central ne pèse que
2,5 % de la grille et les hypothèses alternatives lui sont presque toutes favorables (β −5,3, ρ −2,8, φ −1,6,
interaction −1,0 point en moyenne pondérée ; `l5_v3_decomposition.csv`). 

**Compétitivité-prix et comptes extérieurs** (`pG2_comb`, `pG2_comh`, élasticités m40 basses / hautes). La variante
antérieure (demande adressée) était inopérante : la référence en cache était réutilisée (clé corrigée, L5-03). Les
élasticités modifient fortement la référence (dette 2046 : 205 % / 175 % ; solde extérieur : −12 % / +7 % du PIB) :
**les comptes extérieurs de la référence ne sont pas robustes**. Effet sur les écarts de dette 2046 : Mélenchon +17
(basses) / +32 (hautes), car son programme relève les prix ; Le Pen +22,5 / +21 ; Philippe −9 / −12. Avec cette
dimension (émulateur v3 complet, 216 états) : dette 2046 Mélenchon p10 +3, médiane +22, p90 +41 ; Le Pen +16 / +21 / +28 ;
Philippe −32 / −19 / −8. Ordre des dettes : Mélenchon > Le Pen > Philippe 0,50 ; Le Pen > Mélenchon > Philippe 0,45 ;
Philippe dernier 0,95 (pondérations conventionnelles).

## 11. Conclusions et robustesse

Robustes [M] : PIB 2046 plus bas pour Mélenchon et Le Pen, plus haut pour Philippe ; dette 2046 plus haute pour Le Pen
dans tous les états ; profil distributif de chaque programme (sens par décile) ; MVPF faible du SMIC +5 %, des baisses
d'IS et d'impôts de production.
Conditionnels : niveau de la dette de Mélenchon (ρ, compétitivité-prix, β) et de Philippe (β, ρ) ; MVPF des baisses de prélèvements sur le
travail (β) ; fronts de Pareto (β, marge de non-additivité) ; tous les niveaux sont conditionnels à la référence [R2].
Exploratoires : leviers de compétences, immigration, capital éducatif.

Limites non résolues [L] (registre) : référence plus dégradée que les projections publiques (L1-REF) ; PIB par habitant
non calculé ; part perdue élevée des hausses d'IR des hauts revenus (L6-02b) ; dépenses par fonction sans effet propre
(L6-03) ; valeur du temps libre incomplète (L6-04) ; additivité des combinaisons (L6-06) ; paramètres des leviers
(L3-02).

## Annexes

A. Corrections de la semaine du 9 décembre (journal `SUIVI.md`) : postes publics en effectifs, microsimulation de
Philippe, paie publique indexée sur le salaire brut, biais de consommation des variantes microsimulées, clés de cache
de la référence (commerce, productivité). B. Paramètres et sources (`livrables/base/`, `labo/registre_lacunes.yaml`).
C. Traçabilité des figures (`livrables/figures/MANIFESTE.csv`).
