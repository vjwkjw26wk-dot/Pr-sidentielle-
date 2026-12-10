"""Z2-07 (chantier Z2) — doubles comptes entre la fermeture Z et les canaux d'absorption du chantier A (cible de capital
sur la production anticipée θ_K, revenu permanent θ_C ; options M8.OPTIONS_A actives en p10-p13).
Les deux mécanismes réagissent au MÊME signal (écart de chômage au chômage structurel, en écart à la référence) :
  Zdev_t = Zdev_{t−1} + ρ OKUN g_{t−1}  ;  ĝ_t = clip(OKUN g_{t−1}, [min(0,s), max(0,s)]) → C et I cibles.
Test : choc de productivité +1 % (2027) et choc de population active +1 %, p13, 4 lectures (options A on/off × Z actif/
gelé). Si les canaux A étaient un mécanisme de retour indépendant, Z actif + A devrait converger plus vite que Z seul
SANS dépassement ; un dépassement (g change de signe) ou une Zdev qui change de signe signale la superposition de deux
intégrateurs sur le même écart. Sortie : resultats/z207_doubles_comptes.json et .md"""
import copy, json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R / "labo/fiches/Z2"), str(R / "labo/fiches/E")]
import numpy as np, pandas as pd
import m23_regimes as G, m8_modele as M8
import outils_e as O
import z202_canaux_chocs as Z

env = Z.env()
envA0 = copy.copy(env)
envA0.spec = {**env.spec, "choc_productivite": "efficience", "investissement_cible": "effective", "conso_revenu": "courant"}
base_z = float(sum(env.mod.va0) + sum(env.mod.tx0))
reg = Z.regime()
ref = G.simuler(env, reg); zref = ref["trajectoire"].supplement_demande_fermeture.to_dict()
pa_ref = env.R["exogenes"].population_active
out = {}
for nom, f, pa_fac in (("productivite_+1%", O.choc_productivite(0.01), 1.0), ("population_active_+1%", O.choc_population_active(0.01), 1.01)):
    for libA, e in (("A on", env), ("A off", envA0)):
        refA = G.simuler(e, reg)
        for libZ, zg in (("Z actif", False), ("Z gelé", True)):
            venv = Z.preparer(True, (), zref) if zg else None
            v = G.simuler(e, reg, G.Programme(nom, f), effort_impose=refA["effort"], ref_traj=refA["trajectoire"], variante_env=venv)
            a, b = refA["trajectoire"], v["trajectoire"]
            pa_b = pd.Series({t: float(pa_ref[t]) * (pa_fac if t >= 2027 else 1.0) for t in pa_ref.index})
            g = (Z.ugap(b, pa_b) - Z.ugap(a, pa_ref)).loc[2027:]
            d = {"g_pt": g, "pib_%": 100 * np.log(b.pib / a.pib).loc[2027:], "pot_%": 100 * np.log(b.pib_potentiel / a.pib_potentiel).loc[2027:],
                 "zdev_%pib": (100 * (b.supplement_demande_fermeture - a.supplement_demande_fermeture) / base_z).loc[2027:],
                 "ecart_offre_%": (b.ecart_offre if "ecart_offre" in b else pd.Series(0.0, index=b.index)).loc[2027:]}
            out[f"{nom}|{libA}|{libZ}"] = {k: {int(t): float(x) for t, x in s.items()} for k, s in d.items()}
            gg = d["g_pt"]
            print(nom, libA, libZ, "g:", " ".join(f"{t}:{gg[t]:+.2f}" for t in (2027, 2029, 2031, 2036, 2041, 2046)),
                  "| PIB-pot 2031/2046:", f"{d['pib_%'][2031]-d['pot_%'][2031]:+.2f}/{d['pib_%'][2046]-d['pot_%'][2046]:+.2f}",
                  "| Zdev 2031/2046:", f"{d['zdev_%pib'][2031]:+.2f}/{d['zdev_%pib'][2046]:+.2f}", flush=True)
OUT = pathlib.Path(__file__).parent / "resultats"
(OUT / "z207_doubles_comptes.json").write_text(json.dumps(out, indent=0))
L = ["# Z2-07 — Superposition Z / canaux du chantier A (p13)", "", "| choc | options A | Z | g 2027 | g 2029 | g 2031 | g 2036 | g 2046 | min g | max g | PIB−pot 2031 | 2046 | Zdev 2031 | 2046 |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for k, v in out.items():
    n, a_, z_ = k.split("|"); g = v["g_pt"]
    L.append(f"| {n} | {a_} | {z_} | {g[2027]:+.2f} | {g[2029]:+.2f} | {g[2031]:+.2f} | {g[2036]:+.2f} | {g[2046]:+.2f} | {min(g.values()):+.2f} | {max(g.values()):+.2f} | "
             f"{v['pib_%'][2031]-v['pot_%'][2031]:+.2f} | {v['pib_%'][2046]-v['pot_%'][2046]:+.2f} | {v['zdev_%pib'][2031]:+.2f} | {v['zdev_%pib'][2046]:+.2f} |")
(OUT / "z207_doubles_comptes.md").write_text("\n".join(L)); print("\n".join(L))
