# Lot 5 — Émulateur d'incertitude v2 (13 déc. 2026)

Script `l5_emulateur_v2.py`, résultats `resultats/l5_emulateur_v2.md`. Configuration centrale pF3, R2, 2046.

## Poids documentés (remplacent les poids arbitraires de la v1)

- ρ (vitesse de rappel de Z) : 0,10 / 0,35 / 0,55 pour ρ = 0,10 / 0,20 / 0,35, déduits des neuf estimations
  historiques de demi-vie de D5 (aucune au-delà de 7 ans, trois entre 3,5 et 7, six en deçà), avec un plancher de 0,10
  pour la transposition au modèle [H].
- Allocation de Z : 0,5 / 0,5 [H, aucune donnée].
- φ (emploi public) : 0,5 / 0,5 entre φ = 0 (niveaux, littérature) et φ = 0,25 (différences) [H].

**Ces probabilités dépendent de ces conventions : ce ne sont pas des prévisions objectives.**

## Interactions non additives (simulations jointes)

L'effet joint de ρ et de l'allocation de Z diffère de la somme des effets séparés de 2,4 à 2,5 points de dette pour
Mélenchon (environ 20 % de l'effet), de 0,8 à 1,2 point pour Philippe ; ρ × φ : 1,6 point pour Le Pen. Sur le PIB,
interactions < 0,05 point. La v2 n'additionne plus ρ et l'allocation : elle utilise la grille exacte des six
simulations jointes ; seul φ est ajouté (effet séparé), interaction mesurée ≤ 1,6 point.

## Résultats (dette 2046, écart à la référence, points de PIB)

| | central pF3 | moyenne | p10 | p90 | P(hausse) |
|---|---|---|---|---|---|
| Mélenchon | +25,3 | +31,4 | +3,0 | +48,3 | 0,92 |
| Le Pen | +22,8 | +22,0 | +16,6 | +28,2 | 1,00 |
| Philippe | −5,1 | −8,1 | −15,1 | −2,7 | 0,10 |
| Philippe (traduction alternative) | −24,1 | −27,0 | −35,3 | −20,9 | 0 |

Ordre sur la dette : Mélenchon > Le Pen > Philippe 0,81 ; Le Pen > Philippe > Mélenchon 0,10 ; Le Pen > Mélenchon >
Philippe 0,09. PIB 2046 robuste : Mélenchon −3,6 % [−3,9 ; −3,4], Le Pen −4,6 % [−4,9 ; −4,4], Philippe +2,6 %
[+2,5 ; +2,7].

## Limites

Trois dimensions seulement (les plus influentes) ; commerce, prime souveraine, élasticités de M44 et du lot 3 non
encore tirées ; pas d'émulateur statistique (krigeage) : la grille est petite. Prochaine étape : plan d'expérience
élargi aux paramètres de M44, du commerce et de la prime, émulateur par régression sur les simulations.
