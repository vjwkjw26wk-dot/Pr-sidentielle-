"""Configuration p10 (corrections des finances publiques, 10 déc. 2026) : charge d'intérêts proche du publié, pas de fuite
des options vers les autres configurations."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))


def test_p10_interets_et_isolation():
    import m23_regimes as G
    import m8_modele as M8
    import m9_retraites as R9
    import m8_reference as RF
    env = G.Environnement.charger("p10", "part_constante")
    r = G.simuler(env, G.regime("R0"))["trajectoire"]
    assert abs(100 * r.interets[2025] / r.pib_nominal[2025] - 2.20) < 0.2     # D41 consolidé publié 2025 : 2,20 %
    assert abs(100 * r.interets[2026] / r.pib_nominal[2026] - 2.6) < 0.2      # PLF 2027 : ≈ 2,6 %
    G.Environnement.charger("p8", "part_constante")
    assert "dette_lambda" not in M8.SPEC and R9.PART_REGIMES_POINTS == 0.0 and not RF.OAT_LOT1_HISTORIQUE
