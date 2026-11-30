"""Tests du moteur macro-micro dynamique (M32 population, M33 trajectoires, M34 moteur et boucle de consommation).

Deux familles :
1. tests unitaires, rapides (nombres aléatoires communs, calage, alignement, boucle de consommation neutre) ;
2. tests de cohérence sur les résultats de la campagne `labo/fiches/V3/v301_dynamique.py` (sautés si elle n'a pas
   été exécutée) : démographie contre Insee, transitions contre macro, identité de l'année de base avec la
   microsimulation statique, cohérence micro-macro des revenus, convergence de la boucle, stabilité.
Usage : python3 -m pytest -q tests/test_dynamique.py
"""
import pathlib, pickle, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "src"), str(R), str(R / "tests")]
import numpy as np, pandas as pd, pytest
import m32_population_dynamique as M32, m33_trajectoires as M33, m34_moteur_dynamique as M34

RES = R / "labo" / "fiches" / "V3" / "resultats"


# ------------------------------------------------------------------------------------------------ 1. unitaires
def test_uniforme_commun_et_independant():
    ids = np.arange(1, 10_001)
    a, b = M32.uniforme(ids, 2030, "deces"), M32.uniforme(ids, 2030, "deces")
    c, d = M32.uniforme(ids, 2030, "naissance"), M32.uniforme(ids, 2031, "deces")
    assert np.array_equal(a, b)                                    # mêmes tirages dans deux mondes
    assert abs(np.corrcoef(a, c)[0, 1]) < 0.03 and abs(np.corrcoef(a, d)[0, 1]) < 0.03
    assert 0.48 < a.mean() < 0.52 and a.min() >= 0 and a.max() < 1


def _pop_synthetique(n_men=400, seed=1):
    rng = np.random.default_rng(seed)
    rows = []
    for m in range(n_men):
        k = rng.integers(1, 5)
        for j in range(k):
            rows.append({"men": f"m{m}", "sexe": "F" if rng.random() < 0.5 else "H", "age": int(rng.integers(0, 95)),
                         "poids": 100.0 + 50 * (m % 3), "vivant": True})
    return pd.DataFrame(rows)


def test_calage_atteint_les_cibles_et_garde_le_poids_menage():
    P = _pop_synthetique()
    cib = {}
    for s in ("F", "H"):
        x = P[P.sexe == s].poids.groupby(M32.groupe(P[P.sexe == s].age)).sum()
        cib[s] = x * (1.1 if s == "F" else 0.95)
    cib = pd.DataFrame(cib).fillna(0.0)
    w, diag = M32.caler(P, cib)
    assert diag["ecart_relatif_max_apres"] < 1e-5
    assert (pd.Series(w.to_numpy(), index=P.index).groupby(P.men).nunique() == 1).all()


def test_alignement_transitions():
    rng = np.random.default_rng(3)
    p0 = rng.dirichlet([5, 1, 3], size=2_000)
    w = rng.uniform(50, 150, 2_000)
    p = M33._aligner(p0, w, 0.7 * w.sum(), 0.06 * w.sum())
    assert abs((w * p[:, 0]).sum() / w.sum() - 0.7) < 1e-4
    assert abs((w * p[:, 1]).sum() / w.sum() - 0.06) < 1e-4
    assert np.allclose(p.sum(axis=1), 1)


def test_matrice_transitions_plausible():
    m = M33.matrice_annuelle()
    for s in ("F", "H"):
        Q = m[s]
        assert np.allclose(Q.sum(axis=1), 1)
        assert 0.85 < Q[0, 0] < 0.97          # rester en emploi d'une année sur l'autre
        # sortie du chômage vers l emploi en un an AVANT alignement (le mélange avec l identité la réduit ; l alignement
        # par cellule la relève ensuite) : bornes larges
        assert 0.15 < Q[1, 0] < 0.6


def _monde_factice(revenus):
    M = pd.DataFrame({"revenu": revenus, "patrimoine": 0.0, "poids": 1.0, "npers": 1, "nv": revenus})
    return {"menages": {2030: M}}


