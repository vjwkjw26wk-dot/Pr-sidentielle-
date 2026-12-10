"""M38 — Module satellite « énergie » : flux énergétiques par branche, intensités, émissions, dépendance, prix, mix.

Module satellite du cœur M8 (chantier D, décembre 2026). Il ne modifie pas le cœur : il lit les données ouvertes et le
tableau entrées-sorties de M5 et produit (i) des tableaux descriptifs, (ii) les coefficients dont l'interface M39
(`m39_industrie.traduire`) a besoin pour traduire une politique énergétique en séries d'entrée du cœur.

Sources (Eurostat, API de diffusion ; téléchargement par labo/fiches/D/d01_donnees.py, registre data/raw/_registre.json) :
  env_ac_pefasu    comptes physiques des flux d'énergie (PEFA), offre et emplois par branche NACE (64 branches +
                   ménages) et par produit énergétique (TJ), 2015-2024 [D]
  env_ac_ainah_r2  comptes d'émissions atmosphériques par branche (CO2, GES), 2015-2023 [D]
  nrg_bal_c        bilan énergétique (production, importations, exportations, consommation intérieure brute, finale) [D]
  nrg_ti_gas/oil/sff  importations par pays partenaire [D]
  nrg_bal_peh      production brute d'électricité par combustible [D]
  nrg_pc_202-205   prix du gaz et de l'électricité (ménages, non-ménages), France, Allemagne, UE [D]
  ei_bsin_q_r2     taux d'utilisation des capacités dans l'industrie (BS-ICU-PC) [D]

Équations :
  (E1) énergie utilisée par la branche j et le vecteur v : U_jv = Σ_{k∈v} PEFA_USE(j, k)            (TJ)
  (E2) intensité énergétique : ε_jv = U_jv / VA_j                                                     (TJ / M€)
  (E3) émissions de combustion : CO2_jk = PEFA_ER_USE(j, k) × f_k, f_k facteur d'émission GIEC 2006 (t CO2 / TJ)
  (E4) dépendance aux importations du vecteur v : d_v = (IMP_v − EXP_v) / GIC_v (convention Eurostat)
  (E5) concentration des fournisseurs : HHI_v = Σ_p s_vp², s_vp part du partenaire p dans les importations de v
Liens avec les produits énergétiques du TES du cœur : CPA_B (pétrole brut, gaz naturel, houille, minerais d'uranium,
importés), CPA_C19 (produits raffinés), CPA_D (électricité, gaz distribué, vapeur) — voir LIEN_TES.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

import numpy as np
import pandas as pd

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
from telechargement import jsonstat_dict  # noqa: E402

RAW = RACINE / "data" / "raw"

# ---------------------------------------------------------------------------------------------- nomenclatures
# Vecteurs énergétiques (regroupement des produits PEFA)
VECTEURS = {
    "electricite": ["P26"],
    "gaz": ["P13"],
    "petrole": ["P12", "P14", "P15", "P16", "P17", "P18", "P19", "P20", "P21"],
    "charbon": ["P08", "P09", "P10", "P11"],          # houille, lignite, gaz dérivés (cokerie, haut fourneau), coke
    "chaleur": ["P27"],
    "biomasse_dechets": ["P23", "P24", "P25", "R28", "R29"],
    "nucleaire": ["P22"],
}
# Facteurs d'émission de CO2 (t CO2 / TJ, pouvoir calorifique inférieur) : valeurs par défaut des lignes directrices du
# GIEC 2006, vol. 2, chap. 1, tableau 1.4 [L]. P10 (gaz dérivés) : mélange gaz de cokerie (44,4) et de haut fourneau
# (260) — 160 retenu [A, part du gaz de haut fourneau ≈ 55 % en énergie, non vérifiée] ; P20 : gaz de raffinerie (57,6),
# GPL (63,1), éthane (61,6) — 60 [A] ; R29 (déchets non renouvelables) : 91,7 [L]. Biomasse, biocarburants, biogaz,
# déchets renouvelables : émissions biogéniques non comptées (convention des inventaires).
FACTEURS_CO2 = {"P08": 94.6, "P09": 101.0, "P10": 160.0, "P11": 107.0, "P12": 73.3, "P13": 56.1, "P14": 69.3, "P15": 71.5,
                "P16": 73.3, "P17": 74.1, "P18": 74.1, "P19": 77.4, "P20": 60.0, "P21": 73.3, "R29": 91.7}
# Produit du TES (A64) par lequel chaque vecteur entre dans le cœur (achat du combustible) [H : correspondance CPA]
LIEN_TES = {"gaz": "CPA_B", "charbon": "CPA_B", "petrole_brut": "CPA_B", "petrole_raffine": "CPA_C19", "electricite": "CPA_D",
            "gaz_distribue": "CPA_D", "chaleur": "CPA_D", "nucleaire": "CPA_C20"}
PETROLE_BRUT, PETROLE_RAFFINE = ["P12"], ["P14", "P15", "P16", "P17", "P18", "P19", "P20", "P21"]
UE27 = ["BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR", "IT", "CY", "LV", "LT", "LU", "HU", "MT", "NL",
        "AT", "PL", "PT", "RO", "SI", "SK", "FI", "SE"]
KTEP_TJ = 41.868        # 1 ktep = 41,868 TJ [D, convention]


def _js(nom: str) -> dict:
    d = json.loads((RAW / nom).read_text(encoding="utf-8"))
    return d


def _serie(nom: str) -> tuple[pd.Series, list]:
    d = _js(nom)
    s = pd.Series(jsonstat_dict(d))
    variables = [k for k, n in zip(d["id"], d["size"]) if n > 1]
    s.index.names = variables
    return s, variables


def nace_vers_cpa(code: str) -> str:
    """Code NACE des comptes environnementaux → code produit A64 du TES de M5 (C10-C12 → CPA_C10-12, etc.)."""
    if code in ("HH", "TOTAL", "TOTAL_HH") or code.startswith("HH_"):
        return code
    return "CPA_" + re.sub(r"([_-])([A-Z])(\d)", r"\1\3", code)


def _a64() -> list:
    import m5_productif as m5
    return list(m5.A64)


# ---------------------------------------------------------------------------------------------- PEFA (E1-E3)
def pefa(annee: int, flux: str = "USE") -> pd.DataFrame:
    """Matrice branche (A64, plus « HH » ménages) × produit PEFA (TJ) pour un flux : SUP (offre), USE (emplois, y compris
    entrées de transformation), ER_USE (emplois pertinents pour les émissions = combustion)."""
    s, var = _serie("eurostat_env_ac_pefasu_FR.json")
    s = s.xs(flux, level="stk_flow").xs(str(annee), level="time") if "time" in var else s.xs(flux, level="stk_flow")
    df = s.unstack("prod_nrg")
    a64 = _a64()
    df.index = [nace_vers_cpa(c) for c in df.index]
    # L68B (loyers imputés) n'existe pas dans les comptes physiques : L − L68A [A]
    if "CPA_L" in df.index and "CPA_L68A" in df.index:
        df.loc["CPA_L68B"] = (df.loc["CPA_L"] - df.loc["CPA_L68A"]).clip(lower=0)
    lignes = [c for c in a64 if c in df.index] + ["HH"]
    return df.reindex(lignes).fillna(0.0)


def par_vecteur(m: pd.DataFrame) -> pd.DataFrame:
    """Agrège les produits PEFA d'une matrice (branches × produits) en vecteurs énergétiques."""
    return pd.DataFrame({v: m.reindex(columns=ks).fillna(0.0).sum(axis=1) for v, ks in VECTEURS.items()})


