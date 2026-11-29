"""Tests de la version 1.2 (audit complémentaire de novembre 2026).

1. SMIC segmenté : sens des effets (salaire moyen ↑, chômage structurel ↑), effet emploi croissant avec l'élasticité
   et avec la diffusion ; ordre de grandeur du chômage (0,3 à 2 points à 10 ans pour +15 %).
2. RSA par les effectifs : économie positive mais inférieure à une baisse de 30 % du montant, chômage en baisse
   (retours à l'emploi), économie croissante avec la part de sorties vers l'emploi qui… réduit le gain net (prime d'activité).
3. Barème à 14 tranches : rendements ordonnés modéré < central < fort ; recette nette < statique.
4. Scénarios d'emploi des 100 Md€ : à montant égal, investissement public ≥ fonctionnement en PIB à 10 ans ; transferts
   moins multiplicateurs que la dépense de fonctionnement ; aucun scénario ne crée de dette nulle.
5. Cas types RSA : le revenu disponible augmente toujours en reprenant un emploi (pas de trappe à 100 %).
Usage : python3 -m pytest -q tests/test_v12.py
"""
import pathlib, pickle, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pytest
import m23_regimes as G, m25_programmes as P
from simulateur import executer as X

BASE = dict(X.AUDIT)


@pytest.fixture(scope="module")
def envs():
    env_h = G.Environnement.charger("p4", "historique")
    env = G.Environnement.charger("p4", "part_constante")
    return env_h, env, G.simuler(env, G.regime("R2"))


def _eff(envs, liste, audit=None):
    env_h, env, ref = envs
    X.AUDIT.update(audit or {})
    try:
        tr = P.traduire(liste, env_h, "t", microsimulation="calcul")
    finally:
        X.AUDIT.clear(); X.AUDIT.update(BASE)
    e = G.evaluer(env, G.regime("R2"), P.programme(tr), ref=ref)
    return e["variante"]["trajectoire"], e["reference"]["trajectoire"], tr


def _d(a, b, col, t, log=False):
    return 100 * np.log(a[col][t] / b[col][t]) if log else a[col][t] - b[col][t]


SMIC = [("smic", 15.03, 2027)]


def test_smic_sens_et_ordre(envs):
    a, b, _ = _eff(envs, SMIC)
    assert _d(a, b, "salaire", 2031, True) > 1.5
    du = _d(a, b, "chomage", 2036)
    assert 0.3 < du < 2.0


def test_smic_elasticite_monotone(envs):
    r = [_d(*_eff(envs, SMIC, {"elasticite_smic": e})[:2], "chomage", 2036) for e in (0.3, 0.6, 1.0)]
    assert r[0] < r[1] < r[2]


def test_smic_diffusion(envs):
    lo = _eff(envs, SMIC, {"niveau_smic": "basse"}); hi = _eff(envs, SMIC, {"niveau_smic": "haute"})
    assert _d(*lo[:2], "salaire", 2031, True) < _d(*hi[:2], "salaire", 2031, True)


def test_smic_v11_plus_doux(envs):
    v11 = _eff(envs, SMIC, {"smic_v12": False}); v12 = _eff(envs, SMIC)
    assert _d(*v11[:2], "chomage", 2036) < _d(*v12[:2], "chomage", 2036)


def test_rsa_effectifs(envs):
    a, b, tr = _eff(envs, [("rsa_effectifs", 30, 2027)])
    c = tr["comportements"]["rsa_effectifs"]
    assert 0 < c["economie_nette_M€"] < 0.30 * 12_000          # économie inférieure à la baisse de 30 % de la masse
    assert c["chomage_structurel_pt"] < 0
    # l'offre de travail supplémentaire est absorbée progressivement par la demande : emploi en hausse à 10 ans
    assert _d(a, b, "emploi", 2036) > 0 and _d(a, b, "solde_pib", 2031) > 0
    lo = _eff(envs, [("rsa_effectifs", 30, 2027)], {"niveau_rsa": "basse"})[2]["comportements"]["rsa_effectifs"]
    assert lo["economie_nette_M€"] > c["economie_nette_M€"]     # moins de reprises : moins de prime d'activité versée


def test_bareme_ordonne():
    s = {v: pickle.load(open(R / "phase9" / "resultats" / f"bareme_{v}.pkl", "rb")) for v in ("modere", "central", "fort")}
    st = {v: x["centrale"]["comportements"]["bareme_ir_complet"]["statique_M€"] for v, x in s.items()}
    nt = {v: x["centrale"]["comportements"]["bareme_ir_complet"]["net_centrale_M€"] for v, x in s.items()}
    assert nt["central"] < st["central"] and nt["fort"] < st["fort"]
    assert st["modere"] < st["central"] < st["fort"]


@pytest.mark.parametrize("cle", ["scenario_fonctionnement", "scenario_transferts", "scenario_investissement_public"])
def test_scenarios_100md_coutent(envs, cle):
    # coût ex ante pour le solde ; NB : la dette en points de PIB peut baisser à long terme pour la dépense de
    # fonctionnement (hausse des prix avec taux exogènes) — c'est un résultat du modèle, discuté dans le rapport
    a, b, _ = _eff(envs, [(cle, 100 / 3, 2028), (cle, 100 / 3, 2029), (cle, 100 / 3, 2030)])
    assert _d(a, b, "solde_pib", 2029) < -0.3 and _d(a, b, "dette_pib", 2029) > -3


def test_scenarios_100md_ordre(envs):
    f = lambda k: _d(*_eff(envs, [(k, 100 / 3, 2028), (k, 100 / 3, 2029), (k, 100 / 3, 2030)])[:2], "pib", 2036, True)  # noqa
    inv, fct, trf = f("scenario_investissement_public"), f("scenario_fonctionnement"), f("scenario_transferts")
    assert inv >= fct - 1e-6 and fct > trf


def test_cas_types_rsa():
    import m28_cas_types as M
    d = M.sortie_rsa(0)["revenu disponible net de frais"].tolist()
    assert all(y > d[0] for y in d[1:]) and d == sorted(d)
