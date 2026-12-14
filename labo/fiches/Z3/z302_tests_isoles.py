"""Mandat Z3 — tests isolés de transmission nominale vers la dette. Environnement : architecture B de Z2 avec ν = 0
(pG2, R2 à effort central imposé, ρ = 0, fermeture en écart désactivée, γ = −0,66, κ = 0,10, β fixé), pour que la
fermeture ne réagisse pas aux chocs.
Chaque test ne modifie qu'un élément ; écart à la référence de mêmes réglages ; décomposition z301.
T1a poussée salariale (+0,5 %/an 2027-2036) avec taux figés (régime monétaire exogène, sans prime) ;
T1b même choc, régime monétaire central (BCE poids 0,2 + prime souveraine 2SLS) ;
T1c même choc, variante de contrôle « Fisher » (OAT +1 pour 1 l'écart d'inflation française) — borne, non estimée ;
T2  taux de refinancement de l'État +1 pt (court et long) dès 2027, sans autre changement (crédits privés inchangés) ;
T3  T2 avec durée de vie de la dette 4 / 7 / 10 ans (chacun contre sa propre référence) ;
T4  T1a avec indexation des prestations k = 1 (actuel), 0,5, 0 sur l'écart de prix à la référence."""
import sys, pathlib, copy
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/Z3")]
import numpy as np, pandas as pd
import m23_regimes as G, m8_modele as M8
from z301_decomposition_dette import decomposer, resume
OUT = pathlib.Path(__file__).parent / "resultats"
env = G.Environnement.charger("pG2", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); central = r["trajectoire"]; EFF = r["effort"]
BETA0 = 0.018288146274586883
def vB(mod, ex):
    ex.fermeture_offre = 0.0; ex.kappa_prix = 0.10; M8.E.PHILLIPS = -0.0066
    M8.SPEC["beta_ws_fixe"] = BETA0; M8.SPEC["convergence_nu"] = 0.0
SAUV_FV = env.spec.get("fermeture_variantes"); env.spec["fermeture_variantes"] = "aucune"
b = G.simuler(env, reg, effort_impose=EFF, variante_env=vB)["trajectoire"]
PERM = len(sys.argv) > 1 and sys.argv[1] == "permanent"
CH = pd.Series({t: 0.005 for t in range(2027, 2047 if PERM else 2037)})   # poussée salariale (log/an)
def prog_salaire(k=1.0, ref=None):
    def f(mod, ex):
        vB(mod, ex)
        ex.choc_salaire = CH.copy()
        if k != 1.0:
            ex._pc_reference = ref.pc.copy(); M8.SPEC["indexation_prestations_k"] = k
    return G.Programme("poussee_salariale", f, "poussee_salariale")
def reg_mon(**kw):
    rg = copy.deepcopy(reg)
    for k, v in kw.items():
        setattr(rg.monetaire, k, v)
    return rg
CLS = type(env.mod); ORIG = CLS._charge_cohortes
def taux_plus(delta):
    def f(self, t, niv, ex, pc, A, deficit=None):
        if t >= 2027:
            tl, tc = ex.taux_long, ex.taux_court
            ex.taux_long = tl.copy(); ex.taux_long[t] = float(tl.get(t, tl.iloc[-1])) + delta
            if tc is not None and t in tc.index:
                ex.taux_court = tc.copy(); ex.taux_court[t] = float(tc[t]) + delta
            try:
                return ORIG(self, t, niv, ex, pc, A, deficit)
            finally:
                ex.taux_long, ex.taux_court = tl, tc
        return ORIG(self, t, niv, ex, pc, A, deficit)
    return f
