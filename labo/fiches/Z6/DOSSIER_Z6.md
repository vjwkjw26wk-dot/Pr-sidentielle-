# Dossier Z6 — Arbitrages, révision de u\*, consolidation des résultats (14 déc. 2026)

Branche `z4-identification`. Le central historique n’est pas modifié (non-régression p5 = 0). Le code du modèle n’est pas modifié non plus : les révisions portent sur des **copies** des traductions (`z6_commun.reviser`).
Scripts : `z6_commun.py`, `z601_simulations.py` (blocs), `test_z6.py`. Résultats : `resultats/z601_*.csv` (les trajectoires `.pkl` ne sont pas versionnées).
Étiquettes utilisées : **validée** (cohérence comptable ou fait vérifié), **provisoire** (choix argumenté et révisable), **non identifiable** (aucune donnée ne tranche).

## 0. Configuration de travail W (arbitrages du mandat)
| Élément | Choix | Statut |
|---|---|---|
| Architecture | pAC1 (C1 : autres dépenses en volume d’ancrage × prix du PIB) | provisoire |
| Comptabilité de Z | **résidu explicite (K1)** : Z de référence n’est imputé à aucun agent | provisoire (convention) |
| Z comme consommation fictive des ménages (K0) | **rejeté définitivement** : désépargne et TVA fictives (Z5 : épargne 8,9 %, +7 pts de dette de référence) | validée |
| Zdev au solde extérieur (K2) | non retenu ; sensibilité seulement si un mécanisme explicite et testable est ajouté | — |
| Rupture de l’identité emplois-ressources | documentée comme **défaut de fermeture du modèle** (résidu ≈ 6,4 % du PIB en 2046 sous K1, dont ≈ 2,6 préexistants) | validée (constat) |
| ρ | 0,10 lent / **0,20 travail** / 0,35 rapide | non identifiable |
| Réaction salariale γ (β fixé) | **−0,40 travail** ; −0,66 sensibilité ; −0,25 ancienne référence | provisoire |

La pente salariale γ, le déplacement de u\* et la vitesse ρ sont trois objets distincts : γ fixe la réaction des prix et des salaires à l’écart u − u\*, u\* fixe la cible de cet écart, ρ fixe la vitesse à laquelle la fermeture ramène u vers u\*.

### Réconciliation des demi-vies Z2 / Z5 (≈ 9 ans contre plus de 20 ans sans fermeture)
Les deux mesures portent sur le même choc (+1 pt de u\* à partir de 2027) et la même métrique (première année où l’écart passe sous la moitié de sa valeur de 2027). Elles diffèrent par :
- z202 (Z2) : pG2, architecture B (ρ de référence 0 et aucune fermeture de variante), **γ −0,66**, β fixé ;
- z503 (Z5) : pAC1, Z de référence actif, seul ρ de Zdev mis à 0, **γ −0,25**.

Sous z503 avec γ −0,66, la demi-vie redescend à 9 ans. L’écart vient donc **de γ** : sans fermeture, le seul rappel vers u\* passe par la boucle prix-salaires, dont la force est proportionnelle à |γ|. Ni l’architecture ni le statut de la référence n’expliquent l’écart. **Validée.**

| ρ | Demi-vie (γ −0,25) | Demi-vie (γ −0,66) |
|---|---|---|
| 0 | > 20 ans | 9 ans |
| 0,10 | 7 | 6 |
| 0,20 | 5 | 5 |
| 0,35 | 4 | 4 |

## 1. Révision de u\*, mesure par mesure (niveau permanent, pts)
Principes appliqués :
- u\* ne contient que le **structurel** ;
- les effets de participation (population active) relèvent de M30 et ne sont pas comptés dans u\* ;
- le conjoncturel passe par u − u\* ;
- aucune élasticité étrangère n’est transposée telle quelle : le repère français retenu est le CICE (France Stratégie 2020 : 100 000 emplois en micro-économétrie, 160 000 en macro, pour 18 Md€ en 2016). Il donne 5 600 à 8 900 emplois par Md€, soit **0,018 à 0,029 pt de u\* par Md€** (population active de 30,6 M). Le traitement actuel par la courbe de salaire donne 0,048 pt par Md€ : il est conservé comme borne haute, plausible pour des allègements concentrés sur les bas salaires.

