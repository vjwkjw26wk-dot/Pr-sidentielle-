"""v1.2 — Étude d'un ménage type : couple pacsé de 30 ans, cadre (54 000 € bruts) et journaliste (37 000 € bruts,
allocation pour frais d'emploi des journalistes), propriétaires avec un crédit immobilier à taux fixe de 3,4 %.

Méthode :
  * salaires bruts : 2026 → année t selon le salaire moyen par tête de la trajectoire (référence ou programme), corrigé
    pour ce couple : la hausse du SMIC n'est pas appliquée, seule une DIFFUSION au groupe de salaire (journaliste ≈ 1,7
    SMIC, cadre ≈ 2,5 SMIC) l'est ; les heures supplémentaires d'Horizons ne s'appliquent pas au cadre (forfait jours) ;
  * salaires nets et nets imposables : OpenFisca-France (législation 2026) ;
  * impôt sur le revenu : barème des revenus 2025 (LF 2026) indexé sur les prix du scénario, deux parts (PACS), abattement
    de 10 %, allocation pour frais d'emploi des journalistes (7 650 €, art. 81-1° CGI) ; barèmes à 14 tranches de LFI
    (hypothétiques) à partir des revenus 2028 ;
  * dépenses courantes, crédit, patrimoine : hypothèses normalisées [H] (CONFIG), modifiables.
Sorties : phase9/resultats/menage_*.csv et .md ; figures dans rapport_v11/figures.
"""
import json, pathlib, pickle, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd

OUT = R / "phase9" / "resultats"
CONFIG = {
    "brut_cadre": 54_000.0, "brut_journaliste": 37_000.0, "annee_naissance": 1996,
    "categorie_journaliste": "prive_non_cadre",       # [H] journaliste non cadre
    "allocation_journaliste": 7_650.0,                # déduction forfaitaire (art. 81-1° CGI), revenus ≤ 93 510 €
    "enfants": 0,                                     # [H] information manquante : sans enfant
    "depenses_courantes_part_rd_2026": 0.55,          # [H] dépenses hors crédit, indexées sur les prix du scénario
    # crédit immobilier [H] : informations manquantes (capital, durée, date) → scénario normalisé
    "credit_capital": 280_000.0, "credit_taux": 0.034, "credit_duree_ans": 25, "credit_debut": 2025,
    "valeur_logement_2025": 330_000.0,
    # taux : banque = OAT + marge, transmission en un an ; taux accessible au ménage = taux bancaire − 0,2 point
    "marge_bancaire": 0.8, "decote_profil": 0.2,
    # renégociation : frais de dossier, garantie (en % du capital restant dû), indemnités (min(3 % CRD, 6 mois d'intérêts))
    "frais_dossier": 1_000.0, "garantie_pct": 0.010,
}
BAREME_2025 = [(0, 0.0), (11_600, 0.11), (29_579, 0.30), (84_577, 0.41), (181_917, 0.45)]   # revenus 2025 (LF 2026)
ABAT_MIN, ABAT_MAX = 509.0, 14_426.0
ANNEES = {"1 an": 2027, "5 ans": 2031, "10 ans": 2036}
SMIC_BRUT_ANNUEL_2026 = 12.02 * 151.67 * 12
H_SMIC = 1700 / 1477.93 - 1


def net_et_imposable(brut_annuel: float, categorie: str) -> tuple[float, float]:
    """Salaire net (avant impôt) et net imposable annuels, OpenFisca-France 2026."""
    from openfisca_core.simulation_builder import SimulationBuilder
    import m28_cas_types as M
    T = M.tbs()
    mois = [f"2026-{m:02d}" for m in range(1, 13)]
    sit = {"individus": {"a": {"date_naissance": {"ETERNITY": "1996-01-01"},
                               "salaire_de_base": {m: brut_annuel / 12 for m in mois},
                               "categorie_salarie": {m: categorie for m in mois},
                               "contrat_de_travail": {m: "temps_plein" for m in mois}}},
           "foyers_fiscaux": {"f": {"declarants": ["a"]}}, "menages": {"m": {"personne_de_reference": ["a"]}},
           "familles": {"fa": {"parents": ["a"]}}}
    sim = SimulationBuilder().build_from_entities(T, sit)
    return float(sim.calculate_add("salaire_net", "2026")[0]), float(sim.calculate_add("salaire_imposable", "2026")[0])