def bilan_branches(annee: int = 2022, flux: str = "USE") -> pd.DataFrame:
    """(E1) Énergie utilisée par branche A64 et par vecteur (TJ)."""
    return par_vecteur(pefa(annee, flux))


def emissions_combustion(annee: int = 2022) -> pd.DataFrame:
    """(E3) Émissions de CO2 de combustion (kt) par branche A64 (et ménages) et par produit PEFA."""
    er = pefa(annee, "ER_USE")
    f = pd.Series(FACTEURS_CO2)
    return er.reindex(columns=f.index).fillna(0.0) * f / 1000.0


def emissions_par_vecteur(annee: int = 2022) -> pd.DataFrame:
    e = emissions_combustion(annee)
    out = pd.DataFrame({"gaz": e[["P13"]].sum(axis=1), "charbon": e[VECTEURS["charbon"]].sum(axis=1),
                        "petrole_brut": e[PETROLE_BRUT].sum(axis=1), "petrole_raffine": e[PETROLE_RAFFINE].sum(axis=1),
                        "dechets": e[["R29"]].sum(axis=1)})
    out["total"] = out.sum(axis=1)
    return out


def emissions_inventaire(annee: int = 2022, polluant: str = "CO2") -> pd.Series:
    """Émissions des comptes d'émissions atmosphériques (kt ; procédés et combustion) par branche A64 et ménages."""
    s, var = _serie("eurostat_env_ac_ainah_r2_FR.json")
    s = s.xs(polluant, level="airpol").xs(str(annee), level="time")
    s.index = [nace_vers_cpa(c) for c in s.index]
    if "CPA_L" in s.index and "CPA_L68A" in s.index:
        s["CPA_L68B"] = max(float(s["CPA_L"] - s["CPA_L68A"]), 0.0)
    if "TOTAL_HH" in s.index and "TOTAL" in s.index:
        s["HH"] = float(s["TOTAL_HH"] - s["TOTAL"])      # TOTAL_HH = branches + ménages
    return s