| Programme | Mesure | Ancien | Basse | **Centrale** | Haute | Canal / justification | Confiance |
|---|---|---|---|---|---|---|---|
| Mélenchon | SMIC, composition (M31) | 1,01 | 0,51 | **1,01** | 1,69 | Élasticité de l’emploi au coût relatif 0,3 / 0,6 / 1,0 [L Kramarz-Philippon 2001] | moyenne |
| Mélenchon | SMIC, cible WS | 0,65 | 0 | **0** | 0 | **Double compte supprimé** : le salaire des smicards est fixé par la loi ; la courbe de salaire ne s’y applique pas, et l’effet sur l’emploi est déjà dans la composition | validée (cohérence) |
| Mélenchon | Rabot des niches sociales (L11, +11 Md€ de cotisations employeurs [H]) | 0,53 | 0 | **0,26** | 0,53 | 0 / 0,024 (CICE) / 0,048 pt par Md€ ; la répartition 50/50 entre ménages et entreprises reste une hypothèse | faible |
| Mélenchon | Fin des exonérations au-dessus de 2 SMIC (L12) | 0 | 0 | 0 | 0 | Montant non publié : aucun effet retenu | — |
| Mélenchon | Assurance chômage (+7,5 % de dépenses) | 0,05 | 0 | **0,05** | 0,10 | Durée indemnisée, élasticité 0,3 [L Le Barbanchon-Rathelot-Roulet 2019] ; plage 0 / 0,063 / 0,13 par 10 % | moyenne |
| **Mélenchon, total** | | **2,24** | **0,51** | **1,32** | **2,32** | | provisoire |
| Philippe | H11 : −50 Md€ d’impôts de production, −50 Md€ d’aides | 1,20 | 0 | **0,42** | 1,20 | Composition des aides inconnue. En central, la part des exonérations de cotisations dans les aides au sens large (73,8 sur 211 Md€, Sénat 2025) donne 17,5 Md€ de hausse du coût du travail × 0,024. Basse : coupe portant hors cotisations. Haute : ancien traitement (25 Md€ × 0,048). L’hypothèse non justifiée « 50 % des aides = allègements » est abandonnée | faible |
| Philippe | Baisse des impôts de production | 0 | 0 | 0 | 0 | Effet sur u\* non identifiable ; il passe par les prix et l’offre dans le modèle | non identifiable |
| Philippe | RSA (−30 % d’allocataires) | −0,28 | −0,28 | **0** | 0 | Il s’agit surtout de sorties et de participation (M30), avec une part de reprises d’emploi [H] sans éviction : pas d’effet structurel en central, l’ancien effet est gardé en borne basse | faible |
| **Philippe, total** | | **0,92** | **−0,28** | **0,42** | **1,20** | | provisoire |
| Le Pen | Immigration (composition de la population active, m29) | −0,11 | −0,11 | **0** | 0 | Effet de composition et de participation, **sorti de u\*** ; gardé en sensibilité (borne basse) | provisoire |
| Le Pen | TVA (coin) | 0 | −0,20 | 0 | 0 | [NV] repris de Z5, borne basse seulement | non identifiable |
| **Le Pen, total** | | **−0,11** | **−0,31** | **0** | **0** | | provisoire |

## 2. Résultats macroéconomiques (écarts à la référence de mêmes conventions)
Références sous W en 2046 : dette 216,3 % du PIB, chômage 9,5 %, u − u\* = 2,5 pts, Z = 3,8 % du PIB, taux d’épargne 15,9 %.

