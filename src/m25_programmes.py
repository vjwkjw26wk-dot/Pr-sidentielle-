"""M25 — Programmes de politique économique pour le moteur de la phase 5 (lot 5.3).

Pont entre le catalogue de mesures du simulateur (simulateur/catalogue.py : curseurs → mesures ; executer.construire :
mesures → exogènes) et le moteur à régimes (M23). Les mesures sont traduites UNE FOIS, sur l'environnement de même
configuration à convention de dépense historique (celle du simulateur), puis transférées sous forme d'écarts
(rapports pour les volumes et les prix, différences pour les autres grandeurs) à n'importe quel environnement : les
programmes deviennent comparables sous tous les régimes et toutes les variantes d'environnement.

Microsimulation des ménages (OpenFisca, M10) : les montants statiques (impôts, prestations, ajustement de consommation
par décile) ne dépendent que de la législation et des microdonnées ; ils sont repris des calculs déjà faits pour le
même programme (phase31/resultats/strategies_v08_<programme>.json, configuration centrale) au lieu de relancer la
microsimulation (≈ 4 Go, plusieurs minutes). Un programme nouveau devra passer une fois par la microsimulation.
"""
from __future__ import annotations

import copy
import json
import pathlib
import sys
import types

import numpy as np
import pandas as pd

RACINE = pathlib.Path(__file__).resolve().parents[1]
MULTIPLICATIFS = {"conso_publique", "autres_investissements", "population_active", "demande_mondiale", "prix_mondial",
                  "taux_cotisations", "prestations_volume"}
BASE_CURSEURS = {"ir_t1": 11, "ir_t4": 45, "taux_is": 25.8, "temps_travail": 35, "age_legal": 64}


def strategies() -> dict:
    """Leviers des stratégies S1-S5 (phase 3, définitions inchangées), en valeurs de curseurs."""
    o = json.loads((RACINE / "phase3" / "resultats" / "optimisation_v07.json").read_text())["strategies"]
    out = {}
    for k, s in o.items():
        cur = {}
        for lev, v in s["leviers"].items():
            val = BASE_CURSEURS.get(lev, 0.0) + v
            cur[lev] = round(val) if lev == "age_legal" else round(val, 2)
        out[k] = {"curseurs": cur, "libelle": s.get("libelle", k)}
    return out


def _statique(nom):
    f = RACINE / "phase31" / "resultats" / f"strategies_v08_{nom}.json"
    if not f.exists():
        return None
    return (json.loads(f.read_text()).get("central") or {}).get("statique")


def _module_microsimulation_fige():
    """Remplace M10 pendant la traduction : aucune microsimulation (les montants sont réinjectés ensuite)."""
    m = types.ModuleType("m10_couplage")
    m.PRESTATIONS = []
    m.evaluer = lambda *a, **k: {"ir_net": 0.0}
    m.mesure_pour_m8 = lambda base, r: {"impots": 0.0, "prestations": 0.0}
    m.csg_foyers = lambda *a, **k: (None, 0.0)
    m.reforme_analytique = lambda r, d, tot: r
    m.total_prestation = lambda *a, **k: 0.0
    m.extra_prestation = lambda *a, **k: (lambda *x, **y: 0.0)
    m.extra_profil = lambda *a, **k: (lambda *x, **y: 0.0)

    def distribution(base, r, extra=None):
        d = pd.DataFrame({"decile": [1]})
        d.attrs = {}
        return d
    m.distribution = distribution
    return m


