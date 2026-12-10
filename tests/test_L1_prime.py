"""Scénarios de prime souveraine (arbitrage du 10 déc. 2026) : le scénario « historique » reproduit regime_lot1 ; la dette
de référence est ordonnée aucune < centrale < haute ; les deux coefficients d'un scénario viennent de la même estimation."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))


def test_scenarios_prime():
    import m23_regimes as G
    env = G.Environnement.charger("p10", "part_constante")
    d = {sc: G.simuler(env, G.regime_central("R0", sc))["trajectoire"].dette_pib[2036] for sc in ("aucune", "centrale", "haute", "historique")}
    lot1 = G.simuler(env, G.regime_lot1("R0"))["trajectoire"].dette_pib[2036]
    assert abs(d["historique"] - lot1) < 1e-9
    assert d["aucune"] < d["centrale"] < d["haute"]
    assert G.SCENARIOS_PRIME["centrale"]["prime_solde"] == G.SCENARIOS_PRIME["haute"]["prime_solde"]
