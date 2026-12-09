"""V8-02 (version 4.0, après corrections de l'audit V7 ; reprend v402 et ajoute les variantes de traduction V7) — V4-02 — Sensibilités macroéconomiques des trois programmes (écarts à la référence de chaque variante, 2031 et 2036).

Chaque variante modifie la référence ET le programme (écart = effet du programme sous l'hypothèse) :
- configurations : p5 (central), p5_beta044 (pente de la courbe de salaire de la v1.2), p5x (fermeture explicite,
  commerce estimé, BCE), p5abs (sans maintien des seniors en emploi) ;
- régimes : BCE et prime souveraine ; taux longs bas (OAT 3,82 %) et haut (OAT 5,9 %) ;
- exogènes communs : productivité +0,5 pt/an et −0,5 pt/an ; inflation importée +1 pt/an ;
- comportements (registre STRUCTURELS) : PSI_TAUX, PSI_CHOMAGE, THETA_ANTICIPATION, SEMI_ELAST_IS (bas / haut) ;
- retraites : transmission de l'âge légal à l'âge effectif 0,5 et 1,0 (traduction refaite).
Les traductions des programmes sont celles de p5 (lecture A v1.2), réutilisées dans toutes les configurations [H] ;
les variantes de transmission retraduisent les programmes.
Sortie : labo/fiches/V4/resultats/v802_sensibilites.csv
"""
import pathlib, pickle, sys, time, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "labo" / "banc"), str(R / "tests"), str(R / "labo" / "fiches" / "V3")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(parents=True, exist_ok=True)
CAND = ("melenchon", "le_pen", "philippe")
HOR = (2031, 2036, 2046)
T0 = time.time()
log = lambda *a: print(f"[{time.time() - T0:6.0f} s]", *a, flush=True)  # noqa: E731


def traductions(env, env_h, cle="p5"):
    f = OUT / f"traductions_{cle}.pkl"
    if f.exists():
        return pickle.load(open(f, "rb"))
    import v301_dynamique as V
    out = {c: V.traduire_capture(c, env, env_h) for c in CAND}
    pickle.dump(out, open(f, "wb"))
    return out


def indic(a, b, t):
    lg = lambda x, y: float(100 * np.log(x / y))  # noqa: E731
    pa = a.emploi / (1 - a.chomage / 100); pb = b.emploi / (1 - b.chomage / 100)
    return {"PIB_pct": lg(a.pib[t], b.pib[t]), "emploi_k": float(a.emploi[t] - b.emploi[t]), "chomage_pt": float(a.chomage[t] - b.chomage[t]),
            "prix_pct": lg(a.pc[t], b.pc[t]), "rdb_reel_pct": lg(a.rdb[t] / a.pc[t], b.rdb[t] / b.pc[t]),
            "dette_pt": float(a.dette_pib[t] - b.dette_pib[t]), "solde_pt": float(a.solde_pib[t] - b.solde_pib[t]),
            "interets_pt": float(100 * (a.interets[t] / a.pib_nominal[t] - b.interets[t] / b.pib_nominal[t])),
            "dette_Md": float((a.dette[t] - b.dette[t]) / 1e3), "pa_k": float(pa[t] - pb[t])}


def prod(dx):
    def f(mod, ex):
        base = ex.productivite if ex.productivite is not None else pd.Series(dtype=float)
        ex.productivite = pd.Series({t: float(base.get(t, 0.0)) + (dx if t >= 2027 else 0.0) for t in range(2023, 2048)})
    return f


def inflation(dx):
    def f(mod, ex):
        idx = ex.prix_mondial.index
        k = pd.Series([(1 + dx) ** max(0, t - 2026) for t in idx], index=idx)
        ex.prix_mondial = ex.prix_mondial * k
        ex.prix_import = ex.prix_import.mul(k, axis=0)
    return f


