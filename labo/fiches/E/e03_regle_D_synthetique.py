"""Chantier E — tests de falsification de la règle d'or D (m23.AppliqueurBudgetaire._regle_or_D) sur données
synthétiques : on exécute le code réel de la règle, année par année, sur une économie fictive dont on contrôle l'écart
de production, le PIB et le solde. Aucune simulation de M8 (quelques millisecondes).

Contre-hypothèses testées
 E-A1  la clause de récession dure « au plus d_clause_max années consécutives » : faux si la clause se réarme après
       une seule année hors clause alors que la récession conjoncturelle persiste (n_clause remis à 0) ;
 E-A2  l'effort reporté « ne se perd pas » : faux si le rattrapage est écrêté par d_plafond_effort alors que le report
       est diminué du rattrapage entier ;
 E-A3  le rattrapage se fait « sur 3 ans » à chaque épisode : faux au 2e épisode (report_init reste None : setdefault
       sur une clé existante), le report décroît alors géométriquement (1/3 par an) ;
 E-A4  le report n'est pas un double compte : faux si, dans une économie où le solde répond à l'effort, la règle
       (intégrale de l'écart) rattrape déjà seule l'effort non réalisé, et le report s'y ajoute (dépassement de la cible).

Usage : python3 e03_regle_D_synthetique.py  → resultats/e03_regle_D.json
"""
from __future__ import annotations

import json
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[3]
if str(R / "src") not in sys.path:
    sys.path.insert(0, str(R / "src"))

import m23_regimes as G


def appliqueur(**kw):
    """Appliqueur réduit à l'état utilisé par _regle_or_D (le constructeur demande un modèle M8)."""
    base = dict(type="regle_or_D", parts=dict(G.CLES_REGLE_D["central"]), d_fbcf_pib=0.0, d_amelioration=0.0,
                d_recettes_ref=None)
    base.update(kw)
    app = G.AppliqueurBudgetaire.__new__(G.AppliqueurBudgetaire)
    app.r = G.RegleBudgetaire(**base)
    app.e, app.journal = {}, {}
    return app


def ligne(a, gap, pib, scn_aj, dette=100.0, eps=0.5, pibn0=3.0e6, dep=1.5e6):
    """Année fictive : C1 jamais contraignante (dépenses constantes en euros, PIB nominal en hausse), dette décroissante
    (pas de frein C3), FBCF nulle (solde courant net = solde). solde = scn_ajusté + ε·écart."""
    pibn = pibn0 * 1.03 ** (a - 2020)
    return {"annee": a, "pib_nominal": pibn, "pc": 1.0, "solde_pib": scn_aj + eps * gap, "ecart_production": gap,
            "recettes": 0.45 * pibn, "depenses": dep, "interets": 0.0, "pib_potentiel": pib * 1.0, "dette_pib": dette - 0.1 * (a - 2020),
            "pib": pib}


def derouler(app, scenario, annees=range(2024, 2047), plante=None):
    """scenario(a, e) -> (gap, pib, scn_aj) pour l'année a ; `e` = effort de l'année a (plante avec rétroaction)."""
    res, infos = [], {}
    for t in annees:
        if t >= app.r.debut:
            e, info = app._regle_or_D(t, res)
        else:
            e, info = 0.0, {}
        app.e[t] = e
        infos[t] = info
        gap, pib, scn = scenario(t, e)
        res.append(ligne(t, gap, pib, scn))
    return app.e, infos


# ----------------------------------------------------------------------------------------------- E-A1 : clause réarmée
def test_a1():
    """Récession conjoncturelle persistante à partir de 2028 (PIB −0,5 %/an, écart −2) et écart C2 élevé : la spécification
    (« deux ans au plus ») autorise 2 années de clause ; on compte les années de clause 2029-2040."""
    def sc(a, e):
        if a <= 2026:
            return 0.0, 100.0, -3.0                                       # cible C2 = −3 (solde de 2026)
        if a < 2028:
            return 0.0, 100.0, -4.0                                       # écart C2 = 1 pt : Δe au plafond
        return -2.0, 100.0 * 0.995 ** (a - 2027), -4.0
    app = appliqueur()
    e, infos = derouler(app, sc, range(2024, 2041))
    clause = [t for t, i in infos.items() if i.get("recession")]
    return {"annees_clause": clause, "nb_clause": len(clause), "nb_autorise_specification": app.r.d_clause_max,
            "effort_2040": e[2040], "effort_sans_clause_2040": derouler(appliqueur(d_clause_max=0), sc, range(2024, 2041))[0][2040]}


