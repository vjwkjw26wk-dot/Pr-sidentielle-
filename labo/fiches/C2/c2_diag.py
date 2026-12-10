"""C2 — diagnostic rapide : choc de population active, Z neutralisé, avec / sans travail_v1 (environnement pC1)."""
import sys, time
from c2_commun import *  # noqa
t0 = time.time()
env = environnement("pC1")
print("env", round(time.time() - t0), flush=True)
chocs = {k: CHOCS[k] for k in sys.argv[1:]} if len(sys.argv) > 1 else {"population_active_-1%": CHOCS["population_active_-1%"]}
for mec in ((), ("travail_v1",)):
    for z in ("aucune", "z"):
        configurer(env, mec, z)
        b, out = evaluer_chocs(env, chocs)
        for nom, a in out.items():
            rows = {t: profil(env, a, b, t) for t in (2028, 2032, 2037, 2046)}
            print(f"== {nom} mec={mec} Z={z}  {time.time()-t0:.0f}s")
            print(pd.DataFrame(rows).round(3).to_string())
        print("ref 2046 u, u*, infl", round(b.chomage[2046], 2), round(ustar(env, b)[2046], 2), round(100*np.log(b.pc[2046]/b.pc[2045]), 2), flush=True)
