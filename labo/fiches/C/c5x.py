from c_commun import *  # noqa
env = G.Environnement.charger("pC5x", "part_constante")
for code in ("R0", "R2"):
    b = G.simuler(env, G.regime_central(code, "centrale"))["trajectoire"]
    print(code, {t: (round(b.dette_pib[t], 1), round(100 * b.solde_exterieur[t] / b.pib_nominal[t], 1), round(b.m[t] / b.pib[t], 2), round(b.x[t] / b.pib[t], 2), round(b.fbcf[t] / b.pib[t], 2), round(b.chomage[t], 1)) for t in (2036, 2046)})
reg = G.regime_central("R2", "centrale"); r = G.simuler(env, reg); b = r["trajectoire"]; pr = programmes()
for p in ("melenchon", "le_pen", "philippe", "productivite_+1%", "population_active_-1%"):
    a = G.simuler(env, reg, pr[p], effort_impose=r["effort"], ref_traj=b)["trajectoire"]
    print(p, {k: round(v, 2) for k, v in indicateurs(a, b, 2046).items()})
