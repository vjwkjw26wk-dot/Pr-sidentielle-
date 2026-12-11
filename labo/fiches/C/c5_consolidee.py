"""C5 — configuration consolidée pC5 (pC1 + travail_v1 + commerce_v1 + finance_v1 + calage de référence sans les
exportations) contre p13, et réduction progressive de Z (ρ, ρ/2, borne 0,5 % du PIB, Z = 0 pour les variantes).
Sorties : resultats/c5_reference.md, c5_variantes.csv/.md"""
import copy
from c_commun import *  # noqa

RHO = G.RHO_V2


def variante_Z(env, mode):
    e = copy.copy(env); e.spec = dict(env.spec); e.R = dict(env.R); e.R["exogenes"] = copy.deepcopy(env.R["exogenes"])
    if mode == "rho/2":
        e.R["exogenes"].fermeture_ecart = RHO * 0.5
    elif mode == "borne0.5":
        e.spec.update({"fermeture_variantes": "bornee", "fermeture_borne": 0.5})
    elif mode == "Z=0":
        e.spec.update({"fermeture_variantes": "aucune"})
    return e


def ref_table(env, nom):
    rows = {}
    for code in ("R0", "R2", "RD"):
        r = G.simuler(env, G.regime_central(code, "centrale")); b = r["trajectoire"]
        for t in (2026, 2031, 2036, 2046):
            rows[(nom, code, t)] = {"croissance_%": 100 * np.log(b.pib[t] / b.pib[t - 1]), "chomage": b.chomage[t],
                                    "inflation_%": 100 * np.log(b.pc[t] / b.pc[t - 1]), "dette": b.dette_pib[t],
                                    "interets_%PIB": 100 * b.interets[t] / b.pib_nominal[t],
                                    "solde_ext_%PIB": 100 * b.solde_exterieur[t] / b.pib_nominal[t], "M/PIB": b.m[t] / b.pib[t],
                                    "X/PIB": b.x[t] / b.pib[t], "FBCF/PIB": b.fbcf[t] / b.pib[t],
                                    "Z_%PIB": 100 * b.supplement_demande_fermeture[t] / b.pib[t],
                                    "residu_bouclage": residu(b)[t], "effort": float(r["effort"].get(t, 0.0))}
    return pd.DataFrame(rows).T


envs = {"p13": G.Environnement.charger("p13", "part_constante")}
envs["pC5"] = G.Environnement.charger("pC5", "part_constante")
for m in ("rho/2", "borne0.5", "Z=0"):
    envs[f"pC5 {m}"] = variante_Z(envs["pC5"], m)
ref = pd.concat([ref_table(envs["p13"], "p13"), ref_table(envs["pC5"], "pC5")])
(OUT / "c5_reference.md").write_text("# C5 — Référence p13 / pC5 (régimes R0, R2, RD, prime centrale)\n\n" + ref.round(2).to_markdown())
print(ref.round(2).to_markdown(), flush=True)
progs = programmes(); lignes = []
for nom, env in envs.items():
    reg = G.regime_central("R2", "centrale"); r = G.simuler(env, reg); b = r["trajectoire"]
    for pn, pg in progs.items():
        a = G.simuler(env, reg, pg, effort_impose=r["effort"], ref_traj=b)["trajectoire"]
        for t in (2031, 2036, 2046):
            x = indicateurs(a, b, t)
            x["part_Z_PIB_%"] = 100 * x["Zdev_%PIB"] * 0.0  # rempli plus bas
            lignes.append({"conf": nom, "variante": pn, "annee": t, **x})
    print(nom, "fait", flush=True)
df = pd.DataFrame(lignes).drop(columns="part_Z_PIB_%"); df.to_csv(OUT / "c5_variantes.csv", index=False)
L = ["# C5 — Variantes (R2 centrale, effort de la référence imposé)", ""]
for t in (2036, 2046):
    L += [f"## {t}", "", df[df.annee == t].drop(columns="annee").set_index(["variante", "conf"]).sort_index().round(2).to_markdown(), ""]
(OUT / "c5_variantes.md").write_text("\n".join(L)); print("\n".join(L))