def bareme(rev_part, b):
    imp = 0.0
    for (s, t), nx in zip(b, b[1:] + [(float("inf"), 0)]):
        if rev_part > s:
            imp += (min(rev_part, nx[0]) - s) * t
    return imp


def impot_couple(imp1, imp2, idx, b=None, journaliste=True, hs_exoneres=0.0):
    """IR d'un couple sans enfant (2 parts). imp1, imp2 : nets imposables ; idx : indexation des seuils."""
    b = b or [(s * idx, t) for s, t in BAREME_2025]
    def abat(x):
        return min(max(0.1 * x, ABAT_MIN * idx), ABAT_MAX * idx)
    r1 = imp1 - abat(imp1)
    i2 = max(0.0, imp2 - hs_exoneres - (CONFIG["allocation_journaliste"] if journaliste else 0.0))
    r2 = i2 - abat(i2)
    return 2 * bareme((r1 + r2) / 2, b)


def mensualite(capital, taux, n_mois):
    r = taux / 12
    return capital * r / (1 - (1 + r) ** -n_mois)


def crd(capital, taux, n_mois, k):
    r, m = taux / 12, mensualite(capital, taux, n_mois)
    return capital * (1 + r) ** k - m * ((1 + r) ** k - 1) / r


def renegociation(crd_, mois_restants, taux_actuel, taux_nouveau):
    """Gain net (€, non actualisé) de la renégociation : économie de mensualités sur la durée restante moins coûts."""
    m0, m1 = mensualite(crd_, taux_actuel, mois_restants), mensualite(crd_, taux_nouveau, mois_restants)
    ira = min(0.03 * crd_, 6 * crd_ * taux_actuel / 12)
    couts = ira + CONFIG["frais_dossier"] + CONFIG["garantie_pct"] * crd_
    return (m0 - m1) * mois_restants - couts, couts


def charger():
    D = {c: pickle.load(open(OUT / f"{c}.pkl", "rb")) for c in ("melenchon", "le_pen", "philippe")}
    return D


def dlog(a, b, col):
    return np.log(a[col] / b[col])


def scenarios(D):
    """Écarts de salaire par tête (log) applicables à chaque membre du couple, et indices de prix, par scénario."""
    ref = D["melenchon"]["trajectoires"]["reference:oat_489"]
    out = {"référence": {"w1": 0 * ref.salaire, "w2": 0 * ref.salaire, "p": 0 * ref.pc, "ref": ref, "variantes": {}}}
    # LFI : hausse moyenne du programme hors effet direct du SMIC, plus diffusion au groupe de salaire du couple
    a = D["melenchon"]["trajectoires"]["A"]; l24 = D["melenchon"]["trajectoires"]["mesure:L24"]
    l24r = D["melenchon"]["trajectoires"]["mesure:L24|ref"]
    base = dlog(a, ref, "salaire") - dlog(l24, l24r, "salaire")
    debut = (a.index >= 2027).astype(float)
    dif = {"basse": (0.0, 0.0), "centrale": (0.0, 0.10), "haute": (0.05, 0.20)}
    out["Mélenchon (LFI)"] = {"w1": base + np.log1p(dif["centrale"][0] * H_SMIC) * debut,
                              "w2": base + np.log1p(dif["centrale"][1] * H_SMIC) * debut, "p": dlog(a, ref, "pc"), "ref": ref,
                              "bareme": "central"}
    a = D["le_pen"]["trajectoires"]["A"]
    out["Le Pen (RN)"] = {"w1": dlog(a, ref, "salaire"), "w2": dlog(a, ref, "salaire"), "p": dlog(a, ref, "pc"), "ref": ref}
    a = D["philippe"]["trajectoires"]["A"]; h06 = D["philippe"]["trajectoires"]["mesure:H06"]
    h06r = D["philippe"]["trajectoires"]["mesure:H06|ref"]
    sans_h = dlog(a, ref, "salaire") - dlog(h06, h06r, "salaire")   # cadre au forfait jours : pas d'heures supplémentaires
    out["Philippe (Horizons)"] = {"w1": sans_h, "w2": sans_h, "p": dlog(a, ref, "pc"), "ref": ref}
    return out


