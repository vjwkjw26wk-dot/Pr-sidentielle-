# Registre V7 — anomalies, classement, corrections et statut (audit v4, décembre 2026)

Source détaillée : `labo/registre_lacunes.yaml` (entrées V7-*), audits `audit_pouvoir_achat.md`, `audit_dette.md`,
`audit_efficacite.md`, `audit_traduction.md`. Classes : **A** erreur avérée, **B** mécanisme insuffisant, **C**
hypothèse incertaine (sensibilité), **D** limite ou présentation. Statut : ✔ corrigé dans le code (version 4.0),
◐ variante ou sensibilité ajoutée, ✎ traité dans le rapport, ○ ouvert (documenté).

## 1. Erreurs à corriger impérativement (classe A)

| Id | Objet | Correction (fichier) | Statut |
|---|---|---|---|
| V7-PA-01 | Micro : agents publics alignés sur le salaire marchand et point d'indice versé en plus (double compte) | alignement sur la masse salariale totale par salarié (1 − s_p) w + s_p wpub (1 + point d'indice), plus de transfert du point d'indice (`m34`, `m33`, `v301`) | ✔ |
| V7-PA-02 | Micro : alignement de la masse des pensions appliqué à tous les liquidants et cumulé | écart porté par les seules personnes dont la date de liquidation diffère de la référence (appariement par id), facteur non cumulé (`m34`) | ✔ |
| V7-PA-04 | Macro : décalage de u* sans l'asymétrie salariale | pente effective β × ASYM (`m8`, SPEC `ustar_asymetrie`) | ✔ |
| V7-03 | Macro : D2 proportionnel à la consommation (taux marginal 0,32) | part assise sur la consommation 0,41 [H], reste ∝ PIB nominal (`m8`) | ✔ |
| V7-D06 | Macro : point d'indice absent du PIB nominal | déflateur non marchand et prix des produits non marchands (`m8`) | ✔ |
| V7-04 | Coût de la consommation publique rapporté à P3 S13+S15 (−8,3 %) | rapporté à p3 des APU (`executer._serie_g`) | ✔ |
| V7-05 | Impôts de production : répercussion transitoire, pas d'IS | supplément de marge permanent par branche, IS sur la part en profits (`executer`, `m25` mode « marges ») | ✔ |
| V7-06 | Logements sociaux 100 % additionnels hors APU | additionnalité 0,5 et montée en charge (A-01), part foncière 15 % [H] (`executer`) | ✔ |
| V7-13 | Productivité transmise en « valeur » (efface les variantes) | transmise en écart (`m25._ecarts`) | ✔ |
| V7-01 | Criblage : lecture hybride de l'âge légal sans le canal des seniors | argument `seniors` (`v601`) | ✔ |
| V7-02 | Coût en dette des mesures en points de PIB courant (effet prix) | publication en euros constants et à prix de référence | ✎ |
| V7-PA-06 | RDB macro +2,4 % contre niveau de vie +3,8 % sans passerelle | passerelle publiée | ✎ |
| V7-D01 | Référence « sans mesure nouvelle » contenant 4 pts d'effort (R2) | description corrigée, R0 publié | ✎ |
| V7-D07 | Ajustement stock-flux 2024-2025 (34 Md€) non transmis à M17 | effet nul sur les écarts ; documenté | ○ |
| V7-D08 | Contrefactuels de financement à cible de déficit | remplacés par la règle d'or D (réaction explicite) | ✔ |
| V7-T01 | Composantes de la population active effacées par M30.poser après une traduction (v303 ; latent H08 + M15) | population active transmise par composantes et résidu (`m25`, mode `population_active_v7`) ; RSA effectifs par M30 (`executer`) | ✔ |
| V7-T11 | Blocs v404 : montant microsimulé du programme complet attaché à chaque bloc ; P03 compté deux fois | montants par mesure (`V8/v801_blocs.py`) | ✔ |
| V7-T09 | Coût public des bas salaires publics (SMIC) en moindre recette, absent du RDB (≈ 3,9 Md€) | documenté (≈ 0,2 % du RDB, défavorable à Mélenchon) | ○ |

## 2. Mécanismes insuffisamment modélisés (classe B) — améliorations