def valeur_ajoutee(annee: int = 2022) -> pd.Series:
    """VA brute aux prix courants (M€) par produit-branche A64 (nama_10_a64 ; L68B = L − L68A)."""
    s, _ = _serie("eurostat_nama_10_a64_FR.json")
    s = s.xs("CP_MEUR", level="unit").xs("B1G", level="na_item").xs(str(annee), level="time")
    s.index = [nace_vers_cpa(c) for c in s.index]
    if "CPA_L" in s.index and "CPA_L68A" in s.index:
        s["CPA_L68B"] = float(s["CPA_L"] - s["CPA_L68A"])
    return s.reindex(_a64())


def intensites(annee: int = 2022, flux: str = "USE") -> pd.DataFrame:
    """(E2) Intensité énergétique par branche A64 et vecteur (TJ par M€ de VA), et total (hors nucléaire : le combustible
    nucléaire n'est utilisé que par la branche D)."""
    u = bilan_branches(annee, flux).drop(index="HH")
    va = valeur_ajoutee(annee).reindex(u.index)
    out = u.div(va.where(va > 0), axis=0)
    out["total_hors_nucleaire"] = u.drop(columns="nucleaire").sum(axis=1) / va.where(va > 0)
    out["va_MEUR"] = va
    return out


def vers_branches_coeur(df: pd.DataFrame) -> pd.DataFrame:
    """Agrège une table indexée par produits A64 vers les 25 branches marchandes du cœur (m7_series.BRANCHES) + NM."""
    import m7_series as S
    inv = {p: b for b, ps in S.VERS_A64.items() for p in ps}
    g = df.copy()
    g["_b"] = [inv.get(i, "NM" if str(i).startswith("CPA_") else i) for i in g.index]
    return g.groupby("_b").sum(numeric_only=True)


# ---------------------------------------------------------------------------------------------- bilan national (E4)
SIEC = {"TOTAL": "total", "C0000X0350-0370": "charbon", "G3000": "gaz", "O4000XBIO": "petrole", "RA000": "renouvelables",
        "W6100_6220": "dechets_non_renouvelables", "N900H": "nucleaire", "E7000": "electricite", "H8000": "chaleur"}


def bilan_national(annee: int = 2023) -> pd.DataFrame:
    """Bilan énergétique (ktep) par vecteur : production primaire, importations, exportations, consommation intérieure
    brute, consommations finales ; dépendance (E4)."""
    s, _ = _serie("eurostat_nrg_bal_c_FR_detail.json")
    s = s.xs(str(annee), level="time")
    df = s.unstack("siec").rename(columns=SIEC)
    t = df.T
    t["dependance_pct"] = 100 * (t.get("IMP", 0) - t.get("EXP", 0)) / t["GIC"].where(t["GIC"] != 0)
    # électricité et chaleur : vecteurs secondaires (la consommation intérieure brute n'y a pas de sens de dépendance)
    t.loc[[v for v in ("electricite", "chaleur") if v in t.index], "dependance_pct"] = np.nan
    return t


