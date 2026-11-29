"""IMM-RT-04 — Effet de composition sur la productivité : canal M8 utilisé (TFP) et facteur 1/(1 − α).

m29 transmet niveau_t = log(1 + s·(ē − 1)) (productivité moyenne PAR TÊTE, s = part des nouveaux emplois) dans
`Exogenes.productivite` (incréments annuels). Dans M8 :
  - demande de travail (l. 945-947) : dn −= productivite ; cible ECM + cum_prod → cohérent avec une productivité
    par tête (plus de têtes pour la même production) ;
  - PIB potentiel (l. 1109-1113) : base_f = ln Q*(K, N*) + cum_prod → cum_prod est traité comme une PGF
    neutre au sens de Hicks. Avec un capital qui s'ajuste (K/Y constant à long terme), log(Y/N) varie de
    cum_prod/(1 − α) (Cobb-Douglas comme CES normalisée au point de base, π0 = α = 0,35), et non de cum_prod.
  L'effet de composition correct (travail en unités d'efficience, N·ē) donne log(Y/N) = log ē à long terme.
Conséquence : l'effet de composition négatif sur le PIB potentiel est amplifié d'un facteur 1/(1 − 0,35) ≈ 1,54
quand le capital s'est ajusté. Test exécuté : ampleur sur un scénario +100 000 entrées/an (env. factice).
Test à exécuter par la Confrontation (M8 requis) : choc productivite = x permanent ; mesurer Δlog(PIB/emploi) à
20 ans ; si ≈ x/(1 − α) l'amplification est confirmée.
"""
import numpy as np
from commun import M, transmettre, proportionnel

ALPHA = 0.35
sc = M.Scenario("plus100", entrees=proportionnel(100))
ex = transmettre(sc)
cum = ex.productivite.cumsum()
r = M.resultats(sc, range(2022, 2048))
print("année  s(part emplois)  ē      niveau(log)  cum_prod   M8 LT=cum/(1−α)  écart (pts de PIB)")
for t in (2032, 2037, 2042, 2047):
    s = r.emplois[t] / (31_000 * 0.93 + r.emplois[t])
    niv = np.log(1 + s * (r.efficacite[t] - 1))
    print(f"{t}  {s:.4f}          {r.efficacite[t]:.3f}  {niv:+.5f}     {cum[t]:+.5f}   {cum[t]/(1-ALPHA):+.5f}"
          f"         {100*(cum[t]/(1-ALPHA)-cum[t]):+.3f}")
# part marchande : si tous les nouveaux emplois sont marchands (≈ 78 % de l'emploi), la baisse de productivité
# par tête des branches marchandes (où M8 applique `productivite` dans la demande de travail) est sous-estimée
s_tot = r.emplois[2047] / (31_000 * 0.93 + r.emplois[2047])
s_m = r.emplois[2047] / (0.78 * 31_000 * 0.93 + r.emplois[2047])
print(f"2047 : s total {s_tot:.4f} ; s marchand {s_m:.4f} (rapport {s_m/s_tot:.2f}) → demande de travail des branches"
      " marchandes sous-corrigée d'autant")
