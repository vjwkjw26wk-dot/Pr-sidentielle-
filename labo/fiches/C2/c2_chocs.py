"""C2 — validation (a) : chocs simples en pC1 / pC2, Z actif et neutralisé ; part de l'écart g = (u − u*) − (u − u*)_réf
résorbée à 10 et 20 ans ; profils aux horizons 1, 5, 10, 19 ans comparés à Mésange 2017. Sorties : resultats/c2_chocs.*"""
import pickle, time
from c2_commun import *  # noqa
import m25_programmes as P
t0 = time.time()
tr_cot = pickle.load(open(OUT2 / "traduction_cotisations.pkl", "rb"))     # −16 Md€ de cotisations employeurs dès 2027
chocs = dict(CHOCS)
chocs["cotisations_-1ptPIB"] = P.programme(tr_cot)
H = {1: 2027, 5: 2031, 10: 2036, 19: 2045, 20: 2046}
lignes = []
for conf in ("pC1", "pC2"):
    env = environnement(conf)
    base_mec = tuple(env.spec.get("mecanismes", ()))
    for z in ("z", "aucune"):
        configurer(env, base_mec, z)
        b, out = evaluer_chocs(env, chocs)
        norm = {k: 1.0 for k in chocs}
        norm["cotisations_-1ptPIB"] = 1 / (16e3 / float(b.pib_nominal[2025]) * 100)   # pour 1 pt de PIB ex ante
        for nom, a in out.items():
            prof = {h: profil(env, a, b, t) for h, t in H.items()}
            gs = pd.Series({t: profil(env, a, b, t)["g_pt"] for t in range(2027, 2047)})
            pic = gs.abs().idxmax()
            for h, t in H.items():
                d = {k: (v * norm[nom] if k in ("PIB_%", "chomage_pt", "emploi_k", "prix_%", "ustar_pt", "g_pt", "Zdev_%PIB") else v) for k, v in prof[h].items()}
                lignes.append({"conf": conf, "Z": z, "choc": nom, "horizon": h, "annee": t, **d,
                               "g_pic": gs[pic] * norm[nom], "annee_pic": pic,
                               "resorbe_%": 100 * (1 - gs[t] / gs[pic]) if abs(gs[pic]) > 1e-6 else np.nan})
        print(conf, z, f"{time.time() - t0:.0f} s", flush=True)
df = pd.DataFrame(lignes)
df.to_csv(OUT2 / "c2_chocs.csv", index=False)
L = ["# C2 — chocs simples (écart à la référence du même monde, R2 centrale, effort de la référence imposé)", "",
     "Cotisations : normalisé pour 1 pt de PIB ex ante (comme le banc) ; autres chocs : tels que définis dans c_commun.", ""]
for nom in chocs:
    L += [f"## {nom}", ""]
    s = df[df.choc == nom].set_index(["conf", "Z", "horizon"])[["PIB_%", "emploi_k", "chomage_pt", "ustar_pt", "g_pt", "prix_%", "salaire_reel_%", "solde_ext_pt", "dette_pt", "Zdev_%PIB", "resorbe_%"]]
    L += [s.round(2).to_markdown(), ""]
    if nom in MESANGE:
        L += ["Mésange 2017 (1, 5, 10, 19 ans) : " + "; ".join(f"{k} {v}" for k, v in MESANGE[nom].items()), ""]
(OUT2 / "c2_chocs.md").write_text("\n".join(L)); print("\n".join(L))
