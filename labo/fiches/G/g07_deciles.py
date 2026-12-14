"""Phase G — distribution par décile sous A1 (et variantes, sans nouvelle simulation macro).
Méthode du lot 6 (labo/fiches/L6/l601b_simulations.deciles) : effet statique (microsimulation M10, traduction) + effet
dynamique M16 (canaux salaires, emploi, patrimoine, prix, indexation) calculé sur les trajectoires A1 de g01 ; services
publics M43 publiés à part. Contrôle de fiabilité : résidu M16 (écart somme des canaux / RDB macroéconomique)."""
import sys, pathlib, pickle, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import g_commun as K
import numpy as np, pandas as pd
import m10_couplage as C, m16_distribution_dynamique as M16, m43_niveau_vie_elargi as M43
from c_commun import traductions
OUT = pathlib.Path(__file__).parent / "resultats"
INFO = {p: traductions()[p][1]["info"] for p in K.PROGS}
base = C.evaluer("base", None); dist0 = C.distribution(base, base)
men = dist0.attrs["menages"]; nv_dec = dist0.set_index("decile").niveau_de_vie_moyen if "decile" in dist0.columns else dist0.niveau_de_vie_moyen
H = (2031, 2036, 2046)
rows, glob = [], {}
for v in sys.argv[1:] or ["A1"]:
    TR = pickle.load(open(OUT / f"g01_{v}.pkl", "rb")); b = TR["reference"]
    for p in K.PROGS:
        trad = K.traduction(p, K.conf(v if v in K.VARIANTES else "A1")); a = TR[p]; i16 = INFO[p]["m16"] or {}
        dist = trad["distribution"]
        if dist is None and p == "philippe":      # statique de Philippe : microsimulation L4-01 (RSA), mêmes conventions
            dist = json.load(open(K.RAC / "labo/fiches/L4/resultats/l404_philippe_statique.json"))["distribution"]
        stat = pd.DataFrame(dist).set_index("decile").variation_euros_par_uc
        ec = trad["ecarts"]; ea = ec.get("emploi_additionnel", (None, None))[1]; seniors = None
        if isinstance(ea, pd.Series) and ea.abs().sum() > 0:
            aj = ec.get("ajust_prestations", (None, pd.Series(dtype=float)))[1]
            seniors = {"actifs": ea, "emploi": ea, "pensions_M": aj if isinstance(aj, pd.Series) else pd.Series(dtype=float)}
        dyn = M16.calculer(men, b, a, prix_fiscal=i16.get("prix_fiscal"), cot_employeurs=i16.get("cot_employeurs"), energie=i16.get("energie"),
                           successions_M=i16.get("successions_M", 0.0), debut=i16.get("debut", 2028), energie_decile=C._profil("energie"),
                           horizons=H, seniors=seniors, transferts=i16.get("transferts"))
        for t in H:
            S = M43.services_par_decile(a, b, t); glob[(v, p, t)] = dyn[t]["global"]
            for d in range(1, 11):
                x = dyn[t]["decile"][str(d)]; nv = float(nv_dec.get(d, np.nan))
                rows.append({"variante": v, "programme": p, "annee": t, "decile": d, "niveau_de_vie_base": nv, "statique_€uc": float(stat.get(d, 0.0)),
                             "dynamique_€uc": x["euros_par_uc"], "services_€uc": float(S.loc[d].sum()),
                             "niveau_de_vie_%": 100 * (float(stat.get(d, 0.0)) + x["euros_par_uc"]) / nv})
        print(v, p, {t: round(float(np.mean([r["niveau_de_vie_%"] for r in rows if r["variante"] == v and r["programme"] == p and r["annee"] == t])), 2) for t in H}, flush=True)
D = pd.DataFrame(rows); D.to_csv(OUT / f"g07_deciles_{'_'.join(sys.argv[1:]) or 'A1'}.csv", index=False, float_format="%.4g")
json.dump({f"{k[0]}|{k[1]}|{k[2]}": {kk: (float(vv) if np.isscalar(vv) else str(vv)) for kk, vv in g.items()} for k, g in glob.items()},
          open(OUT / f"g07_global_{'_'.join(sys.argv[1:]) or 'A1'}.json", "w"), indent=1)
