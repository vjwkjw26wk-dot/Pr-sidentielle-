"""Chantier E — test de falsification de la reprise de simulation (lot 0, REPRISE_CALAGE / _NOMS_REPRISE).

Contre-hypothèse : un état de la simulation n'est pas capturé par `points` (variable locale hors _NOMS_REPRISE,
attribut du modèle hors _ATTRS_REPRISE, état de module) ; le calage avec reprise diffère alors du calage complet pour une
configuration autre que p5 (seule configuration contrôlée par labo/reference/l0_reprise_calage.py).

Test : pour une configuration chargée (exogènes calibrées en cache), comparer
  (a) la simulation complète B+1..T ;
  (b) la simulation jusqu'à t0 avec capture de l'état, puis reprise de t0+1 à T ;
  (c) usage du calage : reprise à t0 avec des exogènes dont le terme de calage de l'année t0+1 est perturbé, contre la
      simulation complète avec la même perturbation.
Écart relatif maximal sur toutes les colonnes numériques. Usage : python3 e01_reprise.py p8 [p4 ...]
"""
import copy, json, pathlib, sys, time
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src")]
import numpy as np, pandas as pd
import m23_regimes as G


def ecart(a, b):
    cols = [c for c in a.columns if c in b.columns and np.issubdtype(a[c].dtype, np.number)]
    idx = [i for i in a.index if i in b.index]
    out, ou = 0.0, None
    for c in cols:
        x, y = a.loc[idx, c].astype(float), b.loc[idx, c].astype(float)
        d = float(((x - y).abs() / max(float(x.abs().max()), 1e-12)).max())
        if d > out:
            out, ou = d, c
    return out, ou


def tester(conf, t0s=(2025, 2026, 2030)):
    env = G.Environnement.charger(conf, "part_constante")
    res = {}
    with G.configuration_active(env):
        mod = env.mod
        ex = copy.deepcopy(env.R["exogenes"])
        ans = env.annees
        full = mod.simuler(ans, ex)
        for t0 in t0s:
            pts = {t0: None}
            mod.simuler([a for a in ans if a <= t0], ex, points=pts)
            rep = mod.simuler(ans, ex, reprise=pts[t0])
            e_b = ecart(full.loc[full.index > t0], rep.loc[rep.index > t0])
            # (c) perturbation du calage de t0 + 1 (usage du calage)
            ex2 = copy.deepcopy(ex)
            for k in ("investissement", "c", "prix", "emploi"):
                s = ex2.calage[k].copy(); s[t0 + 1] = float(s.get(t0 + 1, 0.0)) + 0.01; ex2.calage[k] = s
            full2 = mod.simuler([a for a in ans if a <= t0 + 3], ex2)
            rep2 = mod.simuler([a for a in ans if a <= t0 + 3], ex2, reprise=pts[t0])
            e_c = ecart(full2.loc[full2.index > t0], rep2.loc[rep2.index > t0])
            sens = ecart(full.loc[(full.index > t0) & (full.index <= t0 + 3)], full2.loc[full2.index > t0])
            res[t0] = {"reprise_meme_exogenes": e_b, "reprise_calage_perturbe": e_c, "controle_sensibilite_perturbation": sens}
    return res


if __name__ == "__main__":
    out = {}
    for conf in sys.argv[1:] or ["p8"]:
        t = time.time()
        out[conf] = tester(conf)
        out[conf]["duree_s"] = round(time.time() - t, 1)
        print(conf, json.dumps(out[conf], indent=1, default=str), flush=True)
    p = R / "labo" / "fiches" / "E" / "resultats" / ("e01_reprise_" + "_".join(sys.argv[1:] or ["p8"]) + ".json")
    p.write_text(json.dumps(out, indent=1, default=str))