# Mesures du catalogue sans curseur d'interface, utilisables par la traduction des programmes (corpus, phase 6)
MESURES_HORS_CURSEURS = {
    "investissement_hors_apu": lambda v: {"type": "investissement_hors_apu", "parametres": {"md": v}},
    # v1.1 : recette avec érosion d'assiette, montée en charge et incidence (simulateur/executer.py, RECETTES_CIBLEES)
    "recette_ciblee": lambda v: {"type": "recette_ciblee", "parametres": dict(v)},
    # v1.2 : barème IR complet (L05), baisse des effectifs du RSA (H08)
    "bareme_ir_complet": lambda v: {"type": "bareme_ir_complet", "parametres": dict(v)},
    "rsa_effectifs": lambda v: {"type": "rsa_effectifs", "parametres": {"baisse": float(v)}},
    # v1.2 : scénarios de l'investissement LFI (C) — montants en Md€ de 2025 par an
    "scenario_fonctionnement": lambda v: {"type": "depense_fonction", "parametres": {"fonction": "autres", "md": float(v)}},
    "scenario_transferts": lambda v: {"type": "transfert_md", "parametres": {"md": float(v)}},
    "scenario_subventions": lambda v: {"type": "impots_production", "parametres": {"md": -float(v)}},
    "scenario_investissement_public": lambda v: {"type": "investissement_public", "parametres": {"md": float(v)}},
    # réforme des retraites complète : v = {"age", "mode", "duree", "duree_mode", "groupe", "groupe_part"}
    "retraites": lambda v: {"type": "age_legal", "parametres": dict(v)},
}


def traduire(curseurs: dict, env_hist, nom: str = "programme", statique: dict | None = None,
             microsimulation: str = "reprise", debuts: dict | None = None) -> dict:
    """Exogènes de référence et du programme sur l'environnement `env_hist` (convention historique), via le simulateur.
    Renvoie le dictionnaire des écarts transférables.

    microsimulation : "reprise" (montants statiques enregistrés des stratégies S1-S5, M10 figé) ou "calcul" (M10 et
    OpenFisca exécutés pour ce programme : programmes des candidats).
    debuts : {curseur: première année d'application} (défaut : convention du simulateur)."""
    sys.path[:0] = [str(RACINE), str(RACINE / "rapport")]
    from simulateur import executer as X, catalogue as CAT
    import m14_heterogeneite as H14
    CUR = {c["cle"]: c for c in CAT.CURSEURS}
    CUR.update({k: {"mesure": f} for k, f in MESURES_HORS_CURSEURS.items()})
    mesures = []
    # curseurs : {curseur: valeur} ou liste de (curseur, valeur, début ou None) — la liste permet plusieurs mesures de
    # même type avec des calendriers différents (programmes des candidats, variantes institutionnelles de M26)
    items = curseurs.items() if isinstance(curseurs, dict) else [(a, v) for a, v, *_ in curseurs]
    debs = [None] * len(items) if isinstance(curseurs, dict) else [(x[2] if len(x) > 2 else None) for x in curseurs]
    for (a, v), d0 in zip(items, debs):
        m_ = CUR[a]["mesure"](v)
        d0 = d0 if d0 is not None else (debuts or {}).get(a)
        if d0 is not None:
            m_["parametres"]["debut"] = int(d0)
        mesures.append(m_)
    if microsimulation == "calcul":
        env_hist.activer()
        ref, var, ans, info = X.construire(sc_ := {"nom": nom, "horizon": env_hist.fin, "hypotheses": {
            "europe": False, "incertitude": 0, "profils": False, "distribution_dynamique": False}, "mesures": mesures},
            env_hist.mod, central=env_hist.reference)
        mm = copy.deepcopy(var.mesure_menages) if var.mesure_menages else None
        if mm:
            mm.setdefault("variante_pmc", "central"); mm.setdefault("variante_distribution", "central")
        return {"ecarts": _ecarts(ref, var), "mesure_menages": mm, "curseurs": curseurs if isinstance(curseurs, dict)
                else [list(x) for x in curseurs], "nom": nom, "comportements": info.get("comportements"),
                "microsimulation_reprise": False, "debuts": debuts or {},
                "distribution": info.get("distribution"), "inegalites": info.get("inegalites"),
                "groupes": info.get("groupes"), "statique": info.get("statique"), "regle_age": info.get("regle_age")}
    sc = {"nom": nom, "horizon": env_hist.fin, "hypotheses": {"europe": False, "incertitude": 0, "profils": False,
                                                               "distribution_dynamique": False}, "mesures": mesures}
    statique = statique if statique is not None else _statique(nom)
    env_hist.activer()
    sauv_m10, sauv_aj = sys.modules.get("m10_couplage"), H14.ajustement_conso
    sys.modules["m10_couplage"] = _module_microsimulation_fige()
    H14.ajustement_conso = lambda *a, **k: 0.0
    try:
        ref, var, ans, info = X.construire(sc,
                                           env_hist.mod, central=env_hist.reference)
    finally:
        if sauv_m10 is not None:
            sys.modules["m10_couplage"] = sauv_m10
        else:
            sys.modules.pop("m10_couplage", None)
        H14.ajustement_conso = sauv_aj
    mm = copy.deepcopy(var.mesure_menages) if var.mesure_menages else None
    micro = any(m["type"] in ("bareme_ir", "bareme_ir_complet", "csg", "rsa", "prime_activite", "allocations_familiales", "aides_logement",
                              "minimum_vieillesse", "tva", "tva_reduite", "taxe_carbone", "pfu", "isf", "indexation_pensions")
                for m in mesures)
    if micro:
        if statique is None:
            raise ValueError(f"{nom} : mesures des ménages sans résultats de microsimulation enregistrés")
        mm = mm or {"impots": 0.0, "prestations": 0.0, "annee": 2024, "debut": X.debut_socio_fiscal(mesures)}
        mm["impots"] = float(statique["impot_revenu_M€"])
        mm["prestations"] = float(statique["prestations_versees_M€"])
        mm["conso"] = float(statique["ajustement_conso_M€"])
        mm.setdefault("variante_pmc", "central"); mm.setdefault("variante_distribution", "central")
    return {"ecarts": _ecarts(ref, var), "mesure_menages": mm, "curseurs": curseurs, "nom": nom,
            "comportements": info.get("comportements"), "microsimulation_reprise": micro,
            "hors_apu": {k: info.get(k) for k in ("hors_apu_encours_Md€_2025", "hors_apu_additionnel_Md€_2025")}}


