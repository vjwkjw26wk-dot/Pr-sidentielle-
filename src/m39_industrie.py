"""M39 — Module satellite « industrie » : dépendances matérielles, chaînes de valeur, capacités et interface avec le cœur.

Chantier D (décembre 2026). Module satellite : il lit le TES de M5, FIGARO et Comext, et traduit des politiques
énergétiques ou industrielles en séries d'entrée EXISTANTES du cœur M8 (`Exogenes.prix_import`, `reindustrialisation`,
`phi_impose`, `marges_branche`, `calage["recettes"|"depenses"]`). Il ne modifie pas `src/m8_modele.py` ; les entrées
manquantes sont décrites dans labo/propositions/D_*.md.

Sources :
  naio_10_cp1700 (M5)   TES symétrique produit × produit, France, flux intérieurs et importés, 2022 [D]
  naio_10_fcp_ip4       FIGARO (TES interpays produit × produit d'Eurostat), emplois en France par pays d'origine, 2022 [D]
  Comext DS-045409      importations françaises par produit SH4 et pays partenaire, 2022-2024 [D]

Équations :
  (I1) contenu en importations total d'un produit intérieur j (par € de demande finale) : μ_j = (1ᵀ Am L)_j,
       L = (I − Ad)⁻¹ ; direct : (1ᵀ Am)_j
  (I2) part hors UE des importations du produit i (tous emplois) : h_i = Σ_{o∉UE} M_io / Σ_o M_io (FIGARO)
  (I3) coefficients importés hors UE : Am^h_ij = Am_ij × h_ij, h_ij part hors UE de la cellule (i, j) dans FIGARO
       (les totaux restent ceux du TES de M5) ; contenu total hors UE μ^h_j = (1ᵀ Am^h L)_j
  (I4) concentration des fournisseurs : HHI_i = Σ_o (100 s_io)², s_io part du pays o dans les importations de i
"""
from __future__ import annotations

import copy
import json
import pathlib
import sys
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
import m38_energie as M38  # noqa: E402
from telechargement import jsonstat_dict  # noqa: E402

RAW = RACINE / "data" / "raw"
UE27 = M38.UE27
ANNEE_TES = 2022
# FIGARO → nomenclature A64 de M5
FIG_VERS_A64 = {"CPA_D35": ["CPA_D"], "CPA_L": ["CPA_L68A", "CPA_L68B"], "CPA_O84": ["CPA_O"], "CPA_P85": ["CPA_P"]}


# ---------------------------------------------------------------------------------------------- tables de base
_TABLES = {}


def table_es(annee: int = ANNEE_TES):
    """TES de M5 (prix courants) de l'année."""
    if annee not in _TABLES:
        import m5_productif as m5
        _TABLES[annee] = m5.TableES(m5.charger_tables(), annee)
    return _TABLES[annee]


def contenu_importe(T=None) -> pd.DataFrame:
    """(I1) Contenu en importations direct et total (direct + indirect) de chaque produit intérieur, par € de demande
    finale ; part importée des emplois du produit (pénétration)."""
    T = T or table_es()
    P, Ad, Am, _ = T.coefficients()
    L = np.linalg.inv(np.eye(len(P)) - Ad)
    emplois = T.Zd.loc[P, P].sum(axis=1) + T.Fd.loc[P].drop(columns="P6").sum(axis=1) + T.m[P] - T.Fm.loc[P, "P6"]
    return pd.DataFrame({"direct": Am.sum(axis=0), "total": Am.sum(axis=0) @ L,
                         "penetration_importations": (T.m[P] - T.Fm.loc[P, "P6"]) / emplois.where(emplois > 0),
                         "importations_MEUR": T.m[P], "production_MEUR": T.x[P]}, index=P)


# ---------------------------------------------------------------------------------------------- FIGARO (I2-I3)
_FIG = {}


def figaro(annee: int = ANNEE_TES) -> pd.Series:
    """Emplois en France (M€) indexés par (produit utilisateur ou emploi final, produit fourni, pays d'origine)."""
    if annee not in _FIG:
        d = json.loads((RAW / f"eurostat_naio_10_fcp_ip4_FR_{annee}.json").read_text(encoding="utf-8"))
        s = pd.Series(jsonstat_dict(d))
        s.index.names = ["prd_use", "prd_ava", "c_orig"]
        _FIG[annee] = s
    return _FIG[annee]


def _a64_fig(code: str) -> list:
    return FIG_VERS_A64.get(code, [code])


