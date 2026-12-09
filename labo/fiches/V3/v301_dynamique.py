"""V3-01 — Campagne du moteur macro-micro dynamique (M32-M34) : référence et programmes des trois candidats, en
configuration p5 (régime R2 figé, taux exogènes, paramètres centraux), lecture A, traductions v1.2.

Pour chaque programme, quatre lectures de l'effet sur le niveau de vie, qui isolent chacune une étape (rapport 36) :
  S  statique (M10)       : mesures des ménages appliquées à la population et aux revenus 2024, sans macro ;
  H  hybride (M16, v0.8)  : population figée de 2024 + canaux macroéconomiques de la trajectoire du programme ;
  D0 dynamique sans boucle : population qui vieillit et se renouvelle, statuts et revenus individuels, OpenFisca
                             chaque année, trajectoire macro du programme avec la correction statique de M14 ;
  D  dynamique avec boucle : idem, la correction de consommation étant celle de la microsimulation dynamique
                             (point fixe macro ↔ micro).
Même échantillon (sous-échantillon 0 de M10), même trajectoire macroéconomique pour S→H→D0, mêmes traductions :
les écarts S→H→D0 viennent de la méthode, pas des données ; D0→D de la rétroaction.

Usage : python3 labo/fiches/V3/v301_dynamique.py [candidat ...] [--iterations 2] [--annees-of rapide|toutes]
Sorties : labo/fiches/V3/resultats/v301_<monde>.pkl et v301_synthese.json
"""
import argparse, copy, json, pathlib, pickle, sys, time, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R), str(R / "labo" / "banc"), str(R / "tests")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P
import m32_population_dynamique as M32, m34_moteur_dynamique as M34
from simulateur import executer as X, catalogue as CAT

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
CANDIDATS = ("melenchon", "le_pen", "philippe")
T0 = time.time()
log = lambda *a: print(f"[{time.time() - T0:6.0f} s]", *a, flush=True)  # noqa: E731


# V7-T02 (audit V7) : la mesure P03 de Le Pen (« coût de l'immigration », 15 Md€ de prestations en moins à population
# inchangée, au-delà du maximum atteignable) est remplacée par un paquet migratoire explicite M29 (famille et
# humanitaire −50 % dès 2028, 15 000 éloignements par an pendant 5 ans, prestations familiales, logement et minima
# réservées aux nationaux et européens avec part protégée 0,60, AME supprimée avec report 35 %) : population, population
# active, emploi, dépenses par usager et prestations cohérents. Paramètre : P03_M29 (None : traduction v3.0).
P03_M29 = {"part_protegee": 0.60, "debut": 2028}


def scenario_p03(part_protegee=0.60, debut=2028):
    import m29_migrations as M29
    pp, d0 = part_protegee, debut
    return M29.Scenario("RN_P03", entrees={"famille": {"facteur": -0.5, "debut": d0}, "humanitaire": {"facteur": -0.5, "debut": d0}},
                        departs={"milliers": 15.0, "debut": d0, "duree": 5, "profil": "irreguliers"},
                        prestations={"familles": 1, "logement": 1, "minima": 1, "champ": "hors_ue", "debut": d0, "part_protegee": pp},
                        ame={"suppression": True, "report": 0.35, "debut": d0})


def ecarts_m29(sc, env):
    """Écarts transférables (m25) du paquet M29 appliqué aux exogènes de l'environnement."""
    import m29_migrations as M29
    ex0 = copy.deepcopy(env.R["exogenes"])
    ex1 = copy.deepcopy(ex0)
    M29.programme(sc, env).appliquer(env.mod, ex1)
    return P._ecarts(ex0, ex1)


def fusionner_ecarts(e1: dict, e2: dict) -> dict:
    """Somme de deux jeux d'écarts m25 (ratios multipliés, différences et composantes additionnées)."""
    out = copy.deepcopy(e1)
    for k, (mode, val) in e2.items():
        if k not in out:
            out[k] = (mode, copy.deepcopy(val))
            continue
        m1, v1 = out[k]
        assert m1 == mode, (k, m1, mode)
        if mode == "ratio":
            out[k] = (mode, v1 * val.reindex_like(v1).fillna(1.0) if isinstance(v1, pd.Series) else v1 * val)
        elif mode == "difference":
            out[k] = (mode, v1.add(val, fill_value=0.0))
        elif mode == "population_active_v7":
            comp = dict(v1["composantes"])
            for nom, d in val["composantes"].items():
                comp[nom] = comp[nom].add(d, fill_value=0.0) if nom in comp else d
            out[k] = (mode, {"composantes": comp, "residuel": v1["residuel"].add(val["residuel"], fill_value=0.0)})
        elif mode == "dictionnaire":
            d = dict(v1)
            for kk, x in val.items():
                d[kk] = d[kk].add(x, fill_value=0.0) if kk in d else x
            out[k] = (mode, d)
        else:
            raise ValueError(f"fusion impossible : {k} ({mode})")
    return out