def _ecart_population_active(ref, var):
    """V7-T01 (audit V7) : la population active est transmise par composantes (M30) et un résidu, en différences
    (milliers), pour qu'un programme appliqué ensuite (M29, M30.poser) ne les efface pas."""
    pa_v, pa_r = getattr(var, "population_active", None), getattr(ref, "population_active", None)
    if pa_v is None or pa_r is None:
        return None
    tot = pa_v.sub(pa_r.reindex(pa_v.index), fill_value=0.0)
    cv, cr = getattr(var, "pa_composantes", None) or {}, getattr(ref, "pa_composantes", None) or {}
    comp = {}
    for nom, x in cv.items():
        d = x.sub(cr.get(nom, pd.Series(dtype=float)).reindex(x.index), fill_value=0.0)
        if d.abs().max() > 0:
            comp[nom] = d
    resid = tot.sub(sum(comp.values()) if comp else 0.0, fill_value=0.0)
    if not comp and resid.abs().max() == 0:
        return None
    return {"composantes": comp, "residuel": resid}


def _ecarts(ref, var) -> dict:
    out = {}
    pa = _ecart_population_active(ref, var)
    if pa is not None:
        out["population_active"] = ("population_active_v7", pa)
    for k, v in vars(var).items():
        r = getattr(ref, k, None)
        if k in ("mesure_menages", "regime_hook", "lpgf", "lpot_ref", "lk_ref", "ly_ref", "gel", "phi_impose",
                 "population_active", "pa_base", "pa_composantes"):
            continue
        if isinstance(v, pd.DataFrame):
            if r is not None and not v.equals(r):
                out[k] = ("ratio", (v / r).fillna(1.0))
        elif isinstance(v, pd.Series):
            if r is None and k in ("productivite",):
                # V7-13 : série additive (None = 0) — transmise en écart, pour se cumuler à une variante d'environnement
                out[k] = ("difference", v.copy())
            elif r is None:
                out[k] = ("valeur", v.copy())
            elif not v.equals(r):
                if k in MULTIPLICATIFS:
                    out[k] = ("ratio", (v / r.reindex(v.index)).fillna(1.0))
                else:
                    out[k] = ("difference", v.sub(r.reindex(v.index), fill_value=0.0))
        elif isinstance(v, dict) and k in ("niveaux", "calage"):
            d = {}
            for kk, s in v.items():
                s0 = (r or {}).get(kk)
                if isinstance(s, pd.Series):
                    diff = s.sub(s0, fill_value=0.0) if isinstance(s0, pd.Series) else s.copy()
                    if diff.abs().max() > 0:
                        d[kk] = diff
            if d:
                out[k] = ("dictionnaire", d)
        elif isinstance(v, dict) and k == "marges_branche":
            # V7-05 : suppléments de marge par branche {b: {année: log}} transmis en écart (additifs)
            d = {}
            for b, ser in v.items():
                s0 = (r or {}).get(b, {})
                dd = {a: x - s0.get(a, 0.0) for a, x in ser.items() if abs(x - s0.get(a, 0.0)) > 0}
                if dd:
                    d[b] = dd
            if d:
                out[k] = ("marges", d)
        elif v is not None and r is None and k in ("reindustrialisation", "comportements"):
            out[k] = ("valeur", copy.deepcopy(v))
    return out


