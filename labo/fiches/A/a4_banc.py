"""A4 — Chocs du banc (Mésange 2017) et chocs de productivité, p8 et p9 (= p8 + options A), régimes regime_lot1("R2")
(configuration de travail) et regime("R2") (banc : taux exogènes). Écarts à la référence du même environnement, effort
figé, chocs permanents dès 2028 ; horizons 1, 5, 10, 19 ans. Sortie : resultats/a4_banc.json
Usage : python3 a4_banc.py [p9|opts-json]"""
import json, sys, importlib.util
from commun import *
import m25_programmes as P
import m30_population_active as M30
import m8_modele as M8

spec = importlib.util.spec_from_file_location("banc", str(R / "labo/banc/banc.py")); banc = importlib.util.module_from_spec(spec); spec.loader.exec_module(banc)
HOR = (1, 5, 10, 15, 19)
CHOCS = {k: banc.CHOCS[k] for k in ("conso_publique", "investissement_public", "transferts_menages", "cotisations_employeurs")}
CHOCS.update({k: banc.CHOCS_ETENDUS[k] for k in ("tva_+2pt",)})


def niveau28(dx):
    def f(mod, ex):
        b = ex.productivite if ex.productivite is not None else pd.Series(dtype=float)
        ex.productivite = pd.Series({t: float(b.get(t, 0.0)) + (dx if t == 2028 else 0.0) for t in range(2023, 2048)})
    return f


def croissance28(dx):
    def f(mod, ex):
        b = ex.productivite if ex.productivite is not None else pd.Series(dtype=float)
        ex.productivite = pd.Series({t: float(b.get(t, 0.0)) + (dx if t >= 2028 else 0.0) for t in range(2023, 2048)})
    return f


def programmes(env_h, idx):
    progs = {}
    for nom, (cur, cout) in CHOCS.items():
        stat = {"impot_revenu_M€": 0.0, "prestations_versees_M€": 0.0, "ajustement_conso_M€": 0.0} if nom in banc.CHOCS_ETENDUS else None
        tr = P.traduire(cur, env_h, nom, microsimulation="reprise", statique=stat, debuts={k: 2028 for k in cur})
        progs[nom] = (P.programme(tr), cout)
    def prog_pa(mod, ex):
        M30.poser(ex, "autres", {t: (-0.01 * float(ex.population_active[t]) if t >= 2028 else 0.0) for t in idx})
    progs["population_active_-1pct"] = (G.Programme("pa", prog_pa), None)
    progs["productivite_niveau_+1pct"] = (G.Programme("pn", niveau28(0.01)), None)
    progs["productivite_croissance_+0,1pt"] = (G.Programme("pc", croissance28(0.001)), None)
    return progs


def batterie(e, reg, progs):
    ref = G.simuler(e, reg); b = ref["trajectoire"]
    out = {}
    for nom, (prog, cout) in progs.items():
        av = G.evaluer(e, reg, prog, ref=ref)["variante"]["trajectoire"]
        part = 0.005 if cout is None else cout * 1e3 / float(b.pib_nominal[2025])
        d = {}
        for h in HOR:
            t = 2027 + h
            d[str(h)] = {"pib_pct": float(100 * np.log(av.pib[t] / b.pib[t])),
                         "pot_pct": float(100 * np.log(av.pib_potentiel[t] / b.pib_potentiel[t])),
                         "emploi_k": float(av.emploi[t] - b.emploi[t]), "emploi_pct": float(100 * np.log(av.emploi[t] / b.emploi[t])),
                         "chomage_pt": float(av.chomage[t] - b.chomage[t]), "prix_pct": float(100 * np.log(av.pc[t] / b.pc[t])),
                         "salaire_reel_pct": float(100 * np.log(av.salaire[t] / av.pc[t] / (b.salaire[t] / b.pc[t]))),
                         "dette_pt": float(av.dette_pib[t] - b.dette_pib[t]), "c_pct": float(100 * np.log(av.c[t] / b.c[t])),
                         "fbcf_pct": float(100 * np.log(av.fbcf[t] / b.fbcf[t])),
                         "Z_pt": float(100 * (av.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib_nominal[t]),
                         "multiplicateur": float((av.pib[t] / b.pib[t] - 1) / part),
                         "ecart_offre": float(av.ecart_offre[t]) if "ecart_offre" in av else None,
                         "offre_exogene": float(av.offre_exogene[t]) if "offre_exogene" in av else None}
        out[nom] = d
        print(nom, " | ".join(f"{h}:{d[str(h)]['pib_pct']:+.2f}/{d[str(h)]['emploi_k']:+.0f}k" for h in HOR), flush=True)
    return out


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "p9"
    opts = dict(M8.OPTIONS_A) if arg == "p9" else json.loads(arg)
    etiq = sys.argv[2] if len(sys.argv) > 2 else "p9"
    env_h = G.Environnement.charger("p8", "historique")
    idx = list(env("p8").reference.index)
    progs = programmes(env_h, idx)
    res = {}
    f = OUT / "a4_banc.json"
    old = json.loads(f.read_text()) if f.exists() else {}
    for rn, reg in (("lot1_R2", G.regime_lot1("R2")), ("R2_taux_exogenes", G.regime("R2"))):
        for cn, o in (("p8", None), (etiq, opts)):
            if cn == "p8" and f"p8|{rn}" in old:
                res[f"p8|{rn}"] = old[f"p8|{rn}"]; continue
            print("==", cn, rn, flush=True)
            res[f"{cn}|{rn}"] = batterie(env("p8", o), reg, progs)
    old.update(res)
    f.write_text(json.dumps(old, indent=1, ensure_ascii=False))
    print("écrit", f)
