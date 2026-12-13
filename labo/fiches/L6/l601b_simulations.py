"""Lot 6 — simulation de chaque mesure élémentaire (configuration pG1, régime R0 sans règle budgétaire : le coût
apparaît dans le solde et la dette ; politique monétaire BCE, prime de risque centrale) et évaluation M46 : coût net,
CAP, MVPF, effets macro à trois horizons, effets par décile (statique + M16 + services publics M43).
Usage : l601b_simulations.py [conf] [clé ...]"""
import sys, pathlib, pickle, time, json
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(pathlib.Path(__file__).parent)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m46_evaluation as E46
OUT = pathlib.Path(__file__).parent / "resultats"
conf = sys.argv[1] if len(sys.argv) > 1 else "pG1"
cles = sys.argv[2:]
TR = pickle.load(open(OUT / "l601_traductions.pkl", "rb"))
import m10_couplage as C, m16_distribution_dynamique as M16, m43_niveau_vie_elargi as M43
base = C.evaluer("base", None)
men = C.distribution(base, base).attrs["menages"]
nv_dec = C.distribution(base, base).set_index("decile").niveau_de_vie_moyen if "decile" in C.distribution(base, base).columns \
    else C.distribution(base, base).niveau_de_vie_moyen
env = G.Environnement.charger(conf, "part_constante")
reg = G.regime_central("R0", "centrale")
import os, copy
# L6-01 : COIN_FACTEUR=0.41 → effet de long terme du coin socio-fiscal et du SMIC relatif sur u* ×0,41 (pente de la courbe
# de salaire estimée v1.2, β = 0,044, au lieu de 0,018 Mésange) ; sorties suffixées « b »
COIN = float(os.environ.get("COIN_FACTEUR", "1"))
fres = OUT / (f"l601_resultats_{conf}.pkl" if COIN == 1 else f"l601_resultats_{conf}b.pkl")
RES = pickle.load(open(fres, "rb")) if fres.exists() else {}
b = G.simuler(env, reg)["trajectoire"]
RES["_reference"] = b
H = list(E46.CONVENTIONS["horizons"])


def deciles(cle, trad, i16, a):
    stat = pd.DataFrame(trad["distribution"]).set_index("decile").variation_euros_par_uc if trad.get("distribution") else pd.Series(0.0, index=range(1, 11))
    ec = trad["ecarts"]; ea = ec.get("emploi_additionnel", (None, None))[1]; seniors = None
    if isinstance(ea, pd.Series) and ea.abs().sum() > 0:
        aj = ec.get("ajust_prestations", (None, pd.Series(dtype=float)))[1]
        seniors = {"actifs": ea, "emploi": ea, "pensions_M": aj if isinstance(aj, pd.Series) else pd.Series(dtype=float)}
    i16 = i16 or {}
    dyn = M16.calculer(men, b, a, prix_fiscal=i16.get("prix_fiscal"), cot_employeurs=i16.get("cot_employeurs"),
                       energie=i16.get("energie"), successions_M=i16.get("successions_M", 0.0), debut=i16.get("debut", 2028),
                       energie_decile=C._profil("energie"), horizons=H, seniors=seniors, transferts=i16.get("transferts"))
    rows = []
    for t in H:
        S = M43.services_par_decile(a, b, t)
        for d in range(1, 11):
            x = dyn[t]["decile"][str(d)]
            rows.append({"annee": t, "decile": d, "statique": float(stat.get(d, 0.0)), "dynamique": x["euros_par_uc"],
                         "services": float(S.loc[d].sum()), "niveau_de_vie_base": float(nv_dec.get(d, np.nan))})
    D = pd.DataFrame(rows)
    D["total"] = D.statique + D.dynamique + D.services
    return D, {t: dyn[t]["global"] for t in H}


for cle in (cles or [k for k in TR]):
    if cle in RES:
        continue
    t0 = time.time()
    trad = TR[cle]["trad"]
    if COIN != 1:
        trad = copy.deepcopy(trad)
        mode, niv = trad["ecarts"].get("niveaux", ("dictionnaire", {}))
        niv = {k_: (v_ * COIN if k_ in ("coin_socio_fiscal", "smic_ws") else v_) for k_, v_ in (niv or {}).items()}
        trad["ecarts"]["niveaux"] = (mode, niv)
    a = G.simuler(env, reg, P.programme(trad), ref_traj=b)["trajectoire"]
    ev = E46.evaluer(a, b)
    D, glob = deciles(cle, trad, TR[cle]["m16"], a)
    RES[cle] = {"traj": a, "eval": ev, "deciles": D, "global_m16": glob}
    pickle.dump(RES, open(fres, "wb"))
    v = ev["va"][("central", 2046)]
    print(cle, f"{time.time() - t0:.0f} s | coût VA {v['cout_net_VA_M€']/1e3:.1f} Md€ CAP {v['cap_VA_M€']/1e3:.1f} "
          f"MVPF {v['mvpf']:.2f} | dette46 {ev['effets'][2046]['dette_pt']:.2f}", flush=True)