def flux_routage(trad: dict):
    """D8 (13 déc. 2026) : flux des mesures sans contrepartie sectorielle dans le calage des recettes, reconstitués depuis
    les informations de traduction : (1) investissement additionnel hors APU (Md€ de 2025) ; (2) recettes ciblées dont
    l'assiette est le patrimoine des ménages (« patrimoine », « finance », « fraude ») et droits de succession, en part
    du PIB (le calage les ajoute en points du PIB de 2025, donc en part constante du PIB)."""
    import m7_series as S
    pib0 = float(S.macro().pib_cp[2025])
    com = trad.get("comportements") or {}
    prel = {}
    for x in com.get("recettes_ciblees", []):
        if x["assiette"] in ("patrimoine", "finance", "fraude"):
            for a, v in x["net_M€"].items():
                prel[int(a)] = prel.get(int(a), 0.0) + v / pib0
    suc = com.get("successions")
    if suc:
        deb = int(min(prel) if prel else 2027)
        for a in range(deb, 2048):
            prel[a] = prel.get(a, 0.0) + suc["net_centrale_M€"] * (0.5 if a == deb else 1.0) / pib0
    ha = (trad.get("hors_apu") or {}).get("hors_apu_additionnel_Md€_2025") or {}
    out = {"prelevements_part_pib": prel, "fbcf_hors_apu_Md2025": {int(a): float(v) for a, v in ha.items()}}
    e = (trad.get("ecarts") or {}).get("autres_investissements")
    if e and e[0] == "ratio":
        out["ratio_ai"] = {int(a): float(v) for a, v in e[1].items()}
    # routage v2 (audit A3, 13 déc. 2026) — utilisé seulement si M8.SPEC["routage_flux_v2"]
    ue = {}
    for x in com.get("recettes_ciblees", []):
        if x["assiette"] == "ue":                     # moindre contribution au budget de l'UE : le reste du monde reçoit moins
            for a, v in x["net_M€"].items():
                ue[int(a)] = ue.get(int(a), 0.0) + v / pib0
    out["ue_part_pib"] = ue
    tt = com.get("temps_travail_v11")
    if tt:                                            # exonération des heures supplémentaires : D61 rendu aux salariés
        deb = next((int(c[2]) for c in trad.get("curseurs", []) if c[0] == "temps_travail"), 2027)
        out["exoneration_menages_part_pib"] = {a: tt["exoneration_cotisations_M€"] / pib0 * (0.5 if a == deb else 1.0)
                                               for a in range(deb, 2048)}
    lam = float(com.get("incidence_impots_production_salaires") or 0.0)
    ip = {}
    for c in trad.get("curseurs", []):
        if c[0] == "impots_production":               # S11 reçoit (ou paie) toute la variation de l'impôt ; les canaux prix
            md, deb = float(c[1]), int(c[2])          # (répercussion 50 %) et salaires (incidence λ) jouent déjà par ailleurs
            for a in range(deb, 2048):
                ip[a] = ip.get(a, 0.0) - md * 1e3 * (0.5 + lam) / pib0
    out["impots_production_s11_part_pib"] = ip
    # coût public d'une hausse du SMIC (calage des recettes, 660 M€ par point) : 400 M€ d'allègements (employeurs) et
    # 260 M€ de masse salariale publique (ménages), Institut Montaigne 2022, repris de simulateur/executer.py
    for c in trad.get("curseurs", []):
        if c[0] == "smic":
            cout = float(c[1]) * 660.0
            out["smic_profits_part_pib"] = {a: 400.0 / 660.0 * cout / pib0 for a in range(int(c[2]), 2048)}
            out["smic_menages_part_pib"] = {a: 260.0 / 660.0 * cout / pib0 for a in range(int(c[2]), 2048)}
    return out


