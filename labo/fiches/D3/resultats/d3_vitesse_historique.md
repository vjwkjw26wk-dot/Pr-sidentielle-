D3 — vitesse historique de résorption de l'écart de chômage (France), pour encadrer la vitesse de rappel de Z.
Données : Eurostat une_rt_q (France, 15-74 ans, CVS, trimestriel). Le chômage structurel n'est pas observé : trois
approximations (filtre HP λ = 1600, filtre HP λ = 10 000, moyenne mobile centrée de 10 ans). Estimation AR(1) de
l'écart annuel moyen g_t = a + ρ g_{t-1} ; demi-vie = ln 0,5 / ln ρ. [E] fragile : l'écart dépend de la tendance.

|         |   rho |    se |   demi_vie_ans | annees    |   n |
|:--------|------:|------:|---------------:|:----------|----:|
| HP1600  | 0.097 | 0.182 |            0.3 | 2003-2026 |  23 |
| HP10000 | 0.536 | 0.221 |            1.1 | 2003-2026 |  23 |
| MM10ans | 0.577 | 0.202 |            1.3 | 2003-2026 |  23 |