def traduire_capture(c, env, env_h, audit_extra=None):
    """Traduction v1.2 (lecture A, AUDIT central) du programme c dans la configuration testée, en capturant les
    mesures et les informations de X.construire (mesures des ménages, transferts M16, règle d'âge)."""
    import banc
    ns = banc.espace_campagne_v12(c)
    ns["env_h"], ns["env"] = env_h, env
    capt = {}
    orig = X.construire

    def espion(scenario, *a, **k):
        out = orig(scenario, *a, **k)
        if scenario.get("nom", "").startswith("V3_"):
            capt["mesures"] = copy.deepcopy(scenario["mesures"])
            capt["info"] = {kk: out[3].get(kk) for kk in ("m16", "regle_age", "statique", "comportements")}
        return out
    X.construire = espion
    liste = ns["liste"]
    p03 = c == "le_pen" and P03_M29 is not None and any(x[3] == "P03" for x in liste)
    if p03:
        liste = [x for x in liste if x[3] != "P03"]
        o, op = ns["OLD"].get("A") or {}, (ns["OLD"].get("P03") or {}).get("mesure_menages") or {}
        if o.get("mesure_menages"):        # montant statique de la clé A sans P03
            o["mesure_menages"] = {k: float(v) - float(op.get(k, 0.0)) if isinstance(v, (int, float)) else v
                                   for k, v in o["mesure_menages"].items()}
    try:
        trad = ns["traduire"](liste, f"V3_{c}", {**ns["AUDIT_CENTRAL"], **(audit_extra or {})})
    finally:
        X.construire = orig
    if p03:
        trad["ecarts"] = fusionner_ecarts(trad["ecarts"], ecarts_m29(scenario_p03(**P03_M29), env_h))
        capt["p03_m29"] = P03_M29
        # micro : restriction des prestations en espèces aux non-Européens (stock, 2028), sans nationalité dans
        # l'échantillon : répartie au prorata des prestations perçues [H, V7-T03] ; l'AME (nature) n'entre pas dans le
        # revenu disponible ; les personnes qui ne viennent pas ne sont pas dans la comparaison appariée
        import m29_migrations as M29
        sc = scenario_p03(**P03_M29)
        dep = M29.depenses_publiques(M29.resultats(sc, range(2026, 2048)))
        d0 = P03_M29["debut"]
        capt.setdefault("info", {}).setdefault("m16", {}).setdefault("transferts", []).append(
            (float(dep.prestations_Meur[d0]), "prestations", d0))
    return trad, capt


def mesures_menages(mesures, info) -> tuple[dict | None, int, dict]:
    """Réforme OpenFisca, date d'effet et mesures non OpenFisca traitées par M34 (CSG, aides au logement, transferts)."""
    import m10_couplage as C
    reforme, _ = CAT.reforme_openfisca(mesures)
    debut = X.debut_socio_fiscal(mesures)
    mes = {}
    for m in mesures:
        t, p = m["type"], m.get("parametres", {})
        if t == "csg":
            fo = C._prep()
            act = fo.salaires.clip(lower=0)
            s = C.SEUILS_CSG_RETRAITE_2024
            seuil = s["plein"] + 2 * (fo.nbptr - 1) * s["demi_part"] * 1.55
            pen = fo.pensions.clip(lower=0).where(fo.rfr >= seuil, 0.0)
            mes["csg"] = {"points_activite": float(p.get("activite_points", 0)), "points_retraite": float(p.get("retraite_points", 0)),
                          "k_a": C.ASSIETTE_CSG_ACTIVITE / float((act * fo.poids).sum()),
                          "k_p": C.ASSIETTE_CSG_PENSIONS_TP / float((pen * fo.poids).sum()),
                          "seuils": s, "debut": int(p.get("debut", debut))}
        elif t == "aides_logement":
            mes["aides_logement"] = (float(p["facteur"]), int(p.get("debut", debut)))
        elif t == "indexation_pensions":
            mes["indexation_pensions"] = (float(p["points"]), int(p.get("duree", 5)), int(p.get("debut", debut)))
        elif t == "minimum_vieillesse":
            mes["minimum_vieillesse"] = (float(p["hausse"]), int(p.get("debut", debut)))
    mes["transferts"] = list((info.get("m16") or {}).get("transferts", []))
    # V7-PA-01 : le point d'indice passe par l'alignement des salaires (M34), plus par un transfert au prorata des salaires
    for m in mesures:
        if m["type"] == "smic":
            mes["smic"] = (float(m["parametres"]["hausse"]), int(m["parametres"].get("debut", debut)))
        if m["type"] == "point_indice":
            mes["point_indice"] = (float(m["parametres"]["hausse"]), int(m["parametres"].get("debut", debut)))
    mes["transferts"] = [x for x in mes["transferts"] if x[1] != "salaires"]
    # impôts sur le capital des ménages sans équivalent OpenFisca (PFU, ISF) : rendement net central de la traduction,
    # réparti au prorata des revenus du patrimoine [H] ; les droits de succession restent hors revenu disponible (M16)
    comp = info.get("comportements") or {}
    for k in ("pfu", "isf"):
        if k in comp:
            net = comp[k].get("net_centrale_M€", comp[k].get("statique_M€", 0.0))
            d0 = next((int(m["parametres"].get("debut", debut)) for m in mesures if m["type"] == k), debut)
            mes["transferts"].append((-float(net), "patrimoine", d0))
    return (reforme or None), debut, mes