# --------------------------------------------------------------------------------------- E-A2 : report perdu (plafond)
def test_a2():
    """Écart C2 élevé (Δe au plafond) ; un épisode de récession de 2 ans (2030-2031) puis reprise : l'effort reporté
    (1,6 pt) doit être rattrapé ; avec un écart exogène, l'effort final doit égaler celui de la règle sans clause."""
    def sc(a, e):
        if a <= 2026:
            return 0.0, 100.0, -3.0
        if a in (2029, 2030):
            return -2.0 - (a - 2029) * 1.5, 100.0 - (a - 2028), -5.0     # chute de l'écart de 2 puis 1,5 pt, PIB en baisse
        return (-0.5 if a > 2030 else 0.0), 100.0 + 0.3 * (a - 2030), -5.0
    e1, i1 = derouler(appliqueur(), sc)
    e0, _ = derouler(appliqueur(d_clause_max=0), sc)
    report_max = max(i.get("report_effort", 0.0) for i in i1.values())
    return {"effort_2046_avec_clause": e1[2046], "effort_2046_sans_clause": e0[2046], "perte": e0[2046] - e1[2046],
            "report_maximal": report_max, "report_final": i1[2046].get("report_effort"),
            "clause": [t for t, i in i1.items() if i.get("recession")]}


# --------------------------------------------------------------------------- E-A3 : 2e épisode non rattrapé sur 3 ans
def test_a3():
    """Écart C2 modéré (Δe = 0,24 < plafond, pas d'écrêtage) ; deux épisodes de récession (2029-2030 et 2037-2038)."""
    def sc(a, e):
        if a <= 2026:
            return 0.0, 100.0, 0.0                                        # cible C2 = 0
        rec = a in (2029, 2030, 2037, 2038)
        if rec:
            k = (a - 2029) if a < 2035 else (a - 2037)
            return -2.0 - 1.5 * k, 100.0 - (k + 1), -0.3 - 0.5 * (-2.0 - 1.5 * k) * 0     # scn_aj fixé à −0,3
        return -0.5, 100.0, -0.3
    app = appliqueur()
    e, infos = derouler(app, sc)
    rep = {t: round(i.get("report_effort", 0.0), 4) for t, i in infos.items() if i}
    return {"report_par_annee": rep, "report_3_ans_apres_episode_1": rep.get(2034), "report_3_ans_apres_episode_2": rep.get(2042),
            "report_fin": rep.get(2046)}


# ------------------------------------------------------------------------------ E-A4 : double compte avec la rétroaction
def test_a4(kappa=0.6):
    """Plante avec rétroaction : scn_ajusté_t = −3 + κ·e_t ; cible C2 = −3 (d_amelioration = 0) jusqu'à 2029, puis
    récession conjoncturelle 2030-2031. Sans report, la règle (intégrale) rattrape seule l'effort non réalisé ; le report
    s'y ajoute. Indicateur : dépassement maximal de la cible (scn_ajusté − cible) après la clause, et effort maximal."""
    def sc_fact(chute):
        def sc(a, e):
            if a <= 2025:
                return 0.0, 100.0, -3.0
            base = -3.0 - (0.6 if a >= 2027 else 0.0) - (0.6 if a >= 2028 else 0.0)   # dégradation structurelle à combler
            if chute and a in (2030, 2031):
                return -2.0 - 1.5 * (a - 2030), 100.0 - (a - 2029), base + kappa * e
            return -0.5, 100.0, base + kappa * e
        return sc

    def run(app):
        e, infos = derouler(app, sc_fact(True))
        dep = {t: -i["ecart_c2"] for t, i in infos.items() if i and t >= 2033}
        return e, infos, max(dep.values())

    e_r, i_r, dep_r = run(appliqueur())
    # contrôle : même règle, report neutralisé (remis à 0 à chaque année) — sans modifier src/
    app_s = appliqueur()
    orig = app_s._regle_or_D
    def sans_report(t, res):
        out = orig(t, res)
        st = app_s.__dict__.get("_rd")
        if st is not None:
            st["report"] = 0.0
        return out
    app_s._regle_or_D = sans_report
    e_s, i_s, dep_s = run(app_s)
    return {"effort_max_avec_report": max(e_r.values()), "effort_max_sans_report": max(e_s.values()),
            "depassement_cible_max_avec_report_pt": dep_r, "depassement_cible_max_sans_report_pt": dep_s,
            "effort_avec_report": {t: round(v, 3) for t, v in e_r.items() if t >= 2028},
            "effort_sans_report": {t: round(v, 3) for t, v in e_s.items() if t >= 2028}}


if __name__ == "__main__":
    out = {"E-A1": test_a1(), "E-A2": test_a2(), "E-A3": test_a3(), "E-A4": test_a4()}
    print(json.dumps(out, indent=1))
    (pathlib.Path(__file__).resolve().parent / "resultats" / "e03_regle_D.json").write_text(json.dumps(out, indent=1))
