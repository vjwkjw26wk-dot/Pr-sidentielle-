"""Tests Z6 : traductions révisées de u* (aucune simulation complète ; vérifie les contributions par mesure)."""
import sys, pathlib
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C"), str(RAC / "labo/fiches/Z6")]
from c_commun import traductions
import m8_modele as M8
from z6_commun import reviser, composition_smic, PAR_MD_ACTUEL
TR = {p: traductions()[p][0] for p in ("melenchon", "le_pen", "philippe")}
BETA = 0.018288146274586883
def ustar(tr, t=2040):
    ec = tr["ecarts"]; ub = float(ec["chomage_structurel"][1][t]) if "chomage_structurel" in ec else 0.0
    niv = ec.get("niveaux", (None, {}))[1]
    g = lambda k: float(niv[k][t]) if k in niv and hasattr(niv[k], "index") else float(niv.get(k, 0.0))
    return ub + (g("coin_socio_fiscal") + g("smic_ws")) / BETA, ub, {k: g(k) for k in niv}
def test():
    m0 = TR["melenchon"]; comp = float(composition_smic(m0)[2040])
    assert abs(comp - 1.0115) < 0.01
    assert abs(ustar(m0)[0] - 2.24) < 0.02                       # traduction historique intacte
    u, ub, niv = ustar(reviser("melenchon", "centrale", m0))
    assert niv.get("smic_ws", 0.0) == 0.0 and abs(u - 1.32) < 0.02  # composition 1,01 + coût du travail 0,26 + AC 0,05
    assert abs(ustar(reviser("melenchon", "basse", m0))[0] - 0.51) < 0.02
    assert abs(ustar(reviser("melenchon", "haute", m0))[0] - 2.32) < 0.03
    p0 = TR["philippe"]
    assert abs(ustar(reviser("philippe", "centrale", p0))[0] - 50 * 73.8 / 211 * 0.024) < 0.01
    assert abs(ustar(reviser("philippe", "basse", p0))[0] + 0.279) < 0.01
    assert abs(ustar(reviser("le_pen", "centrale", TR["le_pen"]))[0]) < 1e-9
    assert abs(PAR_MD_ACTUEL - 0.0484) < 0.001
    print("test_z6 : OK")
if __name__ == "__main__":
    test()
