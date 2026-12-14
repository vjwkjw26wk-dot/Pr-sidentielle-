"""Empreinte de non-régression de la configuration analytique A1 (gelée le 14 déc. 2026).
Usage : g05_empreinte_A1.py generer | comparer. Comparer échoue (code 1) si un écart relatif dépasse 1e-9."""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import g_commun as K
F = pathlib.Path(__file__).parent / "empreinte_A1.json"
COLS = ("pib", "pib_nominal", "pc", "emploi", "chomage", "salaire", "rdb", "solde_pib", "dette_pib", "recettes", "depenses", "supplement_demande_fermeture")
ANS = (2027, 2031, 2036, 2041, 2046)
def calculer():
    env, reg, eff = K.charger(); c = K.conf("A1"); v = K.variante_env(c); sauv = K.appliquer_spec(env, c)
    try:
        b = K.G.simuler(env, reg, effort_impose=eff, variante_env=v)["trajectoire"]; out = {"reference": b}
        for p in K.PROGS:
            out[p] = K.G.simuler(env, reg, K.P.programme(K.traduction(p, c)), effort_impose=eff, ref_traj=b, variante_env=v)["trajectoire"]
    finally:
        env.spec.clear(); env.spec.update(sauv)
    return {k: {col: {str(t): float(x[col][t]) for t in ANS} for col in COLS} for k, x in out.items()}
if __name__ == "__main__":
    e = calculer()
    if sys.argv[1] == "generer":
        json.dump({"configuration": K.A1, "valeurs": e}, open(F, "w"), indent=1); print("empreinte A1 écrite")
    else:
        r = json.load(open(F))["valeurs"]; m = max(abs(e[k][c][t] - r[k][c][t]) / max(1e-12, abs(r[k][c][t])) for k in r for c in r[k] for t in r[k][c])
        print({"ecart_relatif_max": m}); sys.exit(0 if m < 1e-9 else 1)