PART_POINT_INDICE = 0.57   # L2-D8d : part de la rémunération publique indexée sur le point d'indice [D, voir appliquer_ecarts]


def forfait_investissement_public(trad: dict):
    """L2-F1 : série de productivité forfaitaire ajoutée par la traduction pour l'investissement public
    (simulateur/executer.py, même formule : élasticité 0,08, capital public 55 % du PIB, dépréciation 4 %, effet
    l'année suivant l'investissement, montée en charge 1 an), à retirer quand M44 calcule le stock."""
    import m7_series as S
    pib0 = float(S.macro().pib_cp[2025])
    tot = {}
    for c in trad.get("curseurs", []):
        if c[0] != "investissement_public":
            continue
        md, debut = float(c[1]), int(c[2])
        kg, prev = 0.0, 0.0
        for a in range(2019, 2048):
            niv = 0.08 / 0.55 * kg / (pib0 / 1e3) if a > debut else 0.0
            tot[a] = tot.get(a, 0.0) + niv - prev
            prev = niv
            kg = kg * (1 - 0.04) + (md if a >= debut else 0.0)
    return tot


MONTEE_POSTES = 5          # catalogue : curseur emploi_public atteint en 5 ans


# L2-G2 : postes annoncés traduits par le corpus en dépense d'une fonction (Md€, routage au prorata de G) :
# {préfixe du nom de traduction: [(curseur, Md€ de la dépense correspondant aux postes, milliers de postes)]}
# Mélenchon L26 : 10 000 postes dans l'Éducation nationale (0,5 Md€, en totalité) ; L29 : 10 000 soignants (3 Md€ pour
# l'hôpital, dont 10 000 × 56 k€ = 0,56 Md€ de postes, le reste restant en dépense de fonctionnement) [H].
POSTES_FONCTION = {"melenchon": [("education", 0.5, 10.0), ("sante", 0.56, 10.0)]}


