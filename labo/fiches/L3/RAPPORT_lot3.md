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