def importations_par_origine(annee: int = ANNEE_TES) -> pd.DataFrame:
    """Importations de la France (tous emplois : consommations intermédiaires et emplois finals intérieurs) par produit
    A64 (lignes) et pays d'origine (colonnes), M€. Exclut l'origine FR et les lignes de valeur ajoutée."""
    s = figaro(annee)
    s = s[(s.index.get_level_values("c_orig") != "FR") & (s.index.get_level_values("c_orig") != "DOM")
          & s.index.get_level_values("prd_ava").str.startswith("CPA_")]
    m = s.groupby(level=["prd_ava", "c_orig"]).sum().unstack("c_orig").fillna(0.0)
    rows = {}
    for code, v in m.iterrows():
        cibles = _a64_fig(code)
        for c in cibles:
            rows[c] = v / len(cibles)
    return pd.DataFrame(rows).T


def parts_hors_ue(annee: int = ANNEE_TES) -> pd.DataFrame:
    """(I2) Part hors UE des importations par produit, part de la Chine, des États-Unis, du Royaume-Uni et du reste du
    monde ; HHI des pays d'origine (I4) en deux bornes : « reste du monde » FIGARO exclu (borne basse, fournisseurs
    dispersés) ou compté comme un seul fournisseur (borne haute)."""
    m = importations_par_origine(annee)
    tot = m.sum(axis=1)
    hors = m[[c for c in m.columns if c not in UE27]].sum(axis=1)
    pays = m.drop(columns=[c for c in ("WRL_REST",) if c in m.columns])
    out = pd.DataFrame({"importations_MEUR": tot, "part_hors_ue": hors / tot.where(tot > 0),
                        "part_chine": m.get("CN", 0) / tot.where(tot > 0), "part_etats_unis": m.get("US", 0) / tot.where(tot > 0),
                        "part_reste_monde": m.get("WRL_REST", 0) / tot.where(tot > 0)})
    out["hhi_borne_basse"] = [float(((100 * r / t) ** 2).sum()) if t > 0 else np.nan for (_, r), t in zip(pays.iterrows(), tot)]
    out["hhi_borne_haute"] = [float(((100 * r / t) ** 2).sum()) if t > 0 else np.nan for (_, r), t in zip(m.iterrows(), tot)]
    out["premier_fournisseur"] = pays.idxmax(axis=1).where(tot > 0)
    out["part_premier"] = pays.max(axis=1) / tot.where(tot > 0)
    return out


def coefficients_hors_ue(T=None, annee: int = ANNEE_TES) -> pd.DataFrame:
    """(I3) Part hors UE de chaque cellule de consommation intermédiaire importée (produit fourni i × produit utilisateur
    j), d'après FIGARO ; à défaut (cellule nulle dans FIGARO), part hors UE du produit i tous emplois."""
    T = T or table_es()
    P = T.actifs
    s = figaro(annee)
    s = s[(s.index.get_level_values("c_orig") != "FR") & (s.index.get_level_values("c_orig") != "DOM")
          & s.index.get_level_values("prd_ava").str.startswith("CPA_") & s.index.get_level_values("prd_use").str.startswith("CPA_")]
    hors = s[~s.index.get_level_values("c_orig").isin(UE27)].groupby(level=["prd_ava", "prd_use"]).sum()
    tot = s.groupby(level=["prd_ava", "prd_use"]).sum()
    part = (hors / tot.where(tot > 0)).unstack("prd_use")
    # passage A64
    rows = {}
    for code, v in part.iterrows():
        for c in _a64_fig(code):
            rows[c] = v
    part = pd.DataFrame(rows).T
    cols = {}
    for code in part.columns:
        for c in _a64_fig(code):
            cols[c] = part[code]
    part = pd.DataFrame(cols).reindex(index=P, columns=P)
    defaut = parts_hors_ue(annee)["part_hors_ue"].reindex(P)
    return part.apply(lambda col: col.fillna(defaut)).fillna(0.0)


def contenu_importe_hors_ue(T=None, annee: int = ANNEE_TES) -> pd.DataFrame:
    """(I3) Contenu en importations hors UE, direct et total, par € de demande finale de chaque produit intérieur."""
    T = T or table_es()
    P, Ad, Am, _ = T.coefficients()
    h = coefficients_hors_ue(T, annee).loc[P, P].to_numpy()
    Amh = Am * h
    L = np.linalg.inv(np.eye(len(P)) - Ad)
    return pd.DataFrame({"direct_hors_ue": Amh.sum(axis=0), "total_hors_ue": Amh.sum(axis=0) @ L,
                         "total": Am.sum(axis=0) @ L}, index=P)


def controle_figaro(T=None, annee: int = ANNEE_TES) -> pd.DataFrame:
    """Cohérence : importations totales par produit dans FIGARO et dans le TES de M5 (même année)."""
    T = T or table_es()
    f = importations_par_origine(annee).sum(axis=1)
    m = T.m.reindex(f.index)
    return pd.DataFrame({"figaro": f, "tes_m5": m, "ecart_relatif": f / m.where(m > 0) - 1})


