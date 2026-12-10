"""C4 — sensibilité des multiplicateurs de taux aux paramètres de m42_finance (pC4, Z actif), et diagnostic du mode
« niveau » (effet sur la référence). Sorties : resultats/c4_sensibilite.md|csv."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c4_chocs import *  # noqa

VARIANTES = {"central": {}, "pmc_fin_0,01": {"pmc_fin": 0.01}, "pmc_fin_0,03": {"pmc_fin": 0.03},
             "pmc_immo_0,01": {"pmc_immo": 0.01}, "psi_niveau_0": {"psi_niveau": 0.0}, "psi_niveau_0,4": {"psi_niveau": 0.4},
             "eta_eq_0": {"eta_eq": 0.0}, "eta_eq_0,15": {"eta_eq": 0.15},
             "transmission_M24": {"transmission": False, "part_obligataire_snf": 0.0},
             "mode_niveau": {"mode": "niveau"}}
CHOCS_S = ("euribor_+1pt", "oat_+1pt", "prix_immo_-10%")

if __name__ == "__main__":
    env = G.Environnement.charger("pC4", "part_constante")
    sauv = dict(F.PARAMS)
    lignes, refs = [], {}
    for nom, mod in VARIANTES.items():
        F.PARAMS.clear(); F.PARAMS.update({**sauv, **mod})
        r = G.simuler(env, regime()); b = r["trajectoire"]; refs[nom] = b
        for c in CHOCS_S:
            f, mon = chocs()[c]
            a = G.simuler(env, regime(**mon), G.Programme(c, f, c), effort_impose=r["effort"], ref_traj=b)["trajectoire"]
            for t in (2029, 2030, 2031, 2036):
                lignes.append({"variante": nom, "choc": c, "annee": t, **indic(a, b, t)})
        print(nom, flush=True)
    F.PARAMS.clear(); F.PARAMS.update(sauv)
    df = pd.DataFrame(lignes); df.to_csv(OUT4 / "c4_sensibilite.csv", index=False)
    L = ["# C4 — sensibilité (pC4, R2 centrale, Z actif)", ""]
    for c in CHOCS_S:
        d = df[df.choc == c].pivot_table(index="variante", columns="annee", values=["PIB_%", "conso_%", "fbcf_%"]).round(3)
        L += [f"## {c}", "", d.to_markdown(), ""]
    # effet du mode « niveau » sur la référence R2 (écart à la référence en mode « ecart »)
    a, b = refs["mode_niveau"], refs["central"]
    L += ["## Référence R2 : mode « niveau » − mode « ecart »", "",
          pd.DataFrame({t: {"PIB_%": 100 * np.log(a.pib[t] / b.pib[t]), "conso_%": 100 * np.log(a.c[t] / b.c[t]),
                            "fbcf_%": 100 * np.log(a.fbcf[t] / b.fbcf[t]), "chomage_pt": a.chomage[t] - b.chomage[t],
                            "Z_%PIB": 100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t],
                            "dette_pt": a.dette_pib[t] - b.dette_pib[t], "residu_pt": residu(a)[t] - residu(b)[t]}
                        for t in (2027, 2031, 2036, 2046)}).round(3).to_markdown(), ""]
    (OUT4 / "c4_sensibilite.md").write_text("\n".join(L)); print("\n".join(L))
