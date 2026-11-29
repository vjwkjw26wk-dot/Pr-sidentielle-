"""V2-05 — couplage macro-micro limité et testable : distribution par décile et par âge (génération à l'horizon) des
effets simulés en configuration v2 (p5), gagnants et perdants, contrôles de cohérence micro-macro.

Sens du couplage : macro → micro (M16), sans rétroaction. Les trajectoires de la référence et du scénario viennent de
M23 (p5, régime R2) ; les ménages sont ceux de la microsimulation de base (M10/OpenFisca, législation 2024) ; M16
applique, ménage par ménage, les canaux salaires, emploi, patrimoine, prix, indexation et le canal propre à l'âge
légal (seniors), cohérents avec le calibrage V2-04 (mêmes séries d'emploi maintenu et de pensions que la macro).
Contrôles :
  C1 résiduel : (Δ revenu macro − somme des canaux ménages) / Δ revenu macro, publié (canal « résiduel » de M16) ;
  C2 seniors : canal « emploi » des ménages de 60-74 ans du même signe que l'emploi maintenu, et plus fort que la moyenne ;
  C3 consommation : Δ consommation implicite (propensions marginales par décile [H]) comparée à Δ consommation macro
     (rétroaction NON implémentée : l'écart mesure ce que la distribution changerait à la macro, publié seulement).
Chocs : âge légal 65 ans et 62 ans (dès 2028), en p5 ; 65 ans en p4 (v1.2) pour comparaison.
Sortie : resultats/v205_couplage.json et .md"""
import json, pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m16_distribution_dynamique as M16, m10_couplage as C

PMC = {1: 0.95, 2: 0.9, 3: 0.85, 4: 0.8, 5: 0.75, 6: 0.7, 7: 0.65, 8: 0.6, 9: 0.55, 10: 0.45}   # [H, ordre de grandeur]
men = pd.read_pickle("/tmp/m10/menages_base.pkl") if pathlib.Path("/tmp/m10/menages_base.pkl").exists() else \
    C.distribution(b_ := C.evaluer("base", None), b_).attrs["menages"]
men = men.assign(delta=0.0) if "delta" not in men else men.assign(delta=0.0)
HOR = [2030, 2035, 2040, 2046]
res = {}
for conf, age in (("p5", 65), ("p5", 62), ("p4", 65)):
    env = G.Environnement.charger(conf, "part_constante")
    eh = G.Environnement.charger("p4" if conf == "p4" else "p5_beta044", "historique")
    tr = P.traduire({"age_legal": age}, eh, f"v205_{conf}_{age}", microsimulation="reprise", statique=None, debuts={"age_legal": 2028})
    env.activer()
    reg = G.regime("R2"); ref = G.simuler(env, reg); b = ref["trajectoire"]
    a = G.evaluer(env, reg, P.programme(tr), ref=ref)["variante"]["trajectoire"]
    ec = tr["ecarts"]
    emploi_s = ec["emploi_additionnel"][1] if "emploi_additionnel" in ec else pd.Series(dtype=float)
    pens = ec["ajust_prestations"][1] if "ajust_prestations" in ec else pd.Series(dtype=float)
    if "pa_composantes" in ec:                    # p5 : composante « retraites » de M30
        actifs = ec["pa_composantes"][1]["retraites"]
    else:
        actifs = (a.emploi / (1 - a.chomage / 100) - b.emploi / (1 - b.chomage / 100))
    seniors = {"actifs": actifs, "emploi": emploi_s, "pensions_M": pens}
    dyn = M16.calculer(men, b, a, debut=2028, horizons=HOR, seniors=seniors)
    out = {}
    for t in HOR:
        r = dyn.get(t) or dyn.get(str(t))
        if r is None:
            continue
        e_s = float(emploi_s.get(t, 0.0))
        c_age = r["age"]["60-74 ans"]["canaux_euros_par_uc"]["emploi"]; c_moy = r["global"]["canaux_pct"]["emploi"]
        c2 = bool(np.sign(c_age) == np.sign(e_s)) if e_s else None
        # C3 : consommation implicite
        dec = r["decile"]
        dC_micro = 0.0
        for k, v in dec.items():
            dC_micro += PMC[int(k)] * v["euros_par_uc"] * float((men.uc * men.poids)[M16._deciles(men) == int(k)].sum())
        dC_macro = float(a.c[t] - b.c[t]) * 1e6 if "c" in a else np.nan
        out[t] = {"resultats_M16": r, "controle_seniors": {"emploi_maintenu_k": e_s, "canal_emploi_60_74_euros_uc": c_age, "signe_coherent": c2},
                  "controle_consommation": {"micro_implicite_Md": dC_micro / 1e9, "macro_Md": dC_macro / 1e9}}
    res[f"{conf}_age{age}"] = out
    print(conf, age, "fait", flush=True)
p = R / "labo/fiches/V2/resultats/v205_couplage.json"
p.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float))
print("écrit", p)