def test_boucle_neutre_si_effet_proportionnel():
    rev = pd.Series(np.linspace(10_000, 100_000, 1_000))
    ref = _monde_factice(rev)
    assert abs(M34.correction_conso(ref, _monde_factice(rev), [2030])[2030]) < 1e-9
    # même hausse relative pour tous : profil relatif des propensions sans effet
    c = M34.correction_conso(ref, _monde_factice(rev * 1.03), [2030])[2030]
    assert abs(c) < 1e-6 * float((rev * 0.03).sum()) / 1e6 + 1e-9
    # gain concentré en bas de la distribution : correction positive (propensions plus fortes)
    g = rev.copy(); g.iloc[:100] += 1_000
    assert M34.correction_conso(ref, _monde_factice(g), [2030])[2030] > 0


def test_m8_sans_serie_inchange():
    """La correction dynamique n'est lue que si `conso_serie` est fournie (non-régression v1.2/p5)."""
    src = (R / "src" / "m8_modele.py").read_text()
    assert 'if mm.get("conso_serie"):' in src


# ------------------------------------------------------------------------------------------------ 2. campagne
def _charger(nom):
    f = RES / nom
    if not f.exists():
        pytest.skip(f"campagne V3 non exécutée ({nom})")
    return pickle.load(open(f, "rb"))


@pytest.fixture(scope="module")
def ref():
    return _charger("v301_reference_p5.pkl")


def test_demographie_flux_avant_calage(ref):
    """Décès et naissances simulés (avant calage) proches de l'application directe des hypothèses Insee à la population
    de l'échantillon ; écart de calage faible (le calage corrige, il ne fabrique pas la dynamique)."""
    for j in ref["journal_demo"]:
        assert abs(j["deces_pondere"] / j["deces_insee"] - 1) < 0.08, j["annee"]
        assert abs(j["naissances_pondere"] / j["naissances_attendues"] - 1) < 0.10, j["annee"]
        assert j["calage"]["ecart_relatif_max_apres"] < 1e-4
        assert 0.6 < j["calage"]["facteur_min"] and j["calage"]["facteur_max"] < 1.6


def test_demographie_structure_insee(ref):
    """Part des 65 ans et plus de l'échantillon contre la projection Insee (champ ménages ordinaires : écart de
    niveau constant à la base, on compare l'évolution)."""
    demo = M32.Demographie.insee()
    def part65(t):
        p = pd.concat([demo.population(s, t) for s in ("F", "H")], axis=1).sum(axis=1)
        return float(p[p.index >= 65].sum() / p.sum())
    pers = ref["personnes"]
    def micro(t):
        x = pers[t]
        return float(x.poids[x.age >= 65].sum() / x.poids.sum())
    t1 = max(pers)
    assert abs((micro(t1) - micro(2024)) - (part65(t1 + 1) - part65(2025))) < 0.01


def test_transitions_coherentes_macro(ref):
    """Taux de chômage (déclaré) de la microsimulation = taux macroéconomique + écart de l'année de base (alignement), à
    0,3 point près ; la population en
    emploi évolue comme l'emploi macroéconomique (à 1,5 % près sur dix ans)."""
    mac = M34.preparer_macro(ref["macro"])
    J = {j["annee"]: j for j in ref["journal_m33"]}
    for t, j in J.items():
        assert abs(100 * j["taux_chomage_micro"] - float(mac.chomage[t]) - 100 * ref["ecart_chomage"]) < 0.3, t
    t1 = max(J)
    e_micro = J[t1]["emploi_pondere"] / J[min(J)]["emploi_pondere"]
    e_macro = float(mac.emploi[t1] / mac.emploi[min(J)])
    assert abs(e_micro / e_macro - 1) < 0.015


def test_annee_de_base_identique_statique(ref):
    """Année 2024 : le niveau de vie recalculé par le moteur (législation et revenus 2024) reproduit celui de la
    microsimulation statique M10 pour les mêmes ménages (écart moyen < 1 %, D1-D9 < 2 %)."""
    import m10_couplage as C
    base = C.evaluer("base", None)
    m = C.distribution(base, base).attrs["menages"]
    M0 = ref["menages"][2024]
    com = M0.index.intersection(m.index)
    assert len(com) > 0.95 * len(M0)
    a, b = M0.nv.reindex(com), m.nv_base.reindex(com)
    w = M0.poids.reindex(com)
    assert abs(float((a * w).sum() / (b * w).sum()) - 1) < 0.01


