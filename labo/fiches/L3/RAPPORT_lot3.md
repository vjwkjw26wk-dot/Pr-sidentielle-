# Lot 3 — Besoins de main-d'œuvre, inadéquations et chômage structurel (13 déc. 2026)

## Mécanisme intégré (M45, `metiers_v1`, configuration pF5 = pF4 + metiers_v1)

1. Indice d'inadéquation de Şahin (α = 0,5) calculé sur les flux d'emploi par domaine de M37 (moyenne mobile centrée
   sur 3 ans) : référence 0,053 (2027) → 0,016 (2046) [E].
2. Le chômage structurel u* est relevé de κ_eff × 100 × ΔI (écart d'indice variante − référence), κ_eff = 0,035
   [plage 0,0125–0,15, littérature Şahin et al. 2014, Barnichon-Figura ; NOTE_calibrage_lot3.md], plafonné à ±0,5 pt,
   à partir de 2027 [H pour la transposition].
3. Deux passes : la passe 1 calcule l'indice sous la variante sans le mécanisme, la passe 2 réinjecte Δu* (le point
   fixe est atteint à 0,4 pt de dette près, aucune troisième passe nécessaire).

## Résultats (R2, écart à la référence)

| | Δu* 2030 | Δu* 2036 | Δu* 2046 | dette 2046 passe 1 → 2 | PIB 2046 passe 1 → 2 |
|---|---|---|---|---|---|
| Mélenchon | +0,045 | +0,022 | −0,007 | +25,4 → +25,8 | −3,69 → −3,68 % |
| Le Pen | +0,009 | +0,005 | +0,005 | +22,8 → +23,0 | −4,59 → −4,59 % |
| Philippe | +0,033 | −0,006 | −0,002 | −9,8 → −9,6 | +2,62 → +2,63 % |

Les programmes déplacent peu la structure de l'emploi par domaine : l'effet de l'inadéquation sur u* reste de l'ordre
du centième de point, et sur la dette inférieur à 0,4 point. **Le lot 3 ne modifie pas les comparaisons.** Avec
κ_eff au haut de la plage (0,15), les effets seraient multipliés par ~4 (Mélenchon 2030 : ~0,2 pt de chômage).

## Limites et suite

- Leviers non encore modélisés : apprentissage, reconversions conditionnées aux tensions, formation continue
  (actuellement seuls les effets de capital humain de M44 sur la productivité existent).
- Migrations : effet sur la population active traité par M8 (exogène) ; pas encore d'effet sur l'inadéquation par
  domaine ni sur les salaires sectoriels.
- Pas de lien direct inadéquation → salaires par domaine (seul le canal u* → courbe de salaires agrégée existe).
- Indice calculé sur tous les domaines, y compris non-salariés : à restreindre (registre L3-01).

## Leviers de compétences intégrés (M47, 13 déc. 2026 après-midi)

`src/m47_competences.py` traduit cinq leviers en exogènes de M8 : coût public, chômage structurel (`ustar_ajout`),
productivité après le délai de qualification, population active (composante M30 « migrations »). Paramètres centraux
et plages dans `PARAMS` ([L]/[H], sources à confirmer : registre L3-02). Test `l305_leviers.py`, pG1, R0 :

| Levier (par an) | Emploi 2046 | PIB 2046 | Dette 2046 | MVPF (bas–haut) |
|---|---|---|---|---|
| Apprentissage +100 000 contrats | +19 k | +0,20 % | 0,0 pt | infini (1,6–infini) |
| Formation de 100 000 chômeurs | +13 k | +0,04 % | +0,3 pt | 3,5 (1,8–5,2) |
| Reconversions +50 000 | +12 k | +0,03 % | +0,6 pt | 2,0 (1,8–3,7) |
| Immigration de travail +50 000 | +376 k | +1,5 % | −4,6 pts | non interprétable (L6-05) |
| Paquet apprentissage + formation + reconversions | +44 k | +0,27 % | +1,0 pt | 4,0 |

Les effets restent modestes, conformes aux évaluations françaises de la formation (effets nets de quelques points de
retour à l'emploi). L'immigration ciblée sur les métiers en tension ne réduit presque pas le chômage structurel
(κ_eff = 0,035) : l'inadéquation par métier pèse peu dans le modèle. L'immigration relève le chômage de 0,5 point (taux
d'emploi des entrants plus faible les premières années).

## Postes publics de Philippe (L2-G2, configuration pG1)

Cause de l'écart : H03 (250 000 postes) était traduit en baisse de 14 Md€ de la consommation publique, répartie au prorata
entre rémunérations et achats : l'emploi non marchand ne baissait que de 98 000. Dans pG1, les postes annoncés sont
traduits en effectifs (M8 : valeur ajoutée non marchande réduite du coût des postes, achats intermédiaires maintenus,
emploi non marchand des sous-branches ramené exactement au nombre de postes ; la rémunération publique suit). Même
convention pour Mélenchon (10 000 enseignants L26, 10 000 soignants L29, 0,56 Md€ sur 3 Md€). Les économies non ventilées
(Le Pen P05, 20,7 Md€) restent au prorata de la consommation publique : rémunérations et achats [H, aucune indication du
programme].

Calendrier : montée linéaire en 5 ans de 2027 à 2031 (« un départ sur trois non remplacé »), sans licenciement ; les
départs naturels ne sont pas modélisés séparément (l'effectif net de la référence est inchangé par ailleurs).

| Philippe, R2 | 2028 | 2032 | 2036 | 2046 |
|---|---|---|---|---|
| Emploi non marchand, pF5 (prorata) | −54 k | −130 k | −99 k | −93 k |
| Emploi non marchand, pG1 (effectifs) | −94 k | −230 k | −202 k | −199 k |
| Dette, pF5 → pG1 | −1,6 → −1,4 | +0,7 → +1,7 | 0,0 → +1,8 | −9,8 → −4,7 |

L'écart restant à 250 000 vient des autres mesures et de la fermeture (φ = 0,25 : une partie du retour à l'équilibre
passe par l'emploi public). La dette 2046 est moins favorable : les achats publics ne sont plus coupés et l'économie
par poste est la rémunération moyenne d'un emploi non marchand du modèle (≈ 46 k€), pas 56 k€.