def main():
    rows = []
    env5, env5h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
    trads = traductions(env5, env5h)
    log("traductions")
    variantes = [("central", "p5", {}, None)]
    variantes += [(f"config {c}", c, {}, None) for c in ("p5_beta044", "p5x", "p5abs")]
    variantes += [("BCE et prime souveraine", "p5", {"monetaire": "bce"}, None),
                  ("taux longs bas (OAT 3,82 %)", "p5", {}, G.variante_oat()),
                  ("taux longs hauts (OAT 5,9 %)", "p5", {}, G.variante_oat(cible=5.9)),
                  ("productivité +0,5 pt/an", "p5", {}, prod(0.005)), ("productivité −0,5 pt/an", "p5", {}, prod(-0.005)),
                  ("inflation importée +1 pt/an", "p5", {}, inflation(0.01))]
    for k in ("PSI_TAUX", "PSI_CHOMAGE", "THETA_ANTICIPATION", "SEMI_ELAST_IS"):
        _, c0, lo, hi, *_ = G.STRUCTURELS[k]
        variantes += [(f"{k} bas ({lo})", "p5", {"structurels": {k: lo}}, None), (f"{k} haut ({hi})", "p5", {"structurels": {k: hi}}, None)]
    envs = {}
    for nom, conf, kw, venv in variantes:
        if conf not in envs:
            envs[conf] = G.Environnement.charger(conf, "part_constante")
        env = envs[conf]
        kw = dict(kw)
        if conf in ("p5x", "p5x_cap"):
            kw.setdefault("monetaire", "bce")
        reg = G.regime("R2", **kw)
        ref = G.simuler(env, reg, variante_env=venv)
        b = ref["trajectoire"]
        for c in CAND:
            e = G.evaluer(env, reg, P.programme(trads[c][0]), ref=ref, variante_env=venv)
            a = e["variante"]["trajectoire"]
            for t in HOR:
                rows.append({"variante": nom, "programme": c, "annee": t, **indic(a, b, t)})
        log(nom)
        pd.DataFrame(rows).to_csv(OUT / "v802_sensibilites.csv", index=False)
    # variantes de traduction V7 (retraduction des trois programmes, R2 figé, p5)
    import v301_dynamique as V
    from simulateur import executer as X
    def cst(mod, nom, val):
        old = getattr(mod, nom)
        return (lambda: setattr(mod, nom, val)), (lambda: setattr(mod, nom, old))
    retrad = [
        ("successions : érosion 10 %", {"erosion_successions": 0.10}, None),
        ("successions : érosion 40 %", {"erosion_successions": 0.40}, None),
        ("hors APU : sans additionnalité", {"hors_apu_additionnalite": 0.0}, None),
        ("hors APU : requalifié en dépense publique", {"requalification": 1.0}, None),
        ("SMIC : diffusion haute", {"niveau_smic": "haute"}, None),
        ("SMIC : élasticité basse (0,3)", {"elasticite_smic": 0.3}, None),
        ("SMIC : élasticité haute (1,0)", {"elasticite_smic": 1.0}, None),
        ("37 h : couverture 0,35", {}, cst(X, "COUVERTURE_DUREE_TRAVAIL", 0.35)),
        ("37 h : couverture 0,65", {}, cst(X, "COUVERTURE_DUREE_TRAVAIL", 0.65)),
        ("37 h : élasticité aux heures basse (0,5)", {"niveau_heures": "basse"}, None),
        ("immigration Le Pen : part protégée 0,35", {}, cst(V, "P03_M29", {"part_protegee": 0.35, "debut": 2028})),
        ("immigration Le Pen : droit constant (part protégée 1,0)", {}, cst(V, "P03_M29", {"part_protegee": 1.0, "debut": 2028})),
        ("immigration Le Pen : traduction v3.0 (15 Md€ sans démographie)", {}, cst(V, "P03_M29", None)),
    ]
    ref = G.simuler(env5, G.regime("R2"))
    b = ref["trajectoire"]
    for nom, aud, se in retrad:
        if se:
            se[0]()
        try:
            for c in CAND:
                trad = V.traduire_capture(c, env5, env5h, audit_extra=aud)[0]
                a = G.evaluer(env5, G.regime("R2"), P.programme(trad), ref=ref)["variante"]["trajectoire"]
                for t in HOR:
                    rows.append({"variante": nom, "programme": c, "annee": t, **indic(a, b, t)})
        finally:
            if se:
                se[1]()
        log(nom)
        pd.DataFrame(rows).to_csv(OUT / "v802_sensibilites.csv", index=False)
    # transmission de l'âge légal (retraduction)
    import m31_marche_travail as M31
    import v301_dynamique as V
    for tr in (0.5, 1.0):
        M31.RETRAITE["transmission"] = tr
        try:
            ref = G.simuler(env5, G.regime("R2"))
            b = ref["trajectoire"]
            for c in CAND:
                trad = V.traduire_capture(c, env5, env5h)[0]
                a = G.evaluer(env5, G.regime("R2"), P.programme(trad), ref=ref)["variante"]["trajectoire"]
                for t in HOR:
                    rows.append({"variante": f"transmission âge légal {tr}", "programme": c, "annee": t, **indic(a, b, t)})
        finally:
            M31.RETRAITE["transmission"] = 0.6
        log("transmission", tr)
        pd.DataFrame(rows).to_csv(OUT / "v802_sensibilites.csv", index=False)


if __name__ == "__main__":
    main()
