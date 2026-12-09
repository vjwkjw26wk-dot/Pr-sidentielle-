"""V6-01 — Effets isolés de mesures candidates (recherche de combinaisons favorables au niveau de vie).

Chaque mesure, de taille comparable (≈ 10 Md€ ex ante quand c'est possible), est simulée seule dans p5 (R2 figé, taux
exogènes) à partir de 2027 :
1. incidence statique sur les ménages (OpenFisca, M34 en 2024, législation réformée) quand la mesure passe par la
   microsimulation ; montants statiques transmis à la traduction (mode « reprise », comme la campagne v1.2) ;
2. effets macroéconomiques (M23/M8) à 5 et 10 ans ;
3. distribution approchée par la lecture hybride (M16 : population de 2024 + canaux macro) — criblage seulement ; les
   combinaisons retenues sont ensuite simulées avec le moteur dynamique complet (v602).
Sortie : labo/fiches/V6/resultats/v601_mesures.csv et .pkl
"""
import copy, pathlib, pickle, sys, time, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "labo" / "banc"), str(R / "tests"), str(R / "labo" / "fiches" / "V3")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m34_moteur_dynamique as M34
from simulateur import catalogue as CAT, executer as X

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(parents=True, exist_ok=True)
DEBUT = 2027
HOR = (2031, 2036)
K_IR = 92.41 / 84.87          # IR de l'échantillon M34 → IR national (couverture DGFiP, comme M10)
T0 = time.time()
log = lambda *a: print(f"[{time.time() - T0:6.0f} s]", *a, flush=True)  # noqa: E731

# (clé, curseurs, famille, libellé)
CANDIDATES = [
    ("invest_public", {"investissement_public": 10}, "dépense", "Investissement public +10 Md€"),
    ("education", {"education": 10}, "dépense", "Éducation +10 Md€"),
    ("sante", {"sante": 10}, "dépense", "Santé +10 Md€"),
    ("recherche", {"recherche": 5}, "dépense", "Aide à la R&D +5 Md€"),
    ("formation", {"formation": 3}, "dépense", "Formation professionnelle +3 Md€"),
    ("logements_sociaux", {"logements_sociaux": 50}, "dépense", "Logements sociaux +50 000/an"),
    ("cotis_baisse", {"cotisations_employeurs": -10}, "coût du travail", "Cotisations patronales −10 Md€"),
    ("prod_baisse", {"impots_production": -10}, "entreprises", "Impôts de production −10 Md€"),
    ("prime_activite", {"prime_activite": 50}, "transferts", "Prime d'activité : montant forfaitaire +50 %"),
    ("prime_activite_15", {"prime_activite": 15}, "transferts", "Prime d'activité : montant forfaitaire +15 %"),
    ("rsa", {"rsa": 20}, "transferts", "RSA +20 %"),
    ("af", {"allocations_familiales": 30}, "transferts", "Allocations familiales +30 %"),
    ("aspa", {"minimum_vieillesse": 20}, "transferts", "Minimum vieillesse +20 %"),
    ("ir_t1", {"ir_t1": 8}, "fiscalité ménages", "IR : 1re tranche 11 % → 8 %"),
    ("csg_act_baisse", {"csg_activite": -1}, "fiscalité ménages", "CSG sur l'activité −1 point"),
    ("tva_baisse", {"tva": -1}, "fiscalité ménages", "TVA taux normal −1 point"),
    ("smic", {"smic": 5}, "salaires", "SMIC +5 %"),
    # financements
    ("isf", {"isf": 1.0}, "financement", "Impôt sur la fortune 1 %"),
    ("pfu", {"pfu": 5}, "financement", "PFU +5 points"),
    ("successions", {"successions": 50}, "financement", "Droits de succession +50 %"),
    ("is_hausse", {"taux_is": 28.8}, "financement", "IS 25,8 % → 28,8 %"),
    ("fonctionnement", {"autres_depenses": -10}, "financement", "Fonctionnement −10 Md€"),
    ("age_65", {"age_legal": 65}, "financement", "Âge légal 65 ans"),
    ("sous_indexation", {"indexation_pensions": -0.5}, "financement", "Pensions : −0,5 pt/an pendant 5 ans"),
    ("csg_ret_hausse", {"csg_retraite": 1}, "financement", "CSG sur les pensions +1 point"),
    ("tva_hausse", {"tva": 1}, "financement", "TVA taux normal +1 point"),
]