### 2a. Configuration W, bornes de u\* (2046 ; 2036 entre parenthèses pour la dette)
| | u\* | Dette (pts) | PIB réel % | PIB nominal % | Emploi (k) | Chômage (pts) | Prix % | Salaire réel % | Conso % | Épargne (pts) | Solde (pts) | Zdev % PIB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mélenchon basse | 0,51 | −16,1 (−16,2) | −2,0 | +1,9 | −613 | +0,4 | +1,9 | +2,0 | −0,1 | +0,2 | +0,9 | −2,9 |
| **Mélenchon centrale** | 1,32 | **−3,8** (−12,8) | −2,9 | +1,3 | −887 | +1,2 | +2,2 | +2,2 | −0,3 | +0,2 | −0,3 | −3,9 |
| Mélenchon haute | 2,32 | +11,6 (−8,7) | −4,1 | +0,6 | −1 223 | +2,2 | +2,5 | +2,5 | −0,6 | +0,2 | −1,8 | −5,1 |
| Philippe basse | −0,28 | −24,4 (−2,0) | +4,0 | +2,1 | +589 | −0,3 | −0,9 | +1,9 | +1,0 | −0,1 | +2,8 | +3,4 |
| **Philippe centrale** | 0,42 | **−14,8** (+0,4) | +3,1 | +1,6 | +344 | +0,4 | −0,7 | +2,2 | +0,8 | −0,1 | +1,9 | +2,6 |
| Philippe haute | 1,20 | −3,6 (+3,4) | +2,2 | +1,0 | +72 | +1,2 | −0,5 | +2,4 | +0,6 | −0,1 | +0,7 | +1,6 |
| Le Pen basse | −0,31 | +28,9 (+10,5) | −4,4 | −4,8 | −1 336 | −0,6 | −0,5 | +0,5 | −2,2 | +0,4 | −2,7 | −1,8 |
| **Le Pen centrale = haute** | 0 | **+32,4** (+11,3) | −4,8 | −4,9 | −1 429 | −0,3 | −0,4 | +0,6 | −2,3 | +0,4 | −3,1 | −2,2 |

L’ancien u\*, sous W, donne une dette de +11,2 (Mélenchon), −7,7 (Philippe) et +31,9 (Le Pen). À conventions identiques, la révision de u\* fait donc **−15,0 pts** pour Mélenchon et **−7,2 pts** pour Philippe.

### 2b. Sensibilités (u\* central, 2046 ; dette en pts et PIB réel en %)
| | ρ 0,10 | **ρ 0,20 / γ −0,40 (W)** | ρ 0,35 | γ −0,66 | γ −0,25 | Sans Z (ρ 0) |
|---|---|---|---|---|---|---|
| Mélenchon, dette | −24,2 | **−3,8** | +10,2 | −14,0 | +2,9 | −64,2 |
| Mélenchon, PIB réel | −2,8 | −2,9 | −2,6 | −2,7 | −3,1 | −1,2 |
| Philippe, dette | −2,7 | **−14,8** | −23,4 | −9,5 | −18,3 | +21,7 |
| Philippe, PIB réel | +3,0 | +3,1 | +3,0 | +3,0 | +3,2 | +2,0 |
| Le Pen, dette | +26,7 | **+32,4** | +37,6 | +31,3 | +33,0 | +17,5 |
| Le Pen, PIB réel | −4,3 | −4,8 | −5,1 | −4,8 | −4,8 | −3,5 |
| Dette de référence | 233,3 | 216,3 | 201,3 | 225,2 | 210,2 | 249,4 |

Synthèse :
- **ρ** est le premier facteur de dispersion de la dette pour Mélenchon (−24 à +10) et Philippe (−3 à −23). Le sens de son effet est opposé pour ces deux programmes, parce que Zdev change de signe d’un programme à l’autre (demande retirée pour Mélenchon, ajoutée pour Philippe).
- **γ** pèse environ deux fois moins (Mélenchon −14 à +3 ; Philippe −18 à −9).
- **Le Pen** est peu sensible aux deux paramètres.

### 2c. Résultats robustes et résultats dépendant de la fermeture
| Résultat | Plage, toutes configurations | Statut |
|---|---|---|
| Le Pen : dette en hausse | +17 à +38 pts (2046), +9 à +13 (2036) | robuste en signe ; ampleur provisoire |
| Le Pen : PIB réel et emploi en baisse | −3,5 à −5,1 % ; −1,1 à −1,5 M d’emplois (2046) | robuste en signe (porté par la démographie) |
| Mélenchon : prix et salaire réel en hausse, PIB réel et emploi en baisse | prix +1,5 à +5,5 % ; PIB −1,2 à −4,1 % | robuste en signe |
| Philippe : PIB réel en hausse, prix en baisse | +2,0 à +4,0 % ; −0,2 à −2,7 % | robuste en signe |
| **Mélenchon : signe de l’écart de dette** | −64 à +12 | **non identifiable** (dépend de ρ et de Z) |
| **Philippe : signe de l’écart de dette** | −24 à +22 | **non identifiable** (dépend de la fermeture) |

En 2036, les écarts de dette sont plus resserrés (Mélenchon de −32 à −4, Philippe de −5 à +11) : à dix ans, la fermeture pèse moins.