def postes_publics(trad: dict, ex, mod):
    """L2-G2 (13 déc. 2026) : convention homogène entre programmes — les postes publics annoncés sont traduits en
    effectifs, les économies ou dépenses non ventilées restent au prorata de la consommation publique (rémunérations et
    achats). La coupe ou la hausse de G correspondant aux postes (simulateur/_serie_g) est retirée et remplacée par
    ex.postes_publics, que M8 applique à la valeur ajoutée et à l'emploi non marchands, achats maintenus."""
    import m7_series as S
    from simulateur import executer as X
    cur = trad.get("curseurs") or {}
    debuts = dict(trad.get("debuts") or {})
    if isinstance(cur, dict):
        items = [(k, v, debuts.get(k)) for k, v in cur.items()]
    else:
        items = [(c[0], c[1], c[2] if len(c) > 2 else debuts.get(c[0])) for c in cur]
    deb = lambda d: int(d) if d is not None else X.DEBUT_DEFAUT  # noqa: E731
    blocs = []                                    # (Md€ de G à retirer, montée en ans, milliers de postes, début)
    for k, v, d in items:
        if k == "emploi_public" and float(v):
            blocs.append((float(v) * X.COUT_AGENT_PUBLIC / 1e3, MONTEE_POSTES, float(v), deb(d)))
    for pref, liste in POSTES_FONCTION.items():
        if pref in str(trad.get("nom", "")):
            for cle, md, k in liste:
                d = next((dd for c, _, dd in items if c == cle), "absent")
                if d != "absent":
                    blocs.append((md, 1, k, deb(d)))
    if not blocs:
        return
    pib0 = float(S.macro().pib_cp[2025])
    g_part = float(mod.apu.loc[mod.B].p3)
    idx = ex.conso_publique.index
    postes = pd.Series(0.0, index=idx)
    for md, montee, k, debut in blocs:
        frac = lambda t: min(1.0, (t - debut + 1) / montee) if t >= debut else 0.0  # noqa: E731
        points = md * 1e3 / pib0 * 100
        f = pd.Series({t: 1 + frac(t) * points / 100 * float(mod.macro.pib_cp[mod.B]) / g_part for t in idx})
        ex.conso_publique = ex.conso_publique / f
        postes = postes + pd.Series({t: frac(t) * k for t in idx})
    ex.postes_publics = postes
    ex.postes_publics_blocs = blocs


def paie_publique_brut(trad: dict, ex, mod):
    """L6-01 (13 déc. 2026) : la rémunération par tête des emplois non marchands suit le salaire marchand par tête de M8,
    qui est un COÛT salarial (cotisations employeurs comprises). Une variation des cotisations des employeurs privés
    (curseur cotisations_employeurs, choc de coût log(1 + md/D1 marchand)) modifiait donc la paie publique (−0,38 % en
    2036 pour −10 Md€), une économie ou une dépense artificielle. Correction : décalage permanent de la paie publique
    égal à l'opposé du choc de coût, à partir de l'année de la mesure (la paie publique suit le salaire brut)."""
    from simulateur import executer as X
    cur = trad.get("curseurs") or {}
    items = [(k, v, None) for k, v in cur.items()] if isinstance(cur, dict) else [(c[0], c[1], c[2] if len(c) > 2 else None) for c in cur]
    A0 = X.FIN_REF
    d1_m = float(mod.men.d1[A0]) - float(mod.apu.d1pay[A0])
    idx = ex.conso_publique.index
    off = pd.Series(0.0, index=idx)
    for k, v, d in items:
        if k == "cotisations_employeurs":
            d = int(d) if d is not None else X.DEBUT_DEFAUT
            off = off + pd.Series({t: (-float(np.log1p(float(v) * 1e3 / d1_m)) if t >= d else 0.0) for t in idx})
    if off.abs().sum() == 0:
        return
    niv = dict(ex.niveaux or {})
    base = niv.get("salaire_public")
    niv["salaire_public"] = off if not isinstance(base, pd.Series) else base.add(off, fill_value=0.0)
    ex.niveaux = niv