def macro_menages(a, info):
    """Trajectoire vue par les ménages : salaire par tête net de la variation des cotisations employeurs (comme M16 ;
    le salaire macroéconomique est un coût salarial)."""
    cot = (info.get("m16") or {}).get("cot_employeurs")
    if cot is None or not len(cot):
        return a
    a = a.copy()
    a["salaire"] = a.salaire * np.exp(-pd.Series(cot, dtype=float).reindex(a.index).fillna(0.0))
    return a


def trad_avec_conso(trad, serie):
    t = copy.deepcopy(trad)
    mm = t["mesure_menages"] or {"impots": 0.0, "prestations": 0.0, "annee": 2024, "debut": 2027}
    mm["conso"] = 0.0
    mm["conso_serie"] = {int(k): float(v) for k, v in serie.items()}
    t["mesure_menages"] = mm
    return t


def seniors_m16(trad, a, b):
    """Canal de l'âge légal de M16 (comme labo/fiches/V2/v205_couplage.py) : actifs seniors, emploi maintenu, pensions."""
    ec = trad.get("ecarts", {})
    if "ajust_prestations" not in ec and "emploi_additionnel" not in ec:
        return None
    emploi_s = ec["emploi_additionnel"][1] if "emploi_additionnel" in ec else pd.Series(dtype=float)
    pens = ec["ajust_prestations"][1] if "ajust_prestations" in ec else pd.Series(dtype=float)
    actifs = ec["pa_composantes"][1]["retraites"] if "pa_composantes" in ec and "retraites" in ec["pa_composantes"][1] else \
        (a.emploi / (1 - a.chomage / 100) - b.emploi / (1 - b.chomage / 100))
    return {"actifs": actifs, "emploi": emploi_s, "pensions_M": pens}