def dependance_energetique(annee: int = 2023) -> dict:
    """Taux de dépendance énergétique global, en deux conventions : (a) Eurostat (chaleur nucléaire = production primaire
    nationale) ; (b) uranium importé (chaleur nucléaire comptée en importation : la France n'extrait plus d'uranium depuis
    2001 [D, Orano/SDES])."""
    b = bilan_national(annee)
    tot = b.loc["total"]
    a = 100 * (tot["IMP"] - tot["EXP"]) / tot["GIC"]
    nuc = b.loc["nucleaire", "PPRD"]
    bb = 100 * (tot["IMP"] - tot["EXP"] + nuc) / tot["GIC"]
    fossiles = b.loc[["charbon", "gaz", "petrole"]]
    return {"annee": annee, "dependance_eurostat_pct": float(a), "dependance_uranium_importe_pct": float(bb),
            "dependance_fossiles_pct": float(100 * (fossiles["IMP"].sum() - fossiles["EXP"].sum()) / fossiles["GIC"].sum()),
            "part_fossiles_GIC_pct": float(100 * fossiles["GIC"].sum() / tot["GIC"]),
            "solde_electricite_ktep": float(b.loc["electricite", "IMP"] - b.loc["electricite", "EXP"]),
            "par_vecteur_pct": {k: float(v) for k, v in b["dependance_pct"].dropna().items()}}


def hhi(parts: pd.Series) -> float:
    """(E5) Indice de Herfindahl-Hirschman (0-10 000) d'une série de montants (non normalisée)."""
    p = parts[parts > 0]
    if p.sum() <= 0:
        return float("nan")
    s = 100 * p / p.sum()
    return float((s ** 2).sum())


_AGREGATS_NRG = {"TOTAL", "NSP", "EX_SU_OTH", "EUR_OTH", "AFR_OTH", "AME_OTH", "ASI_NME_OTH", "ASI_OTH"}


def fournisseurs_energie(annee: int = 2023) -> pd.DataFrame:
    """Concentration des fournisseurs d'énergie importée (gaz, pétrole brut, produits raffinés, charbon) : HHI par pays,
    part hors UE, premier fournisseur. Les agrégats régionaux « autres » sont exclus du HHI (borne basse) [A]."""
    lignes = []
    for nom, fichier, siec in (("gaz", "eurostat_nrg_ti_gas_FR.json", "G3000"), ("petrole_brut", "eurostat_nrg_ti_oil_FR.json", "O4100_TOT"),
                               ("produits_raffines", "eurostat_nrg_ti_oil_FR.json", "O4600XBIO"),
                               ("charbon", "eurostat_nrg_ti_sff_FR.json", "C0000X0350-0370")):
        s, var = _serie(fichier)
        s = s.xs(str(annee), level="time")
        if "siec" in s.index.names:
            s = s.xs(siec, level="siec")
        s = s.groupby(level="partner").sum()
        tot = float(s.get("TOTAL", s.drop(labels=[x for x in s.index if x in _AGREGATS_NRG], errors="ignore").sum()))
        pays = s.drop(labels=[x for x in s.index if x in _AGREGATS_NRG], errors="ignore")
        pays = pays.drop(labels=["FR"], errors="ignore")
        hors_ue = float(pays[[p for p in pays.index if p not in UE27]].sum()) + float(s.drop(labels=["TOTAL", "NSP"], errors="ignore")
                                                                                        .reindex([x for x in _AGREGATS_NRG if x not in ("TOTAL", "NSP", "EUR_OTH")]).fillna(0).sum())
        top = pays.sort_values(ascending=False)
        lignes.append({"vecteur": nom, "annee": annee, "total": tot, "hhi_pays": hhi(pays), "part_hors_ue_pct": 100 * hors_ue / tot if tot else np.nan,
                       "premier": top.index[0] if len(top) else None, "part_premier_pct": 100 * float(top.iloc[0]) / tot if tot else np.nan,
                       "trois_premiers": ", ".join(f"{p} {100 * v / tot:.0f} %" for p, v in top.head(3).items())})
    return pd.DataFrame(lignes).set_index("vecteur")