def calculer(D):
    import m27_corpus as C
    ratio = {}
    for k, (brut, cat) in {"cadre": (CONFIG["brut_cadre"], "prive_cadre"),
                           "journaliste": (CONFIG["brut_journaliste"], CONFIG["categorie_journaliste"])}.items():
        n, i = net_et_imposable(brut, cat)
        ratio[k] = (n / brut, i / brut)
    sc = scenarios(D)
    ref = sc["référence"]["ref"]
    n_mois = CONFIG["credit_duree_ans"] * 12
    mens = mensualite(CONFIG["credit_capital"], CONFIG["credit_taux"], n_mois)
    rows = []
    rd2026 = None
    for nom, s in sc.items():
        variantes = {"central": {}}
        if nom.startswith("Mélenchon"):
            variantes = {"central": {}, "barème modéré": {"bareme": "modere"}, "barème fort": {"bareme": "fort"},
                         "diffusion du SMIC haute": {"dif": "haute"}, "sans allocation journaliste [non annoncé]": {"journaliste": False}}
        if nom.startswith("Philippe"):
            variantes = {"central": {}, "journaliste : 2 h supplémentaires/semaine": {"hs": True}}
        for vnom, opt in variantes.items():
            for hor, t in ([("2026", 2026)] if nom == "référence" else []) + list(ANNEES.items()):
                gw = ref.salaire[t] / ref.salaire[2026]
                pidx_ref = ref.pc[t - 1] / ref.pc[2025]          # indexation du barème sur l'inflation passée
                w1 = float(s["w1"][t]); w2 = float(s["w2"][t])
                if opt.get("dif") == "haute":
                    w1 += np.log1p(0.05 * H_SMIC) - 0.0; w2 += np.log1p(0.20 * H_SMIC) - np.log1p(0.10 * H_SMIC)
                p = float(s["p"][t]); pp = float(s["p"][t - 1])
                b1 = CONFIG["brut_cadre"] * gw * np.exp(w1); b2 = CONFIG["brut_journaliste"] * gw * np.exp(w2)
                hs = 0.0
                if opt.get("hs") and t >= 2028:
                    hs = b2 * 2 / 35 * 1.25                           # heures supplémentaires majorées de 25 %
                n1, i1 = b1 * ratio["cadre"][0], b1 * ratio["cadre"][1]
                n2, i2 = b2 * ratio["journaliste"][0], b2 * ratio["journaliste"][1]
                if hs:
                    n2 += hs * (1 - 0.0)                              # exonération des cotisations salariales (H06)
                    i2 += hs
                idx = pidx_ref * np.exp(pp)
                bar = None
                bnom = opt.get("bareme", s.get("bareme"))
                if bnom and t >= 2028:                                # barème 14 tranches dès 2027 dans le corpus (IR acquitté en 2028)
                    k_ = 11_600 / 11_294 * idx
                    bar = [(x * k_, r) for x, r in C.BAREMES_IR_14[bnom]]
                ir = impot_couple(i1, i2, idx, bar, opt.get("journaliste", True), hs_exoneres=min(hs, 7_500 * idx))
                rd = n1 + n2 - ir
                if rd2026 is None and nom == "référence" and t == 2026:
                    rd2026 = rd
                prix = ref.pc[t] / ref.pc[2026] * np.exp(p)
                dep = CONFIG["depenses_courantes_part_rd_2026"] * (rd2026 or rd) * prix
                k = (t - CONFIG["credit_debut"]) * 12 + 12
                rows.append({"scénario": nom, "variante": vnom, "horizon": hor, "année": t, "brut cadre": b1,
                             "brut journaliste": b2, "net cadre": n1, "net journaliste": n2, "impôt sur le revenu": ir,
                             "revenu disponible": rd, "indice des prix (2026 = 1)": prix, "revenu disponible réel (€ 2026)": rd / prix,
                             "mensualités": 12 * mens, "dépenses courantes": dep, "capacité d'épargne": rd - 12 * mens - dep,
                             "taux d'effort (%)": 100 * mens / ((n1 + n2 - ir) / 12),
                             "capital restant dû": max(0.0, crd(CONFIG["credit_capital"], CONFIG["credit_taux"], n_mois, k)),
                             "mensualité réelle (€ 2026)": mens / prix})
    df = pd.DataFrame(rows)
    return df, ratio, mens