def appliquer_ecarts(trad: dict, ex, mod=None):
    ex.flux_routage = flux_routage(trad)
    for k, (mode, val) in trad["ecarts"].items():
        cur = getattr(ex, k, None)
        if mode == "ratio":
            setattr(ex, k, cur * val.reindex(cur.index).fillna(1.0) if isinstance(cur, pd.Series)
                    else cur * val.reindex(index=cur.index, columns=cur.columns).fillna(1.0))
        elif mode == "difference":
            setattr(ex, k, cur.add(val, fill_value=0.0) if cur is not None else val.copy())
        elif mode == "valeur":
            setattr(ex, k, copy.deepcopy(val))
        elif mode == "population_active_v7":
            import m30_population_active as M30
            if getattr(ex, "pa_base", None) is None:
                comps = getattr(ex, "pa_composantes", None) or {}
                ex.pa_base = ex.population_active.sub(sum(comps.values()) if comps else 0.0, fill_value=0.0)
            ex.pa_base = ex.pa_base.add(val["residuel"].reindex(ex.pa_base.index).fillna(0.0), fill_value=0.0)
            comps = dict(getattr(ex, "pa_composantes", None) or {})
            for nom, d in val["composantes"].items():
                M30.ajouter(ex, nom, d)
            if not val["composantes"]:
                comps = getattr(ex, "pa_composantes", None) or {}
                ex.population_active = ex.pa_base + (sum(comps.values()) if comps else 0.0)
        elif mode == "marges":
            cur = {b: dict(x) for b, x in (cur or {}).items()}
            for b, dd in val.items():
                cb = cur.setdefault(b, {})
                for a, x in dd.items():
                    cb[a] = cb.get(a, 0.0) + x
            setattr(ex, k, cur)
        elif mode == "dictionnaire":
            dd = dict(cur or {})
            for kk, s in val.items():
                base = dd.get(kk)
                dd[kk] = base.add(s, fill_value=0.0) if isinstance(base, pd.Series) else s.copy()
            setattr(ex, k, dd)
    if trad["mesure_menages"]:
        ex.mesure_menages = copy.deepcopy(trad["mesure_menages"])
    import m8_modele as M8
    if M8.SPEC.get("point_indice_corrige") and any(c[0] == "point_indice" for c in trad.get("curseurs", [])) \
            and ex.niveaux is not None and isinstance(ex.niveaux.get("salaire_public"), pd.Series):
        # L2-D8d (13 déc. 2026) : le point d'indice ne s'applique qu'au traitement indiciaire (hors primes et hors part
        # des contractuels non indexée) : 1 % de point d'indice ≈ 2,1 Md€ (revalorisation de 3,5 % de juillet 2022 :
        # 7,5 Md€ en année pleine, Gouvernement [D]) pour une rémunération publique de ≈ 370 Md€ (Insee, D1 des APU
        # 2023 [D]), soit 0,57 de la masse. La traduction appliquait la hausse à toute la rémunération publique.
        prog = (trad["ecarts"].get("niveaux", (None, {}))[1] or {}).get("salaire_public")
        if isinstance(prog, pd.Series):
            n2 = dict(ex.niveaux)
            n2["salaire_public"] = ex.niveaux["salaire_public"].sub((1 - PART_POINT_INDICE) * prog, fill_value=0.0)
            ex.niveaux = n2
    if M8.SPEC.get("postes_publics") and mod is not None:
        postes_publics(trad, ex, mod)
    f = M8.SPEC.get("coin_facteur")
    if f is not None and f != 1 and ex.niveaux:
        # émulateur v3 : pente de la courbe de salaire β = 0,044 (v1.2) au lieu de 0,018 : effet de long terme des
        # déterminants de la courbe WS (coin socio-fiscal, SMIC relatif) sur u* ×0,41
        ex.niveaux = {k: (v * f if k in ("coin_socio_fiscal", "smic_ws") else v) for k, v in ex.niveaux.items()}
    if M8.SPEC.get("paie_publique_brut") and mod is not None:
        paie_publique_brut(trad, ex, mod)
    if "capital_v1" in M8.SPEC.get("mecanismes", ()) and ex.productivite is not None:
        # L2-F1 : le stock de capital public est calculé par M44 ; le forfait de la traduction est retiré
        f = forfait_investissement_public(trad)
        if f:
            ex.productivite = ex.productivite.sub(pd.Series(f).reindex(ex.productivite.index).fillna(0.0), fill_value=0.0)


def programme(trad: dict):
    import m23_regimes as G
    return G.Programme(trad["nom"], lambda mod, ex: appliquer_ecarts(trad, ex, mod), json.dumps(trad["curseurs"]))