# ---------------------------------------------------------------------------------------------- prix, mix, capacités
def prix_energie(geo=("FR", "DE", "EU27_2020")) -> pd.DataFrame:
    """Prix moyens (toutes tranches) de l'électricité et du gaz, €/kWh, hors taxes et toutes taxes, par semestre."""
    out = []
    for t, siec, cons, cat in (("nrg_pc_204", "elec", "TOT_KWH", "menages"), ("nrg_pc_205", "elec", "TOT_KWH", "non_menages"),
                               ("nrg_pc_202", "gaz", "TOT_GJ", "menages"), ("nrg_pc_203", "gaz", "TOT_GJ", "non_menages")):
        s, var = _serie(f"eurostat_{t}_FR_DE_EU.json")
        s = s.xs(cons, level="nrg_cons")
        if "unit" in s.index.names:
            s = s.xs("KWH", level="unit")
        for (tax, g, per), v in s.items():
            if g in geo and tax in ("X_TAX", "I_TAX"):
                out.append({"vecteur": siec, "categorie": cat, "taxes": tax, "geo": g, "semestre": per, "eur_kwh": v})
    return pd.DataFrame(out)


def elasticite_prix_elec_gaz(geo="EU27_2020", categorie="non_menages") -> dict:
    """Élasticité descriptive (MCO en log, semestres 2019-2026) du prix de l'électricité hors taxes au prix du gaz hors
    taxes [E fragile : 15 points, corrélation sans identification causale ; le prix de gros européen est fixé par les
    centrales au gaz en période de pointe]."""
    p = prix_energie((geo,))
    p = p[(p.taxes == "X_TAX") & (p.categorie == categorie)].pivot_table(index="semestre", columns="vecteur", values="eur_kwh").dropna()
    x, y = np.log(p["gaz"].to_numpy()), np.log(p["elec"].to_numpy())
    X = np.column_stack([np.ones_like(x), x])
    b, res, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b
    s2 = float(e @ e) / max(len(y) - 2, 1)
    se = float(np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1]))
    return {"geo": geo, "categorie": categorie, "elasticite": float(b[1]), "ecart_type": se, "n": int(len(y)),
            "periode": f"{p.index[0]}-{p.index[-1]}"}


MIX = {"N900H": "nucleaire", "RA100": "hydraulique", "RA300": "eolien", "RA410": "solaire_thermique", "RA420": "solaire_pv",
       "G3000": "gaz", "C0000X0350-0370": "charbon", "O4000XBIO": "fioul", "R5110-5150_W6000RI": "bioenergies",
       "W6100_6220": "dechets_non_renouvelables", "RA200": "geothermie"}


def mix_electrique(annee: int = 2023) -> pd.Series:
    """Parts (%) de la production brute d'électricité par filière."""
    s, _ = _serie("eurostat_nrg_bal_peh_FR.json")
    s = s.xs(str(annee), level="time")
    tot = float(s["TOTAL"])
    return (100 * s.drop("TOTAL") / tot).rename(index=MIX).sort_values(ascending=False)


def tuc_industrie() -> pd.Series:
    """Taux d'utilisation des capacités dans l'industrie manufacturière (%, CVS, moyenne annuelle, enquête européenne)."""
    s, _ = _serie("eurostat_ei_bsin_q_r2_FR.json")
    s.index = s.index.get_level_values(-1) if isinstance(s.index, pd.MultiIndex) else s.index
    a = s.groupby(s.index.str[:4]).mean()
    a.index = a.index.astype(int)
    return a