| Id | Objet | Traitement | Statut |
|---|---|---|---|
| V7-PA-03 | Diffusion uniforme de la hausse du SMIC dans la micro | diffusion par rang de salaire (M31, 100/50/25/10/0 %), résorption ρ = 0,5 [H] (`m33`) | ✔ |
| V7-07 | Chocs de productivité (capital public, R&D) transmis en baisse d'emploi | effet « à potentiel » publié ; limite du modèle de demande | ✎ |
| V7-09 | Contenu en importations de l'investissement public 53 % | sensibilité, documenté | ○ |
| V7-D03 | OAT figée, prime seulement en écart, éviction quasi nulle | variantes OAT 3,82 % et prime de niveau | ◐ |
| V7-D10 | Autres dépenses et recettes ∝ PIB nominal | documenté (biais estimé : Le Pen ≈ −3 pts, Mélenchon ≈ +1 pt) | ○ |
| V7-PA-08 | Chômage de composition du SMIC réparti sur toutes les cellules | documenté (D1-D3 −0,1 à −0,2 pt) | ○ |
| V7-T06 | 37 heures : productivité par tête sur 100 % de l'emploi, e_h 0,3, emploi public réduit | couverture 0,5 [H], e_h 0,7 [H], heures payées, plus de baisse d'emploi public (V7-T07) ; effet sur l'emploi déclaré non interprétable (V7-07) | ✔ / ✎ |
| V7-T10 | Bascule impôts de production / cotisations : deux jambes modélisées différemment ; composition [H] | intervalle [0 ; −730 000] publié ; V7-05 corrigé | ✎ |

## 3. Hypothèses incertaines traitées par sensibilités (classe C)

| Id | Objet | Traitement | Statut |
|---|---|---|---|
| V7-PA-05 | Coin prix de VA / prix à la consommation (loyers, importations) | variante « loyers de marché » (SPEC `loyers`) | ◐ |
| V7-T02 | Le Pen P03 : 15 Md€ de prestations en moins sans démographie, au-delà du maximum atteignable (≈ 9 Md€) | remplacé par un paquet M29 explicite (part protégée 0,60) : population, actifs, dépenses par usager, prestations (`v301`, `v801`) | ✔ |
| V7-T03 | Clé micro « prestations » pour des mesures fiscales et une restriction par nationalité | documenté (pas de nationalité dans l'échantillon) | ○ |
| V7-T05 | Retraite à 62 ans : effet de la durée (172 → 168 trimestres) = 1/3 de l'effet | fourchette publiée | ◐ |
| V7-T08 | SMIC : persistance de la diffusion au-delà du SMIC | fourchette −266 000 à −521 000 emplois publiée | ◐ |
| V7-11 | Droits de succession : érosion 10 % | centre relevé à 25 % (10-40 %), montée en charge sur 2 ans (`m13`, `executer`) | ✔ |
| V7-D11 | Le Pen : emploi des seniors (p5 / p5abs), transmission 0,5-1,0 | fourchette publiée | ◐ |
| V7-D04 | Taux insensibles à l'inflation française (Mélenchon) | borne de Fisher | ◐ |
| V7-D05 | Investissement hors APU (pôle public bancaire) : 41 % de la baisse de dette Mélenchon | variantes sans / requalifié | ◐ |
| V7-08 | R&D : élasticité et additionnalité | documenté | ○ |
| V7-12 | Prime d'activité +50 % : taille du choc | ligne +15 % seule retenue | ✎ |
| V7-14 | Cotisations non ciblées : 15 000 emplois par Md€ | documenté (×1,5-2 trop fort) | ○ |
| V7-D09 | Effort figé en points du PIB du programme | règle D | ✔ |
| V7-PA-07 | Indice de prix unique | ±0,1 pt par extrémité, documenté | ○ |

## 4. Limites structurelles documentées (classe D)

V7-T04 (v303 non interprétable, remplacé par le paquet M29), V7-10 (éducation, santé et fonctionnement : un seul canal, bénéfices non monétaires absents), V7-D02 (effet de
dénominateur), V7-D12 (mesures ex ante déficitaires de Mélenchon, excédent produit par les recettes induites ;
recouvrement ISF/Zucman [H]).
