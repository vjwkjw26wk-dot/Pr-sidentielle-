"""Chantier B — simulation de la référence (regime_lot1) pour une configuration et un jeu de corrections, enregistrée en
CSV (resultats/traj_<conf>_<corrections>_<regime>.csv) pour les comparaisons (b_ecart_commission.py).

Usage : python3 b_simuler.py p7 oat+lambda+tc [R0]
Corrections (toutes désactivées par défaut dans le code partagé ; chacune entre dans la clé du cache de la référence,
donc la référence est recalibrée, ≈ 4 min) :
  oat    : m8_reference.OAT_LOT1_HISTORIQUE = True  (taux longs observés 2023-2025 présents dans la trajectoire lot1)
  lambda : m8_modele.SPEC["dette_lambda"] = "observe" (λ de M17 estimé sur la charge D41 publiée 2023-2025)
  tc     : m8_reference.TAUX_COURT_OBSERVE = True   (Euribor observé ≤ 2025, moyenne 2026, puis dernier mois)
  postes : m8_reference.POSTES_2026_PROLONGES = True (autres dépenses et calage des dépenses de 2025 reconduits en 2026)
  points : m9_retraites.PART_REGIMES_POINTS = 0,28 (régimes en points : pension à la liquidation indexée sur les prix)
  origine : aucune correction.
Un seul environnement par processus (les options de m8_reference ne sont pas remises à zéro par Environnement.charger)."""
import pathlib, sys, time
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R / "tests")]
import pandas as pd
import m8_modele as M8
import m8_reference as RF
import m23_regimes as G

OUT = pathlib.Path(__file__).parent / "resultats"
CORRECTIONS = ("oat", "lambda", "tc", "postes", "points")


class _Options:
    """Active les corrections pendant le chargement (Environnement.charger remet TRAJECTOIRE_OAT à « gel » mais pas ces
    options) ; la clé SPEC reste dans env.spec (réactivée à chaque simulation par Environnement.activer)."""

    def __init__(self, corr):
        self.corr = set(corr)
        assert self.corr <= set(CORRECTIONS), corr

    def __enter__(self):
        if "lambda" in self.corr:
            M8.SPEC["dette_lambda"] = "observe"
        RF.OAT_LOT1_HISTORIQUE = "oat" in self.corr
        RF.TAUX_COURT_OBSERVE = "tc" in self.corr
        RF.POSTES_2026_PROLONGES = "postes" in self.corr
        import m9_retraites as R9
        R9.PART_REGIMES_POINTS = R9.PART_REGIMES_POINTS_DEFAUT if "points" in self.corr else 0.0

    def __exit__(self, *a):
        RF.OAT_LOT1_HISTORIQUE = RF.TAUX_COURT_OBSERVE = RF.POSTES_2026_PROLONGES = False
        return False


def corrections(code):
    return [] if code in ("origine", "", None) else code.split("+")


def simuler(conf="p7", code="origine", regime="R0"):
    with _Options(corrections(code)):
        env = G.Environnement.charger(conf, "part_constante")
    # « R0exo » : mêmes règles budgétaires, taux exogènes (pas de règle BCE ni de prime souveraine endogène)
    reg = G.regime(regime[:-3]) if regime.endswith("exo") else G.regime_lot1(regime)
    r = G.simuler(env, reg)["trajectoire"]
    ex = env.R["exogenes"]
    for k in ("recettes", "depenses", "dette"):
        r["calage_" + k] = pd.Series({t: float(ex.calage[k].get(t, float("nan"))) for t in r.index})
    r["lambda_m17"] = float(env.mod._pf0.lam) if hasattr(env.mod, "_pf0") else float("nan")
    r["oat_exogene"] = pd.Series({t: float(ex.taux_long.get(t, ex.taux_long.iloc[-1])) for t in r.index})
    if env.R.get("pensions"):
        r["pensions_m9"] = pd.Series({t: v[0] for t, v in env.R["pensions"].items()}).reindex(r.index)
        r["retraites_m9"] = pd.Series({t: v[1] for t, v in env.R["pensions"].items()}).reindex(r.index)
    return env, r


if __name__ == "__main__":
    conf, code = (sys.argv[1:] + ["p7", "origine"])[:2]
    reg = sys.argv[3] if len(sys.argv) > 3 else "R0"
    t0 = time.time()
    env, r = simuler(conf, code, reg)
    OUT.mkdir(exist_ok=True)
    r.to_csv(OUT / f"traj_{conf}_{code}_{reg}.csv")
    print(f"{conf} {code} {reg} : {time.time() - t0:.0f} s ; λ = {r.lambda_m17.iloc[0]:.4f} ; dette 2036 = {r.dette_pib[2036]:.2f}")