def mesures_de(curseurs):
    CUR = {c["cle"]: c for c in CAT.CURSEURS}
    out = []
    for a, v in curseurs.items():
        m = CUR[a]["mesure"](v)
        m["parametres"]["debut"] = DEBUT
        out.append(m)
    return out


_BASE = {}


def statique(curseurs, nom):
    """Incidence statique (2024) sur l'échantillon M34 : ΔIR, Δprestations, ΔCSG ; montants pour la traduction et
    écart de niveau de vie par ménage (lecture S)."""
    import v301_dynamique as V
    etat = M34.etat_de_base()
    mac = pd.DataFrame({"pc": {2024: 1.0, 2025: 1.0}, "pib_nominal": {2024: 1.0, 2025: 1.0}})
    if "base" not in _BASE:
        of0 = M34.openfisca(etat["P"], etat["F"], 1.0, None, "v601_base")
        _BASE["of0"] = of0
        _BASE["base"] = M34.niveau_de_vie(etat["P"], etat["F"], of0, {}, 2024, mac)
    M0 = _BASE["base"]
    mes = mesures_de(curseurs)
    reforme, _ = CAT.reforme_openfisca(mes)
    _, _, mm = V.mesures_menages(mes, {"m16": {}, "comportements": {}})
    mm = {k: (v if k != "csg" else {**v, "debut": 2024}) for k, v in mm.items()}
    if "aides_logement" in mm:
        mm["aides_logement"] = (mm["aides_logement"][0], 2024)
    mm["transferts"] = []
    if reforme or mm.get("csg") or mm.get("aides_logement"):
        of1 = M34.openfisca(etat["P"], etat["F"], 1.0, reforme, f"v601_{nom}") if reforme else _BASE["of0"]
        M1 = M34.niveau_de_vie(etat["P"], etat["F"], of1, mm, 2024, mac)
        w = M0.poids
        d_ir = float(((M1.ir - M0.ir) * w).sum()) * K_IR / 1e6
        d_pr = float(((M1.prest - M0.prest) * w).sum()) / 1e6
        d_csg = float(((M1.csg - M0.csg) * w).sum()) / 1e6
        import m14_heterogeneite as H14
        dist = []
        d = M34.deciles(M0.nv, M0.poids * M0.npers)
        for k in range(1, 11):
            i = d == k
            dist.append({"decile": k, "masse_M€": float(((M1.revenu - M0.revenu) * w)[i].sum()) / 1e6,
                         "revenu_M€": float((M0.revenu * w)[i].sum()) / 1e6})
        conso = H14.ajustement_conso(dist, "central")
        return {"impot_revenu_M€": d_ir + d_csg, "prestations_versees_M€": d_pr, "ajustement_conso_M€": conso,
                "_S": (M1.revenu - M0.revenu)}
    return None


