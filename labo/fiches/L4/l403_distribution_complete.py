"""Lot 4 : effets complets des programmes par décile — directs (mesures : microsimulation statique M10 et transferts
hors microsimulation) et indirects (économie : salaires, emploi, revenus du patrimoine, prix, indexation ; M16 appliqué
aux ménages de la microsimulation de base), plus services publics reçus (M43).
Usage : l403_distribution_complete.py fichier_trajectoires.pkl conf"""
import sys, pathlib, pickle, json
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd
import m10_couplage as C, m16_distribution_dynamique as M16, m43_niveau_vie_elargi as M43
fichier, conf = sys.argv[1], sys.argv[2]
T = pickle.load(open(fichier, "rb"))
tr = pickle.load(open("/tmp/trads.pkl", "rb"))
base = C.evaluer("base", None)
men = C.distribution(base, base).attrs["menages"]
b = T[(conf, "reference")]
rows, coh = [], []
for pn in ("melenchon", "le_pen", "philippe"):
    a = T[(conf, pn)]
    i16 = tr[pn][1]["info"]["m16"]
    ec = tr[pn][0]["ecarts"]
    ea = ec.get("emploi_additionnel", (None, None))[1]
    seniors = None
    if ea is not None and isinstance(ea, pd.Series) and ea.abs().sum() > 0:
        # approximation : actifs seniors = emploi additionnel (pas d'entrée au chômage) ; pensions : ajustement des
        # prestations de la traduction (M€ courants) [A, faute de l'information « seniors » dans la traduction en cache]
        aj = ec.get("ajust_prestations", (None, pd.Series(dtype=float)))[1]
        seniors = {"actifs": ea, "emploi": ea, "pensions_M": aj if isinstance(aj, pd.Series) else pd.Series(dtype=float)}
    heures = None
    f37 = RAC / "labo/fiches/L8/resultats/l807_traj.pkl"
    if pn == "philippe" and conf in ("pG2", "pG2b") and f37.exists():
        # P0 (13 déc. 2026) : part du salaire due aux 37 heures (Philippe − Philippe sans 37 h, pG2, R2) attribuée aux
        # seuls salariés couverts (M48, couverture 0,5 cohérente avec la traduction macroéconomique)
        import m48_temps_travail as M48
        s37 = pickle.load(open(f37, "rb"))["sans37h"]
        cv = M48.couverture(0.5)
        sc = cv["salaires_couverts_men"]; sc.index = sc.index.astype(men.index.dtype)
        heures = {"dlw": {t: float(np.log(a.salaire[t] / s37.salaire[t])) for t in a.index}, "salaires_couverts": sc}
    dyn = M16.calculer(men, b, a, prix_fiscal=i16.get("prix_fiscal"), cot_employeurs=i16["cot_employeurs"],
                       energie=i16.get("energie"), successions_M=i16["successions_M"], debut=i16["debut"],
                       energie_decile=C._profil("energie"), horizons=[2030, 2036, 2046], seniors=seniors,
                       transferts=i16.get("transferts"), heures=heures)
    di = tr[pn][0]["distribution"]
    if not di and pn == "philippe":
        # L4-01 : microsimulation statique de Philippe (l404, mêmes conventions que les deux autres programmes)
        di = json.load(open(pathlib.Path(__file__).parent / "resultats" / "l404_philippe_statique.json"))["distribution"]
    stat = pd.DataFrame(di).set_index("decile") if di else None
    for t, o in dyn.items():
        coh.append({"programme": pn, "annee": t, **o["global"]["coherence"], **{f"canal_{k}_pct": v for k, v in o["global"]["canaux_pct"].items()}})
        S = M43.services_par_decile(a, b, t)
        for d in range(1, 11):
            x = o["decile"][str(d)]
            ch = x["canaux_euros_par_uc"]
            direct_micro = float(stat.loc[d, "variation_euros_par_uc"]) if stat is not None else np.nan
            directs = {k: v for k, v in ch.items() if k in ("direct", "transferts", "successions")}
            indirects = {k: v for k, v in ch.items() if k not in directs}
            rows.append({"programme": pn, "annee": t, "decile": d,
                         "direct_microsimulation": direct_micro, "direct_autres": sum(directs.values()),
                         **{f"indirect_{k}": v for k, v in indirects.items()},
                         "indirect_total": sum(indirects.values()),
                         "services_publics": float(S.loc[d].sum())})
D = pd.DataFrame(rows)
D["total_elargi"] = D.direct_microsimulation.fillna(0) + D.direct_autres + D.indirect_total + D.services_publics
OUT = pathlib.Path(__file__).parent / "resultats"
D.to_csv(OUT / f"l403_distribution_{conf}.csv", index=False)
pd.DataFrame(coh).to_csv(OUT / f"l403_coherence_{conf}.csv", index=False)
pd.set_option("display.width", 250)
print(pd.DataFrame(coh).round(2).to_string())
print(D[D.annee == 2036].pivot(index="decile", columns="programme", values=["direct_microsimulation", "direct_autres", "indirect_total", "services_publics", "total_elargi"]).round(0).to_string())