def hybride_m16(etat0, res_ref, res_s, a, b, info, annees, seniors=None):
    """Lecture H : M16 sur la population figée de 2024 (même sous-échantillon), effet direct = lecture S."""
    import m16_distribution_dynamique as M16
    import m10_couplage as C
    base = C.evaluer("base", None)
    m = C.distribution(base, base).attrs["menages"]
    M0 = res_ref["menages"][M34.ANNEE_BASE]
    m = m.loc[m.index.intersection(M0.index)].copy()
    m["poids"] = m.poids * C.K_PREST
    S = res_s["menages"][M34.ANNEE_BASE]
    m["delta"] = ((S.revenu - M0.revenu) / M0.uc).reindex(m.index).fillna(0.0)
    m16 = info.get("m16") or {}
    # l'effet direct S comprend déjà les transferts et exclut les taxes sur la consommation (qui passent par les prix) :
    # pas de transferts M16 ni de retrait de la composante fiscale du déflateur (sinon double compte ou omission)
    return M16.calculer(m, b, a, prix_fiscal=None, cot_employeurs=m16.get("cot_employeurs"),
                        energie=m16.get("energie"), debut=m16.get("debut", 2027), horizons=annees, transferts=None,
                        seniors=seniors)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("candidats", nargs="*", default=list(CANDIDATS))
    ap.add_argument("--iterations", type=int, default=2)
    ap.add_argument("--annees-of", default="toutes")
    ap.add_argument("--conf", default="p5")
    a = ap.parse_args()
    env = G.Environnement.charger(a.conf, "part_constante")
    env_h = G.Environnement.charger(a.conf, "historique")
    reg = G.regime("R2")
    ref = G.simuler(env, reg)
    b = ref["trajectoire"]
    log("référence macro", a.conf)
    etat0 = M34.etat_de_base()
    log("population de base", len(etat0["P"]), "personnes")
    demo = M32.Demographie.insee()
    ofa = None if a.annees_of == "toutes" else (2025, 2027, 2029, 2031, 2033, 2036)
    f_ref = OUT / f"v301_reference_{a.conf}.pkl"
    if f_ref.exists():
        res_ref = pickle.load(open(f_ref, "rb"))
    else:
        res_ref = M34.simuler_monde(M34.Monde("reference", b, demo), etat0, journal=log, of_annees=ofa)
        res_ref["macro"] = b
        pickle.dump(res_ref, open(f_ref, "wb"))
    log("monde de référence simulé")
    synth = {}
    for c in a.candidats:
        trad, capt = traduire_capture(c, env, env_h)
        reforme, debut, mes = mesures_menages(capt["mesures"], capt["info"])
        regle = capt["info"].get("regle_age") or "actuelle"
        log(c, "traduit ; réforme OpenFisca :", list((reforme or {}).get("parametres", {}))[:6], "règle :", regle,
            "transferts :", mes["transferts"])
        # S : incidence statique (population et revenus 2024)
        res_S = {"menages": {}}
        res_S["menages"][M34.ANNEE_BASE] = M34.niveau_de_vie(etat0["P"], etat0["F"],
                                                             M34.openfisca(etat0["P"], etat0["F"], 1.0, reforme, f"{c}_S0"),
                                                             {**mes, "transferts": [(x, k, M34.ANNEE_BASE) for x, k, _ in mes["transferts"]],
                                                              "csg": {**mes["csg"], "debut": M34.ANNEE_BASE} if "csg" in mes else None,
                                                              "aides_logement": (mes["aides_logement"][0], M34.ANNEE_BASE) if "aides_logement" in mes else None},
                                                             M34.ANNEE_BASE, M34.preparer_macro(b))
        # D0 : macro avec la correction statique de M14
        e = G.evaluer(env, reg, P.programme(trad), ref=ref)
        a0 = e["variante"]["trajectoire"]
        iters = []
        res_D0 = M34.simuler_monde(M34.Monde(f"{c}_D0", macro_menages(a0, capt["info"]), demo, regle, reforme, debut, mes,
                                             pensions_cible=M34.cible_pensions(res_ref, b, a0),
                                             ref_liquidation=M34.liquidations_reference(res_ref)), etat0, journal=log, of_annees=ofa)
        corr = M34.correction_conso(res_ref, res_D0, M34.ANNEES)
        iters.append({"correction": corr, "conso_statique_M€": (trad["mesure_menages"] or {}).get("conso", 0.0)})
        log(c, "correction dynamique (M€) :", {k: round(v) for k, v in corr.items()})
        res_D, aD = res_D0, a0
        for k in range(a.iterations):
            # interpolation sur les années sans OpenFisca
            s = pd.Series(corr).reindex(range(2025, max(env.annees) + 1)).interpolate().ffill().fillna(0.0)
            trad_k = trad_avec_conso(trad, s.to_dict())
            ek = G.evaluer(env, reg, P.programme(trad_k), ref=ref)
            aD = ek["variante"]["trajectoire"]
            res_D = M34.simuler_monde(M34.Monde(f"{c}_D{k + 1}", macro_menages(aD, capt["info"]), demo, regle, reforme, debut, mes,
                                                pensions_cible=M34.cible_pensions(res_ref, b, aD),
                                             ref_liquidation=M34.liquidations_reference(res_ref)), etat0, journal=log, of_annees=ofa)
            corr_new = M34.correction_conso(res_ref, res_D, M34.ANNEES)
            ecart = max(abs(corr_new[t] - corr[t]) for t in corr)
            iters.append({"correction": corr_new, "ecart_max_M€": ecart,
                          "pib_2036_pct": float(100 * np.log(aD.pib[2036] / b.pib[2036]))})
            log(c, f"itération {k + 1} : écart max de la correction {ecart:.0f} M€")
            corr = corr_new
            if ecart < 200:
                break
        H = hybride_m16(etat0, res_ref, res_S, a0, b, capt["info"], [t for t in M34.ANNEES if t in res_ref["menages"]],
                        seniors_m16(trad, a0, b))
        sortie = {"traduction": {k: trad.get(k) for k in ("nom", "curseurs", "statique", "distribution")},
                  "mesures": capt["mesures"], "reforme": reforme, "debut": debut, "regle": regle, "mesures_m34": mes,
                  "macro_D0": a0, "macro_D": aD, "info": capt["info"], "iterations": iters, "S": res_S["menages"], "H": H,
                  "D0": res_D0, "D": res_D}
        pickle.dump(sortie, open(OUT / f"v301_{c}_{a.conf}.pkl", "wb"))
        synth[c] = {"iterations": iters}
        log(c, "terminé")
    (OUT / f"v301_synthese_{a.conf}.json").write_text(json.dumps(synth, indent=1, default=float, ensure_ascii=False))


if __name__ == "__main__":
    main()