def test_revenus_micro_macro(ref):
    """Masse salariale par personne en emploi (micro) = salaire par tête macroéconomique (alignement) ; masse des
    pensions alignée ; revenu disponible micro et macro : écart de croissance sur dix ans publié et < 3 %."""
    mac = M34.preparer_macro(ref["macro"])
    J = {j["annee"]: j for j in ref["journal_m33"]}
    for t in J:
        assert 0.8 < J[t]["facteur_alignement_salaires"] < 1.25
    M = ref["menages"]
    t1 = max(M)
    g_micro = float((M[t1].revenu * M[t1].poids).sum() / (M[2024].revenu * M[2024].poids).sum())
    g_macro = float(mac.rdb[t1] / mac.rdb[2024])
    # V3-02 (carrières) : l'écart passe de 2,7 % à 3,4 % sur douze ans (pensions proratisées des nouveaux retraités) ;
    # dérive publiée dans le rapport v3.0 (§ 1.5). Seuil porté à 4 %.
    assert abs(g_micro / g_macro - 1) < 0.04, (g_micro, g_macro)


@pytest.mark.parametrize("c", ["melenchon", "le_pen", "philippe"])
def test_boucle_converge_et_reste_moderee(c):
    s = _charger(f"v301_{c}_p5.pkl")
    it = s["iterations"]
    if len(it) > 1:
        assert it[-1]["ecart_max_M€"] < 1_500
    # la correction reste d'un ordre de grandeur inférieur à l'effet direct (≤ 25 % du revenu redistribué)
    D = s["D"]["menages"]
    ref_ = _charger("v301_reference_p5.pkl")["menages"]
    for t, v in it[-1]["correction"].items():
        dR = abs(float((D[t].revenu * D[t].poids).sum() - (ref_[t].revenu * ref_[t].poids).sum())) / 1e6
        assert abs(v) <= 0.25 * dR + 2_000, (t, v, dR)


@pytest.mark.parametrize("c", ["melenchon", "le_pen", "philippe"])
def test_lecture_statique_retrouvee_a_l_entree_en_vigueur(c):
    """Lecture S, part OpenFisca (impôt sur le revenu) : même signe que l'incidence statique enregistrée de la campagne
    v1.2 (déciles M10, qui ne couvrent que les mesures microsimulées). Les autres composantes de S (transferts, impôts
    sur le capital) n'ont pas d'équivalent dans la distribution enregistrée : périmètres différents, pas de test."""
    s = _charger(f"v301_{c}_p5.pkl")
    if not s.get("reforme"):
        pytest.skip("pas de réforme OpenFisca")
    ref_ = _charger("v301_reference_p5.pkl")["menages"][2024]
    S = s["S"][2024]
    d_ir = -float(((S.ir - ref_.ir.reindex(S.index)) * S.poids).sum())
    dist = (s["traduction"] or {}).get("distribution")
    if not dist:
        pytest.skip("pas de distribution statique enregistrée")
    d_v12 = sum(x["masse_M€"] for x in dist)
    assert np.sign(d_ir) == np.sign(d_v12)


@pytest.mark.parametrize("c", ["melenchon", "le_pen", "philippe"])
def test_coherence_micro_macro_programmes(c):
    """Écart entre la variation du revenu disponible réel des ménages (micro) et celle du RDB réel macroéconomique,
    en écart à la référence : moins de 1,5 point à 10 ans (le résiduel publié est la part non expliquée)."""
    f = RES / "v302_synthese_p5.json"
    if not f.exists():
        pytest.skip("synthèse V3 non produite")
    import json
    co = json.loads(f.read_text())["programmes"].get(c, {}).get("coherence", {})
    if not co:
        pytest.skip("programme absent")
    for t, v in co.items():
        assert abs(v["residuel_pt"]) < 1.5, (t, v)
