"""Refonte v2 — critère d'arrêt (priorité 4) : faut-il recalculer les pensions de M9 sur la trajectoire de chaque scénario ?
Mesure l'écart entre la masse des pensions M9 recalculée avec les prix et salaires simulés d'une variante et ce que le
modèle en retient déjà (indexation de la masse sur les prix de l'année précédente), pour deux chocs qui déplacent fortement
prix et salaires (cotisations −16 Md€, SMIC +5 %). Seuil : 0,05 point de PIB (au-dessous : pas de développement)."""
import pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m8_reference as RF, m9_retraites as R9

env = G.Environnement.charger("p5", "part_constante"); env_h = G.Environnement.charger("p5_beta044", "historique")
reg = G.regime("R2"); ref = G.simuler(env, reg); b = ref["trajectoire"]
pens = R9.Pensions(R9.ActiviteSeniors())
B = env.mod.B
rows = []
for nom, cur in (("cotisations_-16Md", {"cotisations_employeurs": -16.0}), ("smic_+5pct", {"smic": 5.0})):
    tr = P.traduire(cur, env_h, nom, microsimulation="reprise", statique=None, debuts={k: 2028 for k in cur})
    a = G.evaluer(env, reg, P.programme(tr), ref=ref)["variante"]["trajectoire"]
    pr, sr = R9.trajectoires_m8(pens, b, env.mod.macro.p_c[B], B)
    pv, sv = R9.trajectoires_m8(pens, a, env.mod.macro.p_c[B], B)
    for t in (2032, 2037, 2046):
        m_ref = pens.masse(t, "actuelle", salaires=sr, prix=pr)[1] / 1e6
        m_var = pens.masse(t, "actuelle", salaires=sv, prix=pv)[1] / 1e6
        indexation = m_ref * (float(a.pc[t - 1]) / float(b.pc[t - 1]) - 1)       # ce que M8 retient déjà
        rows.append(dict(choc=nom, annee=t, ecart_M9_Meur=m_var - m_ref, deja_retenu_Meur=indexation,
                         non_retenu_pt_pib=100 * (m_var - m_ref - indexation) / float(a.pib_nominal[t])))
d = pd.DataFrame(rows)
print(d.round(3).to_string(index=False))
d.to_csv(pathlib.Path(__file__).parent / "resultats" / "pensions_endogenes_test.csv", index=False)