# ---------------------------------------------------------------------------------------------- liens avec le TES
def couts_energie_tes(T) -> pd.DataFrame:
    """Part des produits énergétiques (B, C19, D) dans les coûts de production de chaque produit-branche (TES de M5,
    M€ courants) : directe, et totale (directe + indirecte, par l'inverse de Leontief : variation relative du prix de
    production pour une hausse de 100 % du prix des énergies importées et des coûts des branches énergétiques)."""
    P, Ad, Am, av = T.coefficients()
    E = [p for p in ("CPA_B", "CPA_C19", "CPA_D") if p in P]
    i = [P.index(p) for p in E]
    x = T.x[P]
    direct = pd.DataFrame({p: (T.Zd.loc[p, P] + T.Zm.loc[p, P]) / x for p in E})
    direct["energie_directe"] = direct.sum(axis=1)
    direct["energie_importee_directe"] = T.Zm.loc[E, P].sum(axis=0) / x
    # hausse de 10 % des prix d'importation des trois produits : effet total sur les prix de production
    choc = pd.Series(0.0, index=P)
    choc[E] = 0.10
    direct["prix_si_import_energie_+10pct"] = T.prix(choc_import=choc) - 1
    return direct


def contenu_carbone_tes(T, annee_emissions: int = 2022) -> pd.DataFrame:
    """Intensité CO2 directe (t / M€ de production, émissions de combustion + inventaire) et totale (Leontief : émissions
    directes et indirectes induites sur le territoire par 1 M€ de demande finale de produit intérieur)."""
    P, Ad, _, _ = T.coefficients()
    x = T.x[P].to_numpy()
    comb = emissions_par_vecteur(annee_emissions)["total"].reindex(P).fillna(0.0).to_numpy()
    inv = emissions_inventaire(annee_emissions, "CO2").reindex(P).fillna(0.0).to_numpy()
    L = np.linalg.inv(np.eye(len(P)) - Ad)
    d_c, d_i = 1000 * comb / x, 1000 * inv / x
    return pd.DataFrame({"co2_combustion_kt": comb, "co2_inventaire_kt": inv, "intensite_directe_t_MEUR": d_i,
                         "intensite_totale_t_MEUR": d_i @ L, "intensite_combustion_t_MEUR": d_c}, index=P)


def assiette_carbone(annee: int = 2022, perimetre: str = "tout") -> dict:
    """Assiette (kt CO2) d'un prix du carbone sur les combustibles fossiles, par vecteur, et sa ventilation par produit
    importé du TES (CPA_B : gaz, charbon, pétrole brut raffiné en France ; CPA_C19 : produits raffinés importés).
    perimetre = "tout" (toutes les émissions de combustion fossile, ménages compris) ou "hors_ets" (hors couverture
    estimée du système européen d'échange de quotas, COUVERTURE_ETS [A])."""
    e = emissions_par_vecteur(annee)
    if perimetre == "hors_ets":
        cov = pd.Series(COUVERTURE_ETS).reindex(e.index).fillna(0.0)
        e = e.mul(1 - cov, axis=0)
    elif perimetre != "tout":
        raise ValueError(perimetre)
    # principe territorial : les soutes internationales des transporteurs résidents (achetées hors de France ou exonérées,
    # convention de Chicago) sont hors assiette
    terr = pd.Series(PART_TERRITORIALE).reindex(e.index).fillna(1.0)
    e = e.mul(terr, axis=0)
    tot = e.drop(columns="total").sum()
    return {"annee": annee, "perimetre": perimetre, "kt": {k: float(v) for k, v in tot.items()}, "total_kt": float(tot.sum()),
            "par_branche_kt": e["total"]}


# Part territoriale des émissions de combustion des transporteurs résidents (comptes en principe de résidence) [A] :
# CITEPA (inventaire Secten 2023) : aérien domestique ≈ 4,5 Mt contre ≈ 17 Mt pour les vols internationaux au départ ;
# maritime domestique ≈ 1 Mt ; la branche H50 des comptes (≈ 27 Mt) est dominée par les soutes des armateurs résidents.
PART_TERRITORIALE = {"CPA_H50": 0.1, "CPA_H51": 0.25}
# Couverture approchée du SEQE-UE (part des émissions de combustion de la branche couverte) [A] : ordre de grandeur des
# émissions vérifiées des installations françaises (registre de l'Union) rapportées aux comptes d'émissions par branche ;
# non estimé ligne à ligne (à remplacer par la table de passage EUTL-NACE de l'AEE si elle devient accessible).
COUVERTURE_ETS = {"CPA_D": 0.95, "CPA_C19": 1.0, "CPA_C24": 0.95, "CPA_C23": 0.9, "CPA_C20": 0.8, "CPA_C17": 0.8,
                  "CPA_C10-12": 0.4, "CPA_B": 0.5, "CPA_H51": 0.3}


