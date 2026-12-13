"""AUD-11 / robustesse — matrice homogène : pour chaque configuration, SA référence (R2) et ses variantes (Z endogène
et Z figé), niveaux et écarts ; contribution de Z = écart(endogène) − écart(figé) ; identité comptable (résidu S12) ;
contrôle de reproductibilité de la référence. Configurations : pG2 (publiée), pH1 (Z 100 % consommation dans le
vecteur réel), pH2 (pH1 sans fiscalité directe sur Z) ; et β = 0,044 (suffixe _b). Expérimental, non publié."""
import sys, pathlib, pickle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
OUT = pathlib.Path(__file__).parent / "resultats"
progs = programmes(); P3 = ["melenchon", "le_pen", "philippe"]
rows, TR = [], {}
for conf in ("pG2", "pH1", "pH2", "pG2_b", "pH1_b", "pH2_b"):
    env = G.Environnement.charger(conf, "part_constante"); reg = G.regime_central("R2", "centrale")
    r = G.simuler(env, reg); b = r["trajectoire"]
    out = {"reference": b}
    for ferm in ("endogene", "figee"):
        sauv = env.spec.get("fermeture_variantes")
        if ferm == "figee":
            env.spec["fermeture_variantes"] = "aucune"
        for p in P3:
            out[(p, ferm)] = G.simuler(env, reg, progs[p], effort_impose=r["effort"], ref_traj=b)["trajectoire"]
        if sauv is None:
            env.spec.pop("fermeture_variantes", None)
        else:
            env.spec["fermeture_variantes"] = sauv
    b2 = G.simuler(env, reg)["trajectoire"]; assert float((b2.dette - b.dette).abs().max()) < 1e-6
    TR[conf] = out
    for t in (2030, 2036, 2046):
        base = {"conf": conf, "annee": t, "ref_dette": b.dette_pib[t], "ref_PIB_Md2015": b.pib[t] / 1e3,
                "ref_Z_%PIB": 100 * b.supplement_demande_fermeture[t] / b.pib[t], "ref_taux_epargne": b.taux_epargne[t],
                "ref_chomage": b.chomage[t], "ref_solde_ext": 100 * b.solde_exterieur[t] / b.pib_nominal[t],
                "ref_residu_s12": residu_s12(b)[t]}
        for p in P3:
            ae, af = out[(p, "endogene")], out[(p, "figee")]
            base.update({f"{p}_dette_ecart": ae.dette_pib[t] - b.dette_pib[t], f"{p}_dette_niveau": ae.dette_pib[t],
                         f"{p}_PIB_%": 100 * np.log(ae.pib[t] / b.pib[t]),
                         f"{p}_dette_ecart_Zfige": af.dette_pib[t] - b.dette_pib[t],
                         f"{p}_contribution_Z": (ae.dette_pib[t] - b.dette_pib[t]) - (af.dette_pib[t] - b.dette_pib[t]),
                         f"{p}_residu_ecart": residu_s12(ae)[t] - residu_s12(b)[t]})
        g = {p: base[f"{p}_dette_ecart"] for p in P3}; y = {p: base[f"{p}_PIB_%"] for p in P3}
        base["classement_dette"] = " > ".join(sorted(P3, key=lambda p: -g[p]))
        base["classement_PIB"] = " > ".join(sorted(P3, key=lambda p: -y[p]))
        rows.append(base)
    pd.DataFrame(rows).to_csv(OUT / "a207_matrice.csv", index=False)
    pickle.dump(TR, open(OUT / "a207_traj.pkl", "wb"))
    print(conf, "fait", flush=True)