## 3. Articulation avec Z (2046, dette en pts) — composantes non additives
| | W central | W sans déplacement de u\* | **Part de u\* sous Z** | Sans Z, central | Sans Z, u\* nul | **Part de u\* sans Z** |
|---|---|---|---|---|---|---|
| Mélenchon | −3,8 | −23,4 | **+19,6** | −64,2 | −61,6 | −2,6 |
| Philippe | −14,8 | −20,6 | **+5,8** | +21,7 | +23,4 | −1,7 |
| Le Pen | +32,4 | +32,4 | 0 | +17,5 | +17,5 | 0 |

1. **Fermeture résiduelle de la référence.** Sans Z, la dette de référence atteint 249 % (au lieu de 216) et le chômage 11,3 % ; u − u\* vaut encore 4,3 pts en 2046, sans aucune force de rappel. Même avec Z, la référence reste à 2,5 pts de u\*. Z de référence compense donc l’absence de rappel endogène vers le potentiel. **Validée (constat).**
2. **Fermeture des programmes (Zdev).** Elle fait l’essentiel de l’écart entre W et « sans Z » : Mélenchon +38 pts, Philippe −44, Le Pen +15 (u\* nul). Ces chiffres mélangent deux effets, la différence de référence et Zdev : **ils ne s’additionnent pas** aux autres composantes.
3. **Contribution de u\*.** Elle n’existe **que par la fermeture** : environ 15 pts de dette par point de u\* sous Z, environ 0 sans Z (Z5 : environ 0 en F6). Le u\* d’un programme ne pèse sur ses résultats que dans la mesure où ρ ramène le chômage vers lui. **Validée (propriété du modèle).**
4. **Contribution prix-salaires** (γ de −0,25 à −0,66) : Mélenchon de +2,9 à −14,0, Philippe de −18,3 à −9,5. L’effet passe par le PIB nominal et les recettes. **Provisoire.**
5. **Mécanismes manquants** : voir §5. Leur absence explique la dépendance de la dette de Mélenchon et de Philippe à la fermeture.

## 4. Conclusion sur Z
- **Z historique (consommation des ménages, K0, central p5)** : conservé **temporairement** et gelé, à titre de non-régression et de traçabilité. Il est **abandonné pour toute publication**, car sa comptabilité est fausse (consommation fictive). **Validée.**
- **Z de référence en résidu explicite (K1)** : maintenu provisoirement. Sans lui, la référence diverge (chômage 11,3 %, dette 249 %), et aucun mécanisme du modèle ne prend le relais. **Provisoire.**
- **Zdev** : maintenu à ρ 0,20 comme convention de travail. Les écarts de dette de Mélenchon et de Philippe doivent être publiés **en plages selon ρ et Z**, jamais sous forme d’un chiffre unique. Leur signe n’est pas identifié. **Non identifiable** (ρ, et donc ces signes).
- Calibrer ρ pour retrouver d’anciens résultats est exclu ; la demi-vie de 4 à 7 ans pour ρ de 0,10 à 0,35 reste seulement compatible avec les ordres de grandeur NAWRU.

## 5. Mécanismes à traiter avant de retirer Z (liste courte)
1. **Rappel monétaire et financier** : taux réels → investissement et consommation, avec une règle de la BCE sur la zone. C’est la force de rappel naturelle de la demande vers le potentiel.
2. **Compétitivité-prix → solde extérieur** : élasticités des exportations et des importations aux prix relatifs. C’est la condition pour imputer Zdev au solde extérieur (K2) de façon testable.
3. **Comportement d’épargne des ménages** : richesse, incertitude, effet ricardien partiel. Il fermerait le compte des ménages sans résidu.
4. **Investissement et capital couplés au potentiel** (m44) : accélérateur, d’où un potentiel endogène.
5. **Identification conjointe de γ et de u\*** dans une équation salaires-prix complète (prolongement de Z1 et Z2).

## 6. Traçabilité
- Aucune hypothèse nouvelle n’est intégrée silencieusement. Les traductions révisées ne servent que sous la configuration W ; la traduction historique reste intacte (vérifié par `test_z6`).
- Les seules entrées nouvelles sont le repère CICE (France Stratégie 2020) et la part des exonérations dans les aides (73,8 sur 211 Md€, Sénat 2025 ; HCSP 2025 pour le périmètre strict). Toutes deux sont citées et étiquetées.
- Non-régression v40_lot0 / p5 = 0 après Z6.