def main():
    env, env_h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
    import m15_offre_travail as M15
    M15.table()                    # table de l'offre de travail construite hors du mode « reprise » (M10 réel requis)
    reg = G.regime("R2")
    ref = G.simuler(env, reg)
    b = ref["trajectoire"]
    res_ref = pickle.load(open(R / "labo/fiches/V3/resultats/v301_reference_p5.pkl", "rb"))
    import v301_dynamique as V
    import m16_distribution_dynamique as M16
    import m10_couplage as C
    base = C.evaluer("base", None)
    m10 = C.distribution(base, base).attrs["menages"]
    M0 = res_ref["menages"][2024]
    m10 = m10.loc[m10.index.intersection(M0.index)].copy()
    m10["poids"] = m10.poids * C.K_PREST
    rows, store = [], {}
    f_pkl = OUT / "v601_mesures.pkl"
    if f_pkl.exists():
        store = pickle.load(open(f_pkl, "rb"))
    for cle, cur, fam, lib in CANDIDATES:
        if cle in store:
            r = store[cle]
        else:
            st = statique(cur, cle)
            S = st.pop("_S") if st else None
            capt = {}
            orig = X.construire

            def espion(scenario, *a_, **k_):
                o_ = orig(scenario, *a_, **k_)
                if scenario.get("nom", "").startswith("v601_"):
                    capt["info"] = {kk: o_[3].get(kk) for kk in ("m16", "regle_age", "comportements")}
                return o_
            X.construire = espion
            try:
                trad = P.traduire(cur, env_h, f"v601_{cle}", microsimulation="reprise",
                                  statique=st if st else {"impot_revenu_M€": 0.0, "prestations_versees_M€": 0.0, "ajustement_conso_M€": 0.0},
                                  debuts={k: DEBUT for k in cur})
            finally:
                X.construire = orig
            # PFU et ISF : rendement « analytique » de l'exécuteur, écrasé par le montant statique en mode reprise ;
            # seconde passe avec ce rendement ajouté au montant statique
            comp = (capt.get("info") or {}).get("comportements") or {}
            extra = sum(float(comp[k].get("net_centrale_M€", 0.0)) for k in ("pfu", "isf") if k in comp)
            if extra:
                st = dict(st or {"impot_revenu_M€": 0.0, "prestations_versees_M€": 0.0, "ajustement_conso_M€": 0.0})
                st["impot_revenu_M€"] += extra
                trad = P.traduire(cur, env_h, f"v601b_{cle}", microsimulation="reprise", statique=st, debuts={k: DEBUT for k in cur})
            a = G.evaluer(env, reg, P.programme(trad), ref=ref)["variante"]["trajectoire"]
            m = m10.copy()
            m["delta"] = (S / M0.uc).reindex(m.index).fillna(0.0) if S is not None else 0.0
            # mesures de transferts non microsimulées : clés M16
            m16 = (capt.get("info") or {}).get("m16") or {}
            # S ne contient pas les transferts M16 ni les taxes sur la consommation : transferts M16 ajoutés, déflateur complet
            H = M16.calculer(m, b, a, debut=DEBUT, horizons=HOR, transferts=m16.get("transferts") or None,
                             cot_employeurs=m16.get("cot_employeurs"), energie=m16.get("energie"),
                             seniors=V.seniors_m16(trad, a, b))     # V7-01 : canal de l'âge légal (était omis)
            r = {"trad": trad, "macro": a, "H": H, "statique": st, "curseurs": cur, "famille": fam, "libelle": lib,
                 "info": capt.get("info"), "S": S}
            store[cle] = r
            pickle.dump(store, open(f_pkl, "wb"))
        a, H = r["macro"], r["H"]
        cout = None
        for t in HOR:
            h = H.get(t) or {}
            g = h.get("global", {})
            dec = h.get("decile", {})
            rows.append({"mesure": cle, "libelle": lib, "famille": fam, "annee": t,
                         "PIB_pct": float(100 * np.log(a.pib[t] / b.pib[t])), "emploi_k": float(a.emploi[t] - b.emploi[t]),
                         "chomage_pt": float(a.chomage[t] - b.chomage[t]), "prix_pct": float(100 * np.log(a.pc[t] / b.pc[t])),
                         "dette_pt": float(a.dette_pib[t] - b.dette_pib[t]), "solde_pt": float(a.solde_pib[t] - b.solde_pib[t]),
                         "dette_Md": float((a.dette[t] - b.dette[t]) / 1e3),
                         "rdb_reel_pct": float(100 * np.log(a.rdb[t] / a.pc[t] / (b.rdb[t] / b.pc[t]))),
                         "nv_moyen_H": g.get("pct_moyen"), "nv_median_H": g.get("variation_niveau_de_vie_median_pct"),
                         "gagnants_H": g.get("part_gagnants"), "perdants_H": g.get("part_perdants"),
                         "D1_H": (dec.get("1") or {}).get("pct"), "D10_H": (dec.get("10") or {}).get("pct"),
                         "jeunes_H": ((h.get("age") or {}).get("moins de 30 ans") or {}).get("pct"),
                         "ages_H": ((h.get("age") or {}).get("75 ans et plus") or {}).get("pct")})
        log(cle, "fait")
        pd.DataFrame(rows).to_csv(OUT / "v601_mesures.csv", index=False)


if __name__ == "__main__":
    main()
