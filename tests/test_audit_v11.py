"""Tests de non-régression et de cohérence de la version 1.1 (audit de novembre 2026).

1. Avec les drapeaux de la version 1.0 (AUDIT), les traductions corrigées reproduisent exactement les résultats de la
   campagne de la version 1.0 (phase7/resultats/*_synthese.csv) pour les mesures modifiées.
2. Les corrections ont le sens attendu : l'investissement hors APU n'a pas de coût pour le solde ex ante, son effet est
   proportionnel à l'additionnalité ; une recette ciblée rapporte moins que son montant annoncé ; la durée du travail
   rémunérée ne baisse pas le coût salarial unitaire à l'impact.
3. Identité de la dette : Δd = (i − g)/(1 + g) d₋₁ − sp + ajustements, ajustements négligeables.
Usage : python3 -m pytest -q tests/test_audit_v11.py  (≈ 3 min ; environnements p4 en cache requis)
"""
import pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "src"), str(R), str(R / "rapport")]
import numpy as np, pandas as pd, pytest
import m23_regimes as G, m25_programmes as P, m27_corpus as C
from simulateur import executer as X

V10 = {"hors_apu_v11": False, "recettes_v11": False, "heures_remunerees": False}
V11 = {"hors_apu_v11": True, "recettes_v11": True, "heures_remunerees": True, "niveau_hors_apu": "centrale",
       "niveau_heures": "centrale", "niveau_recettes": "centrale", "requalification": 0.0}


@pytest.fixture(scope="module")
def envs():
    env_h = G.Environnement.charger("p4", "historique")
    env = G.Environnement.charger("p4", "part_constante")
    return env_h, env, G.simuler(env, G.regime("R2"))


def _effet(envs, cand, ids, audit):
    env_h, env, ref = envs
    X.AUDIT.update(audit)
    try:
        liste, _ = C.mesures(cand, env.reference, "conforme")
        sous = [x[:3] for x in liste if x[3] in ids]
        tr = P.traduire(sous, env_h, "test", microsimulation="calcul")
    finally:
        X.AUDIT.update(V11)
    return G.evaluer(env, G.regime("R2"), P.programme(tr), ref=ref)


@pytest.mark.parametrize("cand,mid", [("melenchon", "L33"), ("melenchon", "L03"), ("melenchon", "L13"),
                                      ("philippe", "H06"), ("le_pen", "P04")])
def test_v10_reproduite(envs, cand, mid):
    e = _effet(envs, cand, [mid], V10)
    a, b = e["variante"]["trajectoire"], e["reference"]["trajectoire"]
    syn = pd.read_csv(R / "phase7" / "resultats" / f"{cand}_synthese.csv")
    s = syn[(syn.simulation == f"mesure:{mid}") & (syn.horizon == 10)].iloc[0]
    assert abs(100 * np.log(a.pib[2036] / b.pib[2036]) - s["PIB (%)"]) < 1e-6
    assert abs((a.dette_pib[2036] - b.dette_pib[2036]) - s["dette (pt PIB)"]) < 1e-6


def test_hors_apu_additionnalite(envs):
    e50 = _effet(envs, "melenchon", ["L33"], V11)
    e100 = _effet(envs, "melenchon", ["L33"], {**V11, "niveau_hors_apu": "haute"})
    d = lambda e: 100 * np.log(e["variante"]["trajectoire"].pib[2031] / e["reference"]["trajectoire"].pib[2031])  # noqa
    assert 0 < d(e50) < d(e100)
    # aucune dépense publique ex ante sans requalification
    a, b = e50["variante"]["trajectoire"], e50["reference"]["trajectoire"]
    assert a.solde_pib[2028] >= b.solde_pib[2028] - 1e-9


def test_recette_ciblee_erodee(envs):
    e10 = _effet(envs, "melenchon", ["L03"], V10)
    e11 = _effet(envs, "melenchon", ["L03"], V11)
    s = lambda e: e["variante"]["trajectoire"].recettes[2031] - e["reference"]["trajectoire"].recettes[2031]  # noqa
    assert 0 < s(e11) < s(e10)


def test_heures_cout_unitaire(envs):
    e10 = _effet(envs, "philippe", ["H06"], V10)
    e11 = _effet(envs, "philippe", ["H06"], V11)
    p = lambda e: np.log(e["variante"]["trajectoire"].pc[2029] / e["reference"]["trajectoire"].pc[2029])  # noqa
    assert p(e11) > p(e10)            # la baisse des prix de la v1.0 est réduite


def test_identite_dette(envs):
    """Dette(t) − Dette(t−1) = − solde(t) (pas d'ajustement stock-flux en projection)."""
    _, env, ref = envs
    tr = ref["trajectoire"]
    for t in range(2027, 2047):
        assert abs(tr.dette[t] - tr.dette[t - 1] + tr.solde[t]) / tr.pib_nominal[t] < 1e-6


def test_requalification_sur_part_additionnelle(envs):
    """v1.1b : sans investissement additionnel (additionnalité nulle), la requalification ne crée aucune dépense
    (la part non additionnelle est déjà dans la référence)."""
    base = {**V11, "hors_apu_additionnalite": 0.0}
    e0 = _effet(envs, "melenchon", ["L33"], base)
    e1 = _effet(envs, "melenchon", ["L33"], {**base, "requalification": 1.0})
    X.AUDIT.update({"hors_apu_additionnalite": None})
    for t in (2030, 2040):
        assert abs(e1["variante"]["trajectoire"].solde_pib[t] - e0["variante"]["trajectoire"].solde_pib[t]) < 1e-9