# ---------------------------------------------------------------------------------------------- Comext (I4)
PRODUITS_STRATEGIQUES = None   # chargé depuis labo/fiches/D/d01_donnees.py
_AGREGATS_CX = {"EXT_EA", "EXT_EA21", "EXT_EU", "EXT_EU27_2020", "INT_EA", "INT_EA21", "INT_EU", "INT_EU27_2020", "WORLD"}


def _produits_strategiques() -> dict:
    global PRODUITS_STRATEGIQUES
    if PRODUITS_STRATEGIQUES is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location("d01", RACINE / "labo" / "fiches" / "D" / "d01_donnees.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        PRODUITS_STRATEGIQUES = mod.PRODUITS_STRATEGIQUES
    return PRODUITS_STRATEGIQUES


def concentration_strategiques(annee: int = 2024) -> pd.DataFrame:
    """(I4) Produits stratégiques (SH4) : importations, part hors UE, HHI des pays fournisseurs (tous ; hors UE seuls),
    trois premiers fournisseurs."""
    d = json.loads((RAW / "comext_DS-045409_FR_strategiques_2022_2024.json").read_text(encoding="utf-8"))
    s = pd.Series(jsonstat_dict(d))
    s.index.names = ["partner", "product", "time"]
    s = s.xs(str(annee), level="time")
    ps = _produits_strategiques()
    out = []
    for prod, v in s.groupby(level="product"):
        v = v.droplevel("product")
        monde = float(v.get("WORLD", np.nan))
        ext = float(v.get("EXT_EU27_2020", np.nan))
        pays = v.drop(labels=[x for x in v.index if x in _AGREGATS_CX or len(x) != 2], errors="ignore")
        hors = pays[[p for p in pays.index if p not in UE27]]
        top = pays.sort_values(ascending=False).head(3)
        out.append({"sh4": prod, "libelle": ps.get(prod, ("?", ""))[0], "cpa": ps.get(prod, ("?", ""))[1],
                    "importations_MEUR": monde / 1e6, "part_hors_ue_pct": 100 * ext / monde if monde else np.nan,
                    "hhi_pays": M38.hhi(pays), "hhi_hors_ue": M38.hhi(hors),
                    "trois_premiers": ", ".join(f"{p} {100 * x / monde:.0f} %" for p, x in top.items())})
    return pd.DataFrame(out).set_index("sh4").sort_values("hhi_pays", ascending=False)


# ---------------------------------------------------------------------------------------------- exposition
def exposition_branches(T=None, annee_emissions: int = 2022) -> pd.DataFrame:
    """Exposition de chaque produit-branche : part de l'énergie dans les coûts (directe), effet total sur le prix de
    production d'une hausse de 10 % des prix des énergies importées, contenu en importations total et hors UE,
    intensité CO2 (directe, totale), coût d'un prix du carbone de 50 €/t en % de la production (contenu total)."""
    T = T or table_es()
    ce = M38.couts_energie_tes(T)
    ci = contenu_importe_hors_ue(T)
    cc = M38.contenu_carbone_tes(T, annee_emissions)
    out = pd.DataFrame({"energie_directe_pct": 100 * ce["energie_directe"], "energie_importee_directe_pct": 100 * ce["energie_importee_directe"],
                        "prix_si_energie_importee_+10pct": 100 * ce["prix_si_import_energie_+10pct"],
                        "contenu_importe_total_pct": 100 * ci["total"], "contenu_hors_ue_total_pct": 100 * ci["total_hors_ue"],
                        "co2_direct_t_MEUR": cc["intensite_directe_t_MEUR"], "co2_total_t_MEUR": cc["intensite_totale_t_MEUR"]})
    out["cout_carbone_50_pct_production"] = 50 * out["co2_total_t_MEUR"] / 1e6 * 100
    return out


def indicateurs_souverainete(annee_energie: int = 2023, annee_comext: int = 2024) -> dict:
    """Synthèse : dépendance énergétique, part hors UE des intrants critiques, exposition des branches."""
    T = table_es()
    d = M38.dependance_energetique(annee_energie)
    ph = parts_hors_ue()
    cs = concentration_strategiques(annee_comext)
    ci = contenu_importe_hors_ue(T)
    P = T.actifs
    # contenu importé hors UE de la demande finale intérieure (pondération : demande finale hors exportations)
    fd = (T.Fd.loc[P].drop(columns="P6").sum(axis=1))
    imp_ue = float((ci["total_hors_ue"] * fd).sum() / fd.sum())
    imp_tot = float((ci["total"] * fd).sum() / fd.sum())
    manuf = [p for p in P if p.startswith("CPA_C")]
    xm = T.x[manuf]
    return {"dependance_energetique": d,
            "part_hors_ue_importations_totales_pct": float(100 * (ph.importations_MEUR * ph.part_hors_ue).sum() / ph.importations_MEUR.sum()),
            "contenu_importe_demande_finale_pct": 100 * imp_tot, "contenu_hors_ue_demande_finale_pct": 100 * imp_ue,
            "contenu_hors_ue_industrie_manufacturiere_pct": float(100 * (ci.loc[manuf, "total_hors_ue"] * xm).sum() / xm.sum()),
            "produits_strategiques_hhi_sup_2500": [f"{k} {v.libelle}" for k, v in cs.iterrows() if v.hhi_pays > 2500],
            "produits_strategiques_hors_ue_sup_50pct": [f"{k} {v.libelle}" for k, v in cs.iterrows() if v.part_hors_ue_pct > 50]}


# ---------------------------------------------------------------------------------------------- capacités et délais
# Délais entre décision d'investissement et mise en service (années) [A : ordres de grandeur publiés, non estimés] ;
# le cœur retient DELAI_CAPACITES = 2 ans pour toute réindustrialisation (m8_modele).
DELAIS_INVESTISSEMENT = {
    "CPA_C21": (3, 5, "usine de principes actifs (Leem, rapports sur la relocalisation des médicaments)"),
    "CPA_C27": (2, 4, "gigafactory de batteries (ACC Billy-Berclau : décision 2021, production 2023-2024)"),
    "CPA_C26": (3, 5, "usine de semi-conducteurs (projet Crolles 2022-2026)"),
    "CPA_C20": (3, 5, "unité de chimie lourde (ammoniac, chlore)"),
    "CPA_C24": (3, 6, "aciérie électrique, électrolyseur (projets de décarbonation de la sidérurgie)"),
    "CPA_D": (8, 15, "réacteur nucléaire EPR2 (programme de 2022 : premières mises en service vers 2035-2038)"),
}


def transmission_capacites() -> pd.DataFrame:
    """Comment une contrainte de capacité ou d'approvisionnement se transmet au cœur (canaux existants et manquants)."""
    lignes = [
        ("TUC au-dessus de la normale", "prix de la VA (terme tucd des branches TUC_BRANCHE, désactivé par SPEC['tension_prix'] "
         "= 'aucune' en p4-p8 : effet non significatif)", "existant, inactif"),
        ("Écart de production positif", "prix des branches non industrielles (KAPPA_PRIX × écart, Phillips)", "existant"),
        ("Goulots → importations", "MU_IMPORT × variation de l'écart de production (0 en p8 ; 1 en p5x_cap)", "existant, nul en p8"),
        ("Capacité installée", "capital de branche K (investissement accélérateur + coût d'usage) ; capacités de "
         "réindustrialisation construites pendant DELAI_CAPACITES ans", "existant"),
        ("Rupture d'approvisionnement d'un intrant", "pas de rationnement en quantités dans le cœur (Leontief en demande) ; "
         "traduite en hausse du prix d'importation du produit (rente de rareté) — voir D_choc_approvisionnement.md", "manquant"),
        ("Substitution entre énergies", "coefficients techniques fixes de l'année de base (pas d'élasticité de substitution)", "manquant"),
    ]
    return pd.DataFrame(lignes, columns=["contrainte", "canal dans le cœur", "statut"])


# ---------------------------------------------------------------------------------------------- interface avec le cœur
# Paramètres de traduction (valeur, fourchette, étiquette, source) — reportés dans labo/propositions/registre_D.yaml
PARAMETRES = {
    "PART_GAZ_IMPORT_B": None,           # calculée (Comext 2711 / importations de CPA_B), voir part_gaz_dans_B()
    "ELAST_ELEC_GAZ_IMPORT": 0.0,        # transmission du prix du gaz au prix de l'électricité importée (CPA_D) ; central 0
    #                                      [H] (la France est exportatrice nette ; variante : 0,78, élasticité descriptive
    #                                      UE non-ménages 2019-2025 [E fragile], M38.elasticite_prix_elec_gaz)
    "ELAST_ELEC_GAZ_INTERIEUR": 0.0,     # transmission au prix de l'électricité produite en France (marge de la branche D) ;
    #                                      central 0 [H] (prix post-ARENH encadré par le versement nucléaire universel) ;
    #                                      variante 0,78 × part de marché non régulée [H]
    "PART_RECETTE_DOUANE_FRANCE": 0.25,  # droits de douane : ressources propres traditionnelles de l'UE, la France garde 25 %
    #                                      (frais de perception) [D, décision (UE, Euratom) 2020/2053, art. 9 : 25 %]
    "REPERCUSSION_DOUANE": 1.0,          # part du droit répercutée sur le prix d'importation [L : Amiti, Redding, Weinstein
    #                                      2019 ; Fajgelbaum et al. 2020 : répercussion quasi complète des droits américains de 2018]
}


def part_gaz_dans_B(mod=None, annee: int = 2024) -> float:
    """Part du gaz naturel (SH 2711) dans la valeur des importations du produit CPA_B du cœur, évaluée aux prix d'une
    année récente (2024 par défaut) : les coefficients du cœur sont ceux de 2022 (prix du gaz exceptionnels), on calibre
    donc le choc EN EUROS (valeur des importations de gaz de l'année récente) rapporté à la valeur des importations de
    CPA_B du cœur à la même date [A : CPA_B importé évolue avec l'indice de prix d'importation agrégé de la référence]."""
    d = json.loads((RAW / "comext_DS-045409_FR_strategiques_2022_2024.json").read_text(encoding="utf-8"))
    s = pd.Series(jsonstat_dict(d))
    s.index.names = ["partner", "product", "time"]
    gaz = float(s.get(("WORLD", "2711", str(annee)), np.nan)) / 1e6        # M€
    T = table_es()
    mB = float(T.m["CPA_B"])
    # indice de prix d'importation agrégé de la référence (identique pour tous les produits) : 2022 → année
    idx = INDICE_PM_REFERENCE.get(annee, 1.0)
    return gaz / (mB * idx)


# indice de prix d'importation de la référence (exogènes de p8 ; identique pour tous les produits) [D jusqu'en 2025]
INDICE_PM_REFERENCE = {2022: 1.0, 2023: 0.983037, 2024: 0.972917, 2025: 0.961615}


@dataclass
class Politique:
    """Politique énergétique ou industrielle à traduire en entrées du cœur. `type` :
    "prix_gaz_import"      : {"hausse": 0.5}
    "prix_carbone"         : {"euros_tonne": 50, "perimetre": "tout"|"hors_ets", "recettes": True}
    "prix_electricite"     : {"hausse": 0.1}  (prix de l'électricité produite en France : marge de la branche D)
    "relocalisation"       : {"produits": {"CPA_C21": 0.2}, "duree": 5, "surcout": 0.10, "delai": 2, "subvention": 0.0}
    "droits_douane"        : {"produits": [...] | None, "taux": 0.1}
    "choc_approvisionnement": {"produit": "CPA_C26", "part_perdue": 0.2, "elasticite_demande": 0.3, "duree": 2}
    """
    type: str
    parametres: dict = field(default_factory=dict)
    debut: int = 2027


def _multiplier_pm(ex, produit, facteurs: dict):
    """prix_import[produit] × facteur(année) ; facteurs : {année: facteur} (1 si absente)."""
    if produit not in ex.prix_import.columns:
        ex.prix_import[produit] = 1.0
    ex.prix_import[produit] = [v * facteurs.get(int(a), 1.0) for a, v in zip(ex.prix_import.index, ex.prix_import[produit])]


def _ajouter_calage(ex, cle, valeurs: dict):
    cal = ex.calage if ex.calage is not None else {}
    d = dict(cal.get(cle, {}))
    for a, v in valeurs.items():
        d[a] = d.get(a, 0.0) + v
    cal[cle] = d
    ex.calage = cal


def _annees(ex, debut):
    return [int(a) for a in ex.prix_import.index if int(a) >= debut]


def traduire(pol: Politique, mod, ex, ref: pd.DataFrame | None = None) -> dict:
    """Modifie `ex` (copie des exogènes) et renvoie un journal de traduction (montants ex ante, hypothèses).
    `ref` : trajectoire de référence du même environnement (PIB nominal pour convertir des M€ en points de PIB ; φ pour
    la relocalisation)."""
    p, t0 = pol.parametres, pol.debut
    ans = _annees(ex, t0)
    j = {"type": pol.type, "debut": t0}
    if pol.type == "prix_gaz_import":
        s = part_gaz_dans_B(mod)
        f = 1 + float(p["hausse"]) * s
        _multiplier_pm(ex, "CPA_B", {a: f for a in ans})
        el = float(p.get("elast_elec_import", PARAMETRES["ELAST_ELEC_GAZ_IMPORT"]))
        if el:
            _multiplier_pm(ex, "CPA_D", {a: (1 + float(p["hausse"])) ** el for a in ans})
        ei = float(p.get("elast_elec_interieur", PARAMETRES["ELAST_ELEC_GAZ_INTERIEUR"]))
        if ei:
            _marge(ex, "D", {a: ei * np.log1p(float(p["hausse"])) for a in ans})
        j.update(part_gaz_B=s, hausse_pm_B=f - 1, elast_elec_import=el, elast_elec_interieur=ei,
                 surcout_ex_ante_MEUR_2024=float(p["hausse"]) * s * float(table_es().m["CPA_B"]) * INDICE_PM_REFERENCE[2024])
    elif pol.type == "prix_carbone":
        j.update(_traduire_carbone(p, ex, ans, ref, mod))
    elif pol.type == "prix_electricite":
        _marge(ex, "D", {a: np.log1p(float(p["hausse"])) for a in ans})
        j.update(canal="marges_branche['D'] (rente des producteurs, profits et IS dans le cœur)")
    elif pol.type == "relocalisation":
        prods = {k: 1 - float(v) for k, v in p["produits"].items()}
        ex.reindustrialisation = {"produits": prods, "debut": t0, "duree": int(p.get("duree", 5)),
                                  "surcout": float(p.get("surcout", 0.10)), "delai": int(p.get("delai", 2))}
        if ref is not None:
            ex.phi_impose = ref["phi"]          # comportement d'importation des autres produits inchangé (convention executer)
        # investissement de capacité ex ante (même règle que le cœur : capital/VA de la branche × VA substituée) ; une
        # subvention publique (part `subvention` de cet investissement) est une dépense publique sans autre effet (la
        # relocalisation étant imposée, la subvention ne change pas la décision d'investir dans le cœur) [H]
        T = table_es()
        P = T.actifs
        import m7_series as S
        inv_b = {pp: b for b, ps in S.VERS_A64.items() for pp in ps}
        K = 0.0
        for c, f in prods.items():
            b = inv_b[c]
            va_sub = (1 - f) * float(T.m[c]) * float(T.va.loc[c, "B1G"] / T.x[c])
            K += float(mod.hist[b].k[mod.B] / mod.hist[b].q[mod.B]) * va_sub
        n = int(p.get("duree", 5))
        sub = float(p.get("subvention", 0.0))
        if sub:
            pib22 = float(mod.macro.pib_cp[mod.B])
            _ajouter_calage(ex, "depenses", {a: 100 * sub * K / n / pib22 for a in ans if a < t0 + n})
        j.update(reindustrialisation=ex.reindustrialisation, subvention=sub, capital_ex_ante_MEUR_2022=K,
                 va_substituee_MEUR_2022=sum((1 - f) * float(T.m[c]) * float(T.va.loc[c, "B1G"] / T.x[c]) for c, f in prods.items()))
    elif pol.type == "droits_douane":
        ph = parts_hors_ue()
        prods = p.get("produits") or [c for c in ex.prix_import.columns if c not in ("CPA_B", "CPA_C19", "CPA_D")]
        tau = float(p["taux"])
        rec = 0.0
        T = table_es()
        for c in prods:
            h = float(ph["part_hors_ue"].get(c, 0.0) or 0.0)
            _multiplier_pm(ex, c, {a: 1 + tau * h * PARAMETRES["REPERCUSSION_DOUANE"] for a in ans})
            rec += tau * h * float(T.m.get(c, 0.0))
        # recette : proportionnelle aux importations nominales, supposées croître comme le PIB nominal [A] ⇒ part du PIB
        # constante ; la France conserve PART_RECETTE_DOUANE_FRANCE (ressources propres de l'UE)
        pib22 = float(mod.macro.pib_cp[mod.B])
        _ajouter_calage(ex, "recettes", {a: 100 * PARAMETRES["PART_RECETTE_DOUANE_FRANCE"] * rec / pib22 for a in ans})
        j.update(produits=len(prods), recette_brute_MEUR_2022=rec, part_france=PARAMETRES["PART_RECETTE_DOUANE_FRANCE"])
    elif pol.type == "choc_approvisionnement":
        c = p["produit"]
        q, eps = float(p["part_perdue"]), float(p.get("elasticite_demande", 0.3))
        h = float(parts_hors_ue()["part_hors_ue"].get(c, 1.0))
        hausse = q * h / eps                      # prix d'équilibre de court terme : Δp/p = Δq/q / ε (demande isoélastique)
        n = int(p.get("duree", 2))
        _multiplier_pm(ex, c, {a: 1 + hausse for a in ans if a < t0 + n})
        j.update(produit=c, part_hors_ue=h, hausse_prix_import=hausse, duree=n,
                 limite="pas de rationnement en quantités dans le cœur : rente de rareté versée à l'étranger")
    else:
        raise ValueError(pol.type)
    return j


def _marge(ex, branche, valeurs: dict):
    mb = dict(ex.marges_branche or {})
    cur = dict(mb.get(branche, {}))
    for a, v in valeurs.items():
        cur[a] = cur.get(a, 0.0) + v
    mb[branche] = cur
    ex.marges_branche = mb


def _traduire_carbone(p, ex, ans, ref, mod) -> dict:
    """Prix du carbone τ (€ de 2025 par tonne de CO2) sur les combustibles fossiles, traduit EN AMONT : hausse du prix
    d'importation de CPA_B (gaz naturel, charbon, pétrole brut raffiné en France pour le marché intérieur) et de CPA_C19
    (produits raffinés importés), égale au coût du carbone qu'ils contiennent rapporté à leur valeur. La France importe la
    quasi-totalité de ses combustibles fossiles (dépendance 98 %, M38) : une taxe en amont équivaut, au premier ordre, à
    une taxe à la consommation ; les écarts (raffinés exportés, usages non énergétiques) sont mesurés dans le journal.
    Recette publique : τ × assiette (périmètre territorial), indexée sur les prix, au prorata de la répercussion
    effective des prix d'importation dans le cœur (θ), pour que la recette égale le coût supporté par les agents
    résidents l'année considérée."""
    tau = float(p["euros_tonne"])
    per = p.get("perimetre", "tout")
    T = table_es()
    a = M38.assiette_carbone(ANNEE_TES, per)
    kt = a["kt"]
    # répartition du pétrole raffiné consommé entre raffinage intérieur (brut importé, CPA_B) et produits importés (C19)
    P = T.actifs
    usage_c19 = float(T.Zd.loc["CPA_C19", P].sum() + T.Zm.loc["CPA_C19", P].sum() + T.Fd.loc["CPA_C19"].drop("P6").sum() + T.Fm.loc["CPA_C19"].drop("P6").sum())
    part_imp_c19 = float((T.Zm.loc["CPA_C19", P].sum() + T.Fm.loc["CPA_C19"].drop("P6").sum()) / usage_c19)
    co2_B = kt["gaz"] + kt["charbon"] + kt["petrole_raffine"] * (1 - part_imp_c19)       # kt
    co2_C19 = kt["petrole_raffine"] * part_imp_c19
    # τ en € de 2025 → € de 2022 (indice des prix d'importation de la référence, cohérent avec le TES)
    defl = INDICE_PM_REFERENCE[2025]
    mB, mC19 = float(T.m["CPA_B"]), float(T.m["CPA_C19"])
    taux_B = tau / defl * co2_B / 1e3 / mB            # kt × €/t = k€ ; /1e3 → M€
    taux_C19 = tau / defl * co2_C19 / 1e3 / mC19
    _multiplier_pm(ex, "CPA_B", {x: 1 + taux_B for x in ans})
    _multiplier_pm(ex, "CPA_C19", {x: 1 + taux_C19 for x in ans})
    exp_c19 = float(T.Fd.loc["CPA_C19", "P6"] / T.x["CPA_C19"])
    out = {"perimetre": per, "assiette_kt": co2_B + co2_C19, "part_importee_c19": part_imp_c19, "hausse_pm_B": taux_B,
           "hausse_pm_C19": taux_C19, "part_production_c19_exportee": exp_c19,
           "recette_ex_ante_MEUR_2025": tau * (co2_B + co2_C19) / 1e3}
    if p.get("recettes", True) and ref is not None:
        theta = float(mod.theta)
        t0 = min(ans)
        pib_vol0 = float(ref.pib[mod.B]) if mod.B in ref.index else float(mod.macro.pib[mod.B])
        rec = {}
        for x in ans:
            if x not in ref.index:
                continue
            k = x - t0
            rep = 1 - (1 - theta) ** (k + 1)              # répercussion cumulée des prix d'importation dans le cœur
            # assiette proportionnelle à l'activité (coefficients fixes du cœur) ; τ indexé sur les prix à la consommation
            assiette = (co2_B + co2_C19) * float(ref.pib[x]) / pib_vol0
            pc_idx = float(ref.pc[x] / ref.pc[2025]) if 2025 in ref.index else 1.0
            rec[x] = 100 * tau * pc_idx * assiette / 1e3 * rep / float(ref.pib_nominal[x])
        _ajouter_calage(ex, "recettes", rec)
        out["recettes_pt_pib"] = rec
    return out


# ---------------------------------------------------------------------------------------------- simulation et trace
VARIABLES_TRACE = {"pib": "log", "c": "log", "fbcf": "log", "x": "log", "m": "log", "emploi": "niv", "emploi_industrie": "niv",
                   "chomage": "niv", "pc": "log", "px": "log", "salaire": "log", "taux_marge": "niv", "recettes": "log",
                   "depenses": "log", "solde_pib": "niv", "dette_pib": "niv", "part_industrie": "niv", "solde_exterieur": "niv"}


def energie_simulee(mod, annees, consommation: pd.Series | None = None, c_base: float | None = None,
                    annee_energie: int = ANNEE_TES) -> pd.DataFrame:
    """Énergie (TJ, par vecteur) et CO2 de combustion (kt) implicites d'une trajectoire du cœur : intensités de l'année de
    base (M38, coefficients fixes, cohérent avec le cœur) × volumes de VA des 25 branches (mod.H, dernière simulation) ;
    branches non marchandes au prorata de leur VA ; ménages au prorata de la consommation en volume."""
    u = M38.bilan_branches(annee_energie, "USE").drop(columns="nucleaire")
    co2 = M38.emissions_par_vecteur(annee_energie)["total"]
    ub = M38.vers_branches_coeur(u.drop(index="HH"))
    cb = M38.vers_branches_coeur(co2.drop(index="HH").to_frame("co2"))["co2"]
    B = mod.B
    rows = []
    for t in annees:
        e = pd.Series(0.0, index=u.columns)
        c = 0.0
        for b in mod.BR:
            f = mod.H[b]["q"][t] / mod.H[b]["q"][B]
            e += ub.loc[b] * f
            c += float(cb.get(b, 0.0)) * f
        # ménages : consommation en volume rapportée à `c_base` (consommation de la référence à une date commune) ;
        # branches non marchandes : constantes [A, leur énergie est faible et peu cyclique]
        fh = float(consommation[t] / c_base) if (consommation is not None and c_base) else 1.0
        e += u.loc["HH"] * fh
        if "NM" in ub.index:
            e += ub.loc["NM"]
        c += float(co2["HH"]) * fh + float(cb.get("NM", 0.0))
        rows.append({"annee": t, **{f"energie_{k}_TJ": float(v) for k, v in e.items()}, "co2_combustion_kt": c})
    return pd.DataFrame(rows).set_index("annee")


def simuler_politique(env, pol: Politique, reg=None, ref_out: dict | None = None, horizons=(2027, 2028, 2030, 2032, 2036, 2046),
                      apres=None):
    """Simule une politique dans l'environnement `env` (p8 conseillé) sous le régime `reg` (regime_lot1("R2") par
    défaut), effort budgétaire de la référence imposé (lecture « règle figée »). Renvoie les écarts à la référence et la
    trace énergie-CO2. `apres(mod, ex, journal)` : modification complémentaire des exogènes (variantes de sensibilité :
    recyclage d'une recette, neutralisation d'un canal)."""
    import m23_regimes as G
    reg = reg or G.regime_lot1("R2")
    if ref_out is None:
        ref_out = G.simuler(env, reg)
    b = ref_out["trajectoire"]
    c0 = float(b.c.iloc[0])
    cle = ("energie_D", tuple(horizons))
    if cle not in ref_out:
        # `mod.H` contient la DERNIÈRE simulation : on resimule la référence pour lire ses volumes de branche
        G.simuler(env, reg)
        ref_out[cle] = energie_simulee(env.mod, [t for t in horizons if t in b.index], b.c, c0)
    e_ref = ref_out[cle]
    journal = {}

    def appliquer(mod, ex):
        journal.update(traduire(pol, mod, ex, ref=b))
        if apres is not None:
            apres(mod, ex, journal)
    var = G.simuler(env, reg, G.Programme(pol.type, appliquer, pol.type), effort_impose=ref_out["effort"], ref_traj=b)
    a = var["trajectoire"]
    e_var = energie_simulee(env.mod, [t for t in horizons if t in a.index], a.c, c0)
    rows = []
    for t in horizons:
        if t not in a.index:
            continue
        r = {"annee": t}
        for v, k in VARIABLES_TRACE.items():
            if v not in a:
                continue
            r[v + ("_pct" if k == "log" else "")] = float(100 * np.log(a[v][t] / b[v][t])) if k == "log" else float(a[v][t] - b[v][t])
        r["emploi_milliers"] = r.pop("emploi")
        r["emploi_industrie_milliers"] = r.pop("emploi_industrie")
        for col in e_ref.columns:
            r[col.replace("_TJ", "").replace("_kt", "") + "_pct"] = float(100 * np.log(e_var.loc[t, col] / e_ref.loc[t, col]))
        rows.append(r)
    return {"ecarts": pd.DataFrame(rows).set_index("annee"), "journal": journal, "reference": b, "variante": a}