# ---------------------------------------------------------------------------------------------- réponse des émissions
# Élasticités-prix de la demande d'énergie (méta-analyse de Labandeira, Labeaga et López-Otero 2017, Energy Policy 102,
# 549-568 : moyenne court terme −0,21, long terme −0,61, toutes énergies) [L] ; fourchette d'usage : long terme −0,3 à −0,9.
ELASTICITE_ENERGIE = {"court_terme": -0.21, "long_terme": -0.61}
# Prix d'usage moyens (€/kWh, 2024) : gaz et électricité calculés (nrg_pc, moyenne ménages TTC et non-ménages hors TVA) ;
# produits pétroliers : 0,16 €/kWh [A : gazole ≈ 1,70 €/l TTC en 2024 (DGEC), ≈ 10 kWh/l, entreprises hors TVA] ;
# charbon : 0,02 €/kWh [A : ≈ 150 €/t, 8 MWh/t]
PRIX_USAGE_A = {"petrole_raffine": 0.16, "charbon": 0.02}


def prix_usage_gaz(semestre: str | None = None) -> float:
    """Prix d'usage moyen du gaz en France (€/kWh) : moyenne ménages TTC et non-ménages hors taxes, dernier semestre où
    les deux sont publiés (série France « toutes tranches » incomplète : 2024-S1 au plus tard en décembre 2026)."""
    p = prix_energie(("FR",))
    p = p[p.vecteur == "gaz"]
    hh = p[(p.categorie == "menages") & (p.taxes == "I_TAX")].set_index("semestre").eur_kwh
    nh = p[(p.categorie == "non_menages") & (p.taxes == "X_TAX")].set_index("semestre").eur_kwh
    communs = sorted(set(hh.dropna().index) & set(nh.dropna().index))
    s = semestre or communs[-1]
    return 0.5 * (float(hh[s]) + float(nh[s]))


def reponse_emissions_prix(euros_tonne: float, annee: int = 2022, perimetre: str = "tout", horizon: str = "long_terme",
                           elasticite: float | None = None) -> dict:
    """Réduction des émissions de combustion qu'impliquerait un prix du carbone si la demande d'énergie fossile répondait
    à son prix (canal ABSENT du cœur, coefficients fixes) : ΔE_v/E_v = (1 + τ f_v / p_v)^ε − 1, f_v en t CO2/kWh.
    Indicateur hors modèle, non réinjecté dans le cœur (voir labo/propositions/D_substitution_energie.md)."""
    eps = ELASTICITE_ENERGIE[horizon] if elasticite is None else elasticite
    a = assiette_carbone(annee, perimetre)["kt"]
    f = {"gaz": 56.1, "petrole_raffine": 74.0, "charbon": 94.6}        # t/TJ (pétrole : moyenne gazole-essence-fioul)
    prix = {"gaz": prix_usage_gaz(), **PRIX_USAGE_A}
    out, tot0, tot1 = {}, 0.0, 0.0
    for v, ef in f.items():
        hausse = euros_tonne * ef * 3.6e-6 / prix[v]
        d = (1 + hausse) ** eps - 1
        out[v] = {"hausse_prix_pct": 100 * hausse, "variation_emissions_pct": 100 * d, "kt_evites": -a[v] * d}
        tot0 += a[v]
        tot1 += a[v] * (1 + d)
    return {"euros_tonne": euros_tonne, "elasticite": eps, "par_vecteur": out, "variation_totale_pct": 100 * (tot1 / tot0 - 1),
            "kt_evites": tot0 - tot1, "prix_usage_eur_kwh": prix}