rows = []
def note(nom, a, bb, extra=None):
    out, g = decomposer(a, bb)
    s = resume(out)
    for t in (2036, 2046):
        rows.append({"test": nom, "annee": t, "dette_pt": a.dette_pib[t] - bb.dette_pib[t], "ref_dette": bb.dette_pib[t],
                     "prix_conso_%": 100 * np.log(a.pc[t] / bb.pc[t]), "PIB_reel_%": 100 * np.log(a.pib[t] / bb.pib[t]),
                     "PIB_nominal_%": 100 * np.log(a.pib_nominal[t] / bb.pib_nominal[t]), "OAT_pt": a.mon_oat[t] - bb.mon_oat[t],
                     "taux_apparent_pt": a.taux_apparent[t] - bb.taux_apparent[t], "interets_pt_PIB": 100 * (a.interets[t] / a.pib_nominal[t] - bb.interets[t] / bb.pib_nominal[t]),
                     "prestations_hors_ARE_%": 100 * np.log((a.prestations[t] - a.fp_are[t]) / (bb.prestations[t] - bb.fp_are[t])),
                     **({k: v for k, v in s.items()} if t == 2046 else {}), **(extra or {})})
    pd.DataFrame(rows).to_csv(OUT / "z302_tests.csv", index=False); print(nom, round(a.dette_pib[2046] - bb.dette_pib[2046], 2), flush=True)
def _sim(rg, prog=None, ref=None):
    return G.simuler(env, rg, prog, effort_impose=EFF, ref_traj=ref, variante_env=vB)["trajectoire"]
def reg_fige(ref):
    """Taux figés au chemin de `ref` : écart de taux directeur (réaction de la BCE de la référence) et écart souverain
    (prime de niveau de la référence) imposés comme chocs ; Bund, OAT et crédits privés en découlent à l'identique."""
    ix = [t for t in ref.index if t >= 2027]
    return reg_mon(type="exogene", prime="aucune", chocs_directeur={t: float(ref.mon_ecart_directeur[t]) for t in ix},
                   chocs_ecart_souverain={t: float(ref.mon_ecart_souverain[t]) for t in ix})
sim = lambda rg, prog=None, ref=None: G.simuler(env, rg, prog, effort_impose=EFF, ref_traj=ref, variante_env=vB)["trajectoire"]  # noqa: E731
ctl = sim(reg_fige(b), G.Programme("ctl", vB, "ctl"), b)
assert float((ctl.mon_oat - b.mon_oat).loc[2027:].abs().max()) < 1e-9 and abs(ctl.dette_pib[2046] - b.dette_pib[2046]) < 1e-3, "gel des taux non conforme"
note("T1a_salaire_taux_figes", sim(reg_fige(b), prog_salaire(), b), b)
note("T1b_salaire_regime_central", sim(reg, prog_salaire(), b), b)
note("T1c_salaire_fisher", sim(reg_mon(fisher=True), prog_salaire(), b), b)
if PERM:
    for k in (0.5, 0.0):
        note(f"T4_salaire_taux_figes_indexation_{k}", sim(reg_fige(b), prog_salaire(k, b), b), b)
    pd.DataFrame(rows).to_csv(OUT / "z302_tests_choc_permanent.csv", index=False)
    sys.exit(0)
CLS._charge_cohortes = taux_plus(1.0)
try:
    note("T2_taux_refinancement_+1", sim(reg_fige(b), G.Programme("taux", vB, "taux"), b), b)
finally:
    CLS._charge_cohortes = ORIG
for duree in (4.0, 7.0, 10.0):
    sauv = M8.DUREE_VIE_DETTE; M8.DUREE_VIE_DETTE = duree
    if hasattr(env.mod, "_pf0"):
        del env.mod._pf0
    try:
        rd = G.simuler(env, reg, effort_impose=EFF, variante_env=vB)["trajectoire"]
        CLS._charge_cohortes = taux_plus(1.0)
        a = sim(reg_fige(rd), G.Programme("taux", vB, "taux"), rd)
        CLS._charge_cohortes = ORIG
        note(f"T3_taux_+1_duree_{int(duree)}", a, rd, {"ref_dette_duree": rd.dette_pib[2046]})
    finally:
        CLS._charge_cohortes = ORIG; M8.DUREE_VIE_DETTE = sauv
        if hasattr(env.mod, "_pf0"):
            del env.mod._pf0
for k in (0.5, 0.0):
    note(f"T4_salaire_taux_figes_indexation_{k}", sim(reg_fige(b), prog_salaire(k, b), b), b)
env.spec["fermeture_variantes"] = SAUV_FV
b2 = G.simuler(env, reg)["trajectoire"]; assert abs(b2.dette_pib[2046] - central.dette_pib[2046]) < 1e-6, "référence centrale non reproduite"
print("référence reproduite")
