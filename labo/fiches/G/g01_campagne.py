"""Phase G — campagne de simulations globales. Usage : g01_campagne.py <variante> [<variante> ...]
Sorties : resultats/g01_<variante>_annuel.csv (niveaux de référence + écarts annuels par programme, versionné),
resultats/g01_<variante>.pkl (trajectoires complètes, non versionné)."""
import sys, pathlib, pickle, time
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import g_commun as K
import pandas as pd
OUT = pathlib.Path(__file__).parent / "resultats"
CHG = {}
for nom in sys.argv[1:]:
    t0 = time.time(); c = K.conf(nom)
    if c["regime"] not in CHG:
        CHG[c["regime"]] = K.charger(c["regime"])
    env, reg, eff = CHG[c["regime"]]; v = K.variante_env(c); sauv = K.appliquer_spec(env, c)
    try:
        b = K.G.simuler(env, reg, effort_impose=eff, variante_env=v)["trajectoire"]
        TR = {"reference": b}; tb = K.table_annuelle(b); lignes = [tb.assign(programme="reference", type="niveau")]
        for p in K.PROGS:
            prog = K.P.programme(K.traduction(p, c))
            if c["lecture"] == "B":
                obj = K.objectif(env, reg, eff, prog, p, v, b)
                out = K.G.simuler_objectif(env, reg, prog, obj, effort_impose=eff, variante_env=v, ref_traj=b)
            else:
                out = K.G.simuler(env, reg, prog, effort_impose=eff, ref_traj=b, variante_env=v)
            a = out["trajectoire"]; TR[p] = a; ta = K.table_annuelle(a)
            lignes += [ta.assign(programme=p, type="niveau"), K.ecarts(ta, tb).assign(programme=p, type="ecart")]
            print(nom, p, f"dette 2046 {a.dette_pib[2046] - b.dette_pib[2046]:+.1f}", f"PIB {100*(a.pib[2046]/b.pib[2046]-1):+.2f} %", flush=True)
    finally:
        env.spec.clear(); env.spec.update(sauv)
    d = pd.concat(lignes).rename_axis("annee").reset_index()
    d.to_csv(OUT / f"g01_{nom}_annuel.csv", index=False, float_format="%.6g"); pickle.dump(TR, open(OUT / f"g01_{nom}.pkl", "wb"))
    print(nom, "terminé", round(time.time() - t0), "s", flush=True)