def taux(D):
    """Taux souverain, bancaire et accessible au ménage. Ancrage : taux moyen des crédits à 25 ans observé en octobre
    2026 (3,57 %, Observatoire Crédit Logement/CSA) diminué de la décote de profil [H] ; évolution ensuite selon l'OAT
    de la référence et l'écart d'OAT dû au programme dans le régime « BCE et prime », transmis avec un an de retard.
    La marge bancaire est supposée constante [H] (une prime bancaire variable est testée par les scénarios ± 1 point)."""
    ANCRE = 3.57 - CONFIG["decote_profil"]
    rows = []
    for c, nom in (("melenchon", "Mélenchon (LFI)"), ("le_pen", "Le Pen (RN)"), ("philippe", "Philippe (Horizons)")):
        tr = D[c]["trajectoires"]
        a, b = tr["A:regime:R2 + BCE et prime"], tr["A:regime:R2 + BCE et prime|ref"]
        a, b = a.copy(), b.copy()
        a["mon_oat"] = a.mon_oat.fillna(4.89); b["mon_oat"] = b.mon_oat.fillna(4.89)   # avant 2027 : niveau initial
        o26 = 4.89
        for hor, t in ANNEES.items():
            l = t - 1 if (t - 1) in a.index else t
            d_oat = float(a.mon_oat[t] - b.mon_oat[t])
            d_oat_l = float(a.mon_oat[l] - b.mon_oat[l])
            ref_l = ANCRE + float(b.mon_oat[l]) - o26
            rows.append({"programme": nom, "horizon": hor, "OAT de la référence (%)": float(b.mon_oat[t]),
                         "écart d'OAT dû au programme (pt)": d_oat, "taux accessible, référence (%)": ref_l,
                         "taux accessible, programme (%)": ref_l + d_oat_l})
    return pd.DataFrame(rows)


def grille_renegociation():
    n_mois = CONFIG["credit_duree_ans"] * 12
    rows = []
    for an in (2027, 2031, 2036):
        k = (an - CONFIG["credit_debut"]) * 12
        c = crd(CONFIG["credit_capital"], CONFIG["credit_taux"], n_mois, k)
        for tn in (1.5, 2.0, 2.5, 2.8, 3.0, 3.4, 4.0, 5.0):
            g, couts = renegociation(c, n_mois - k, CONFIG["credit_taux"], tn / 100)
            rows.append({"année": an, "capital restant dû": c, "nouveau taux (%)": tn, "coûts": couts, "gain net": g})
    d = pd.DataFrame(rows)
    seuils = {}
    for an, g in d.groupby("année"):
        k = (an - CONFIG["credit_debut"]) * 12
        c = float(g["capital restant dû"].iloc[0])
        lo, hi = 0.5, 3.4
        for _ in range(40):
            mid = (lo + hi) / 2
            if renegociation(c, n_mois - k, CONFIG["credit_taux"], mid / 100)[0] > 0:
                lo = mid
            else:
                hi = mid
        seuils[an] = lo
    return d, seuils


if __name__ == "__main__":
    D = charger()
    df, ratio, mens = calculer(D)
    df.to_csv(OUT / "menage_trajectoires.csv", index=False)
    tx = taux(D); tx.to_csv(OUT / "menage_taux.csv", index=False)
    g, seuils = grille_renegociation(); g.to_csv(OUT / "menage_renegociation.csv", index=False)
    json.dump({"ratios_net_imposable": ratio, "mensualite": mens, "seuils_renegociation": seuils, "config": CONFIG},
              open(OUT / "menage_meta.json", "w"), indent=1, ensure_ascii=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    print(df[df.variante == "central"][["scénario", "horizon", "brut cadre", "brut journaliste", "impôt sur le revenu",
                                         "revenu disponible", "revenu disponible réel (€ 2026)", "capacité d'épargne"]].round(0))
    print(tx.round(2)); print(seuils, mens)
