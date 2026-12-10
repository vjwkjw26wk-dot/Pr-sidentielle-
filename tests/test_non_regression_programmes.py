"""Non-régression des résultats historiques : effets macroéconomiques 2036 des trois programmes en v4.0 (p5, R2 figé,
taux exogènes ; lecture macro de L1-04) et règle d'or D de référence (doc 38). Tolérance : 0,05 point / 5 000 emplois."""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src"), str(R), str(R / "tests"), str(R / "labo/banc"), str(R / "labo/fiches/V3"), str(R / "labo/fiches/V8"), str(R / "labo/fiches/V4"), str(R / "labo/fiches/L1")]
import pytest

ATTENDU = {"melenchon": {"PIB_pct": -2.851, "emploi_k": -682.6, "dette_pt": -15.863},
           "le_pen": {"PIB_pct": -2.473, "emploi_k": -858.3, "dette_pt": 9.564},
           "philippe": {"PIB_pct": 0.956, "emploi_k": -749.0, "dette_pt": 10.883}}


@pytest.mark.lent
def test_programmes_v40_2036():
    import m23_regimes as G, m25_programmes as P
    from v802_sensibilites import traductions
    from l104_programmes_dette import indic
    env = G.Environnement.charger("p5", "part_constante")
    trads = traductions(env, G.Environnement.charger("p5", "historique"))
    reg = G.regime("R2"); ref = G.simuler(env, reg); b = ref["trajectoire"]
    for c, att in ATTENDU.items():
        x = indic(G.simuler(env, reg, P.programme(trads[c][0]), effort_impose=ref["effort"], ref_traj=b)["trajectoire"], b, 2036)
        assert abs(x["PIB_pct"] - att["PIB_pct"]) < 0.05, (c, x)
        assert abs(x["emploi_k"] - att["emploi_k"]) < 5, (c, x)
        assert abs(x["dette_pt"] - att["dette_pt"]) < 0.05, (c, x)


@pytest.mark.lent
def test_regle_or_D_reference_doc38():
    import m23_regimes as G
    env = G.Environnement.charger("p5", "part_constante")
    b0 = G.simuler(env, G.regime("R0"))["trajectoire"]
    rec = {int(t): float(100 * b0.recettes[t] / b0.pib_nominal[t]) for t in b0.index}
    r = G.simuler(env, G.regime("RD", d_recettes_ref=rec))
    assert abs(float(r["effort"][2046]) - 15.2) < 0.1
    assert abs(float(r["trajectoire"].dette_pib[2046]) - 189.0) < 0.2
