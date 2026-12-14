"""Phase G — niveau de vie par groupe (âge et catégorie sociale de la personne de référence, configuration familiale),
A1 et variantes : effet statique (m10, traduction ; Philippe : RSA −30 %, convention L4-01) + effet dynamique M16.
Les retraités : statique « Retraités » + dynamique « Retraités et inactifs » (libellés M10 / M16 différents, approximation).
Fiabilité : le contrôle micro/macro de g07 s'applique (niveaux de Mélenchon non publiables)."""
import sys, pathlib, pickle
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import g_commun as K
import numpy as np, pandas as pd
import m10_couplage as C, m16_distribution_dynamique as M16
from c_commun import traductions
OUT = pathlib.Path(__file__).parent / "resultats"
INFO = {p: traductions()[p][1]["info"] for p in K.PROGS}
base = C.evaluer("base", None); men = C.distribution(base, base).attrs["menages"]
STAT = {p: K.TRD0[p]["groupes"] for p in K.PROGS}
STAT["philippe"] = C.groupes(C.distribution(base, base, extra=C.extra_prestation("rsa", 0.70)).attrs["menages"]) \
    if "menages" in C.distribution(base, base, extra=C.extra_prestation("rsa", 0.70)).attrs else None
if STAT["philippe"] is None:
    STAT["philippe"] = C.groupes(C.distribution(base, base, extra=C.extra_prestation("rsa", 0.70)))
MAP_CSP = {"Retraités et inactifs": "Retraités"}
rows = []
for v in sys.argv[1:] or ["A1"]:
    TR = pickle.load(open(OUT / f"g01_{v}.pkl", "rb")); b = TR["reference"]
    for p in K.PROGS:
        trad = K.traduction(p, K.conf(v)); a = TR[p]; i16 = INFO[p]["m16"] or {}
        ec = trad["ecarts"]; ea = ec.get("emploi_additionnel", (None, None))[1]; seniors = None
        if isinstance(ea, pd.Series) and ea.abs().sum() > 0:
            aj = ec.get("ajust_prestations", (None, pd.Series(dtype=float)))[1]
            seniors = {"actifs": ea, "emploi": ea, "pensions_M": aj if isinstance(aj, pd.Series) else pd.Series(dtype=float)}
        dyn = M16.calculer(men, b, a, prix_fiscal=i16.get("prix_fiscal"), cot_employeurs=i16.get("cot_employeurs"), energie=i16.get("energie"),
                           successions_M=i16.get("successions_M", 0.0), debut=i16.get("debut", 2028), energie_decile=C._profil("energie"),
                           horizons=(2031, 2036), seniors=seniors, transferts=i16.get("transferts"))
        for t in (2031, 2036):
            for dim in ("age", "csp", "famille", "statut"):
                for g, x in dyn[t][dim].items():
                    gs = MAP_CSP.get(g, g) if dim == "csp" else g
                    st = (STAT[p].get(dim, {}) or {}).get(gs, {}) if dim != "statut" else {}
                    rows.append({"variante": v, "programme": p, "annee": t, "dimension": dim, "groupe": g, "poids": x["poids"],
                                 "statique_%": st.get("variation_pct", np.nan if dim == "statut" else 0.0), "dynamique_%": x["pct"],
                                 "total_%": x["pct"] + (st.get("variation_pct", 0.0) if dim != "statut" else np.nan)})
        print(v, p, flush=True)
pd.DataFrame(rows).to_csv(OUT / f"g07b_groupes_{'_'.join(sys.argv[1:]) or 'A1'}.csv", index=False, float_format="%.4g")
