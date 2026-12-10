"""M37 — Métiers : demande par métier reliée aux branches du cœur, besoins de recrutement, offre de jeunes débutants,
déséquilibres et leviers (chantier C, lot 3, décembre 2026).

Le module prolonge M36 (agrégats du recensement 2022) et reste **hors du cœur** : il lit une trajectoire d'emploi par
branche du modèle bouclé (M8, configuration p8 + régime R2 : `labo/fiches/C/c0_trajectoire_branches.py`) et renvoie des
séries (emploi par métier et diplôme, postes à pourvoir, débutants, déséquilibres ; population active par
qualification et productivité pour un levier). La transmission de ces séries au cœur dépend de L2-02 (chantier A).

Méthode (« Métiers en 2030 », France Stratégie-Dares 2022, adaptée aux données ouvertes)
1. Demande par métier : E_{b,d}(t) = N_b(t)/N_b(2022) · E^RP_{b,d}(2022) · m_{b,d}(t), avec N_b l'emploi de la branche b
   dans la trajectoire du cœur (25 branches marchandes ; L, O, P, Q : emploi non marchand ventilé), E^RP la matrice du
   recensement 2022 (M36) et m_{b,d} la dérive de la part du métier d dans la branche b, estimée entre les recensements
   2011, 2016 et 2022 (fichiers détail « individus localisés à la région », Insee), avec une persistance estimée.
2. Départs en fin de carrière : stock par métier × diplôme × sexe × âge (recensement 2022) vieilli d'année en année ;
   taux de sortie par âge, sexe et année déduits du profil d'activité par génération de M9 (âge d'ouverture des droits,
   estimé sur l'enquête Emploi 2003-2019) : q(x, t) = 1 − a(x+1, t+1)/a(x, t) au-delà de 50 ans.
3. Postes à pourvoir = départs + créations nettes ; offre de jeunes débutants par diplôme et métier (taille des
   générations, projection Insee 2026 ; diplôme, emploi et métier des 25-34 ans non étudiants du recensement 2022) ;
   entrées de nouveaux immigrés en emploi (immigrés arrivés depuis moins de 5 ans, recensement 2022 ; écarts : M29).
4. Déséquilibre potentiel par métier = postes à pourvoir − jeunes débutants − nouveaux immigrés en emploi (en % de
   l'emploi) ; confronté aux tensions observées (enquête Emploi 2019-2025 : `labo/fiches/C/c2_tensions.py`).
5. Leviers → séries : places de formation par niveau (structure des sortants), apprentissage, formation continue
   (reconversions vers un métier), immigration ciblée (M29). Productivité de composition : M36.

Étiquettes : [D] donnée, [E] estimé, [L] littérature, [H] hypothèse, [A] approximation faute de données, [NV] non validé.
Lecture seule de M8, M9, M29, M36 ; aucune modification du cœur.
"""
from __future__ import annotations

import io
import pathlib
import zipfile

import numpy as np
import pandas as pd

import m36_competences as M36

RACINE = pathlib.Path(__file__).resolve().parents[1]
RAW = RACINE / "data" / "raw"
OUT = RACINE / "outputs"
FICHE = RACINE / "labo" / "fiches" / "C" / "resultats"

BASE = 2022
AGES = np.arange(15, 80)                       # âges révolus suivis (15-79 ans, champ de M36)
NIVEAUX = M36.NIVEAUX
DOMAINES = M36.DOMAINES
BRANCHES_MARCHANDES = ["A", "B", "C10-C12", "C13-C15", "C16-C18", "C19", "C20", "C21", "C22_C23", "C24_C25", "C26",
                       "C27", "C28", "C29_C30", "C31-C33", "D", "E", "F", "G", "H", "I", "J", "K", "M_N", "R-U"]
BRANCHES_NM = ["L", "O", "P", "Q"]
BRANCHES = BRANCHES_MARCHANDES + BRANCHES_NM
SEXES = {"1": "M", "2": "F"}

# ----------------------------------------------------------------------------------------------------------------
# 0. Recensements 2011, 2016, 2022 (fichiers détail ouverts, individus localisés à la région)
# ----------------------------------------------------------------------------------------------------------------
RP = {2022: ("insee_rp2022_indreg.parquet", "DIPL"),
      2016: ("insee_rp2016_indreg_csv.zip", "DIPL_15"),
      2011: ("insee_rp2011_indreg_txt.zip", "DIPL")}
# Diplômes : 2022 (M36.DIPL5) ; 2011 (01-12 aucun/CEP/BEPC, 13-14 CAP-BEP, 15-16 bac, 17 bac+2, 18 bac+3 et plus) ;
# 2016 : 4 postes seulement (A, B, C, D = supérieur : N4 et N5 confondus, codé « N45 »).
DIPL_2011 = {"01": "N1", "02": "N1", "03": "N1", "11": "N1", "12": "N1", "13": "N2", "14": "N2", "15": "N3", "16": "N3",
             "17": "N4", "18": "N5"}
DIPL_2016 = {"A": "N1", "B": "N2", "C": "N3", "D": "N45"}


def _domaine(prof: pd.Series, annee: int) -> pd.Series:
    """Domaine de métier = catégorie socioprofessionnelle à 2 positions (29 postes). PCS 2003 (2011, 2016) : les
    agriculteurs exploitants (11, 12, 13) sont regroupés en 10 comme en PCS 2020 ; les 28 autres postes ont le même code."""
    d = prof.astype(str).str[:2]
    if annee < 2020:
        d = d.where(~d.isin(["11", "12", "13"]), "10")
    return d.where(d.isin(list(DOMAINES)), "ZZ")


def _agreger_bloc(t: pd.DataFrame, annee: int) -> pd.DataFrame:
    t = t.copy()
    t["age"] = pd.to_numeric(t.AGEREV, errors="coerce")
    t = t[(t.age >= 15) & (t.age <= 79)]
    dcol = RP[annee][1]
    dip = t[dcol].astype(str)
    if annee == 2022:
        t["niveau"] = dip.map(M36.DIPL5).fillna("ZZ")
    elif annee == 2016:
        t["niveau"] = dip.map(DIPL_2016).fillna("ZZ")
    else:
        t["niveau"] = dip.map(DIPL_2011).fillna("ZZ")
    t["branche"] = t.NA38.astype(str).map(M36.NA38_BRANCHE).fillna("ZZ")
    t["domaine"] = _domaine(t.PROF, annee)
    t["statut"] = t.TACT.astype(str).map({"11": "emploi", "12": "chomage", "22": "etudes"}).fillna("inactif")
    t["sexe"] = t.SEXE.astype(str).map(SEXES).fillna("M")
    t["apprenti"] = (t.EMPL.astype(str) == "11").astype("int8")
    t["recent"] = (t.ANARR.astype(str) == "0").astype("int8")            # immigré arrivé depuis moins de 5 ans
    t["immigre"] = (t.IMMI.astype(str) == "1").astype("int8")
    t["etudiant"] = (t.ETUD.astype(str) == "1").astype("int8")
    t["poids"] = pd.to_numeric(t.IPONDI.astype(str).str.replace(",", "."), errors="coerce")
    cles = ["age", "sexe", "niveau", "domaine", "branche", "statut", "apprenti", "recent", "immigre", "etudiant"]
    return t.groupby(cles, observed=True).poids.sum().reset_index()


COLS_RP = ["AGEREV", "SEXE", "NA38", "PROF", "TACT", "EMPL", "IMMI", "ANARR", "ETUD", "IPONDI"]


def agregats_rp(annee: int = BASE, rafraichir: bool = False) -> pd.DataFrame:
    """Effectifs pondérés (personnes) par âge × sexe × diplôme × domaine × branche × statut × apprenti × immigré récent
    × immigré × étudiant, recensement `annee`. Mis en cache dans outputs/m37_rp{annee}.parquet."""
    cache = OUT / f"m37_rp{annee}.parquet"
    if cache.exists() and not rafraichir:
        return pd.read_parquet(cache)
    fichier, dcol = RP[annee]
    cols = COLS_RP + [dcol]
    blocs = []
    if fichier.endswith(".parquet"):
        import pyarrow.parquet as pq
        pf = pq.ParquetFile(RAW / fichier)
        for i in range(pf.num_row_groups):
            blocs.append(_agreger_bloc(pf.read_row_group(i, columns=cols).to_pandas(), annee))
    else:
        with zipfile.ZipFile(RAW / fichier) as z:
            nom = max((n for n in z.namelist() if n.lower().endswith((".csv", ".txt"))), key=lambda n: z.getinfo(n).file_size)
            deflate64 = z.getinfo(nom).compress_type == 9
        if deflate64:                                     # RP 2011 : compression Deflate64, lue par unzip (Info-ZIP)
            import subprocess
            proc = subprocess.Popen(["unzip", "-p", str(RAW / fichier), nom], stdout=subprocess.PIPE)
            f = proc.stdout
        else:
            f = zipfile.ZipFile(RAW / fichier).open(nom)
        try:
            for bloc in pd.read_csv(io.TextIOWrapper(f, encoding="latin-1"), sep=";", usecols=lambda c: c in cols,
                                    dtype=str, chunksize=2_000_000):
                blocs.append(_agreger_bloc(bloc, annee))
        finally:
            f.close()
    g = pd.concat(blocs).groupby(["age", "sexe", "niveau", "domaine", "branche", "statut", "apprenti", "recent",
                                  "immigre", "etudiant"], observed=True).poids.sum().reset_index()
    OUT.mkdir(exist_ok=True)
    g.to_parquet(cache)
    return g


def _emploi(g: pd.DataFrame) -> pd.DataFrame:
    return g[(g.statut == "emploi") & (g.branche != "ZZ") & (g.domaine != "ZZ")]


def matrice_branche_domaine(annee: int = BASE, g: pd.DataFrame | None = None) -> pd.DataFrame:
    """Emploi (personnes) branche × domaine, actifs occupés 15-79 ans, branche et profession connues."""
    g = agregats_rp(annee) if g is None else g
    return _emploi(g).groupby(["branche", "domaine"]).poids.sum().unstack(fill_value=0.0)


# ----------------------------------------------------------------------------------------------------------------
# 1. Dérive de la structure des métiers dans chaque branche
# ----------------------------------------------------------------------------------------------------------------
def derive_metiers(min_cellule: float = 2000.0) -> dict:
    """Dérive annuelle du logarithme de la part du domaine d dans la branche b et persistance.

    Estimation [E] : Δ1 = ln(s_2016/s_2011)/5 (même nomenclature PCS 2003) ; Δ2 = ln(s_2022/s_2016)/6 (rupture PCS 2003 →
    PCS 2020 au niveau 2 : reclassements limités, bruit sur Δ2). Persistance ρ = pente de Δ2 sur Δ1 (moindres carrés
    pondérés par l'emploi 2016, cellules ≥ `min_cellule` personnes en 2011 et 2016). Le bruit d'échantillonnage et de
    nomenclature atténue ρ : c'est le prédicteur linéaire adapté à la prévision (le bruit de Δ1 est aussi présent dans
    la dérive utilisée). Dérive retenue pour la projection : β_{b,d} = ρ · Δ2, appliquée à partir de 2022 avec une
    décroissance géométrique ρ par période de 5,5 ans (écart moyen entre recensements)."""
    s = {}
    for a in (2011, 2016, 2022):
        m = matrice_branche_domaine(a)
        s[a] = m
    idx = s[2022].stack().index
    df = pd.DataFrame({a: s[a].stack().reindex(idx) for a in s}).fillna(0.0)
    tot = {a: df[a].groupby(level=0).transform("sum") for a in s}
    part = pd.DataFrame({a: df[a] / tot[a] for a in s})
    ok = (df[2011] >= min_cellule) & (df[2016] >= min_cellule) & (df[2022] >= min_cellule)
    d1 = np.log(part[2016] / part[2011]) / 5.0
    d2 = np.log(part[2022] / part[2016]) / 6.0
    w = df[2016].where(ok, 0.0)
    x, y = d1[ok], d2[ok]
    ww = w[ok] / w[ok].sum()
    xm, ym = float((ww * x).sum()), float((ww * y).sum())
    rho = float((ww * (x - xm) * (y - ym)).sum() / (ww * (x - xm) ** 2).sum())
    res = y - (ym + rho * (x - xm))
    se = float(np.sqrt((ww * res ** 2).sum() / (ww * (x - xm) ** 2).sum() / max(len(x) - 2, 1)))
    corr = float(np.corrcoef(x, y)[0, 1])
    beta = (max(rho, 0.0) * d2).where(ok, 0.0)
    return {"beta": beta, "rho": rho, "rho_se": se, "corr": corr, "n": int(ok.sum()), "d1": d1, "d2": d2,
            "parts": part, "effectifs": df, "periode": 5.5}


_DERIVE = {}


def multiplicateurs_derive(annees, derive: dict | None = None, actif: bool = True) -> dict:
    """m_{b,d}(t) normalisés (Σ_d E_{b,d}(2022) m_{b,d}(t) = Σ_d E_{b,d}(2022)) : décroissance géométrique de la dérive."""
    m22 = matrice_branche_domaine(BASE)
    if not actif:
        return {t: pd.DataFrame(1.0, index=m22.index, columns=m22.columns) for t in annees}
    if derive is None:
        if "d" not in _DERIVE:
            _DERIVE["d"] = derive_metiers()
        derive = _DERIVE["d"]
    beta = derive["beta"].unstack().reindex(index=m22.index, columns=m22.columns).fillna(0.0)
    rho, T = max(derive["rho"], 0.0), derive["periode"]
    out = {}
    for t in annees:
        h = t - BASE
        if h <= 0:
            cum = 0.0
        elif rho <= 0:
            cum = 0.0
        else:
            k = np.log(rho) / T                                  # décroissance continue ρ^(h/T)
            cum = (np.exp(k * h) - 1) / k if abs(k) > 1e-12 else h
        m = np.exp(beta * cum)
        norm = (m22 * m).sum(axis=1) / m22.sum(axis=1)
        out[t] = m.div(norm, axis=0)
    return out


# ----------------------------------------------------------------------------------------------------------------
# 2. Emploi par branche du cœur
# ----------------------------------------------------------------------------------------------------------------
TRAJ_REFERENCE = FICHE / "c0_emploi_branches_p8R2.csv"


def emploi_branches(chemin: pathlib.Path | None = None, traj: pd.DataFrame | None = None) -> pd.DataFrame:
    """Emploi (milliers) par branche du modèle (25 marchandes + L, O, P, Q), années ≥ 2022.

    Non marchand [A] : l'emploi non marchand total du cœur est ventilé entre L, O, P et Q (Q86 + Q87-88) au prorata de
    l'emploi de base de chaque sous-branche × exp(−g_s (t − 2022)), g_s étant la productivité par tête tendancielle
    estimée par M8 (`Modele._preparer_nm`) : la demande en volume de chaque sous-branche est supposée suivre la
    consommation non marchande totale (le cœur ne publie pas l'emploi par sous-branche)."""
    d = pd.read_csv(chemin or TRAJ_REFERENCE, index_col=0) if traj is None else traj.copy()
    d = d[d.index >= BASE]
    nm = {}
    for s, comp in {"L": ["L"], "O": ["O"], "P": ["P"], "Q": ["Q86", "Q87_Q88"]}.items():
        nm[s] = sum(d[f"nm_n0_{c}"] * np.exp(-d[f"nm_g_{c}"] * (d.index - BASE)) for c in comp)
    nm = pd.DataFrame(nm)
    nm = nm.mul(d["NM_total"] / nm.sum(axis=1), axis=0)
    out = pd.concat([d[BRANCHES_MARCHANDES], nm], axis=1)
    return out


def emploi_branches_depuis_modele(mod, trajectoire: pd.DataFrame) -> pd.DataFrame:
    """Même format que `emploi_branches` à partir d'un modèle M8 qui vient de simuler (lecture de mod.H)."""
    ans = [t for t in trajectoire.index if t >= BASE]
    d = pd.DataFrame({b: {t: float(mod.H[b]["n"][t]) for t in [BASE] + ans} for b in BRANCHES_MARCHANDES})
    d["NM_total"] = trajectoire.emploi_non_marchand.reindex(d.index)
    d.loc[BASE, "NM_total"] = float(mod.n_nm0)
    for k, v in mod._preparer_nm().items():
        d[f"nm_n0_{k}"], d[f"nm_g_{k}"] = v["n0"], v["g"]
    return emploi_branches(traj=d)


def demande_metiers(eb: pd.DataFrame, derive: bool = True) -> pd.DataFrame:
    """Emploi demandé (personnes, champ du recensement 2022) par année × domaine."""
    m22 = matrice_branche_domaine(BASE)
    ans = list(eb.index)
    mult = multiplicateurs_derive(ans, actif=derive)
    rel = eb.div(eb.loc[BASE])
    out = {}
    for t in ans:
        r = rel.loc[t].reindex(m22.index).fillna(1.0)
        out[t] = (m22.mul(r, axis=0) * mult[t]).sum(axis=0)
    return pd.DataFrame(out).T


# ----------------------------------------------------------------------------------------------------------------
# 3. Taux de sortie en fin de carrière (M9)
# ----------------------------------------------------------------------------------------------------------------
_M9 = {}


def taux_sortie(annees, regle: str = "actuelle", source: str = "m9") -> dict:
    """{(sexe, t): q(âge)} sur AGES : probabilité de quitter définitivement l'emploi entre t et t+1.

    source « m9 » [E] : profil d'activité par génération estimé par M9 (âge d'ouverture des droits de la génération,
    sorties précoces, cumul) ; q(x, t) = max(0, 1 − a(x+1, t+1)/a(x, t)) pour x ≥ 50, 0 avant ; sortie complète à 79 ans.
    source « m36 » [H] : profil simplifié de M36 (contrôle, non-régression)."""
    out = {}
    if source == "m36":
        q = M36.taux_sortie_age(AGES.astype(float))
        q = np.where(AGES >= 79, 1.0, q)
        return {(s, t): q for s in ("M", "F") for t in annees}
    import m9_retraites as M9
    if "act" not in _M9:
        _M9["act"] = M9.ActiviteSeniors()
    act = _M9["act"]
    for t in annees:
        for s in ("M", "F"):
            a0 = M9.taux_age(AGES, t, 1.0, act.theta[s], regle, s)
            a1 = M9.taux_age(AGES + 1, t + 1, 1.0, act.theta[s], regle, s)
            q = np.where(AGES >= 50, np.clip(1 - a1 / np.maximum(a0, 1e-9), 0.0, 1.0), 0.0)
            q = np.where(AGES >= 79, 1.0, q)
            out[(s, t)] = q
    return out


# ----------------------------------------------------------------------------------------------------------------
# 4. Offre : jeunes débutants et nouveaux immigrés
# ----------------------------------------------------------------------------------------------------------------
AGE_ENTREE = (20, 24)          # âges simples dont la population moyenne mesure la taille d'une génération entrante [H]


def structure_jeunes(g: pd.DataFrame | None = None, ages=(25, 34)) -> dict:
    """Statistiques des jeunes non étudiants (recensement 2022) [D] : répartition par diplôme π_n, taux d'emploi par
    diplôme e_n, répartition par domaine selon le diplôme P(d|n) (actifs occupés)."""
    g = agregats_rp(BASE) if g is None else g
    j = g[(g.age >= ages[0]) & (g.age <= ages[1]) & (g.etudiant == 0) & (g.niveau != "ZZ")]
    pop = j.groupby("niveau").poids.sum()
    emp = j[j.statut == "emploi"].groupby("niveau").poids.sum()
    ed = _emploi(j).groupby(["niveau", "domaine"]).poids.sum().unstack(fill_value=0.0)
    return {"pi": pop / pop.sum(), "e": emp / pop, "p_d_n": ed.div(ed.sum(axis=1), axis=0),
            "composition_domaine": ed.T.div(ed.T.sum(axis=1), axis=0)}


def taille_generations(annees) -> pd.Series:
    """Population moyenne d'une génération à 20-24 ans (personnes ; Insee, projection centrale 2026) [D]."""
    import insee_projections as ip
    d = ip.charger("00_central")
    p = d["popF"] + d["popH"]
    return pd.Series({t: float(p.loc[AGE_ENTREE[0]:AGE_ENTREE[1], t].mean()) for t in annees})


def jeunes_debutants(annees, pi: pd.Series | None = None, g: pd.DataFrame | None = None) -> pd.DataFrame:
    """Jeunes débutants par an (personnes) : JD_{d,n}(t) = G(t) · π_n · e_n · P(d|n). Renvoie un tableau
    (année, niveau) × domaine. `pi` : structure par diplôme des générations entrantes (levier formation)."""
    sj = structure_jeunes(g)
    pi = sj["pi"] if pi is None else pi.reindex(sj["pi"].index).fillna(0.0)
    G = taille_generations(annees)
    rows = {}
    for t in annees:
        for n in sj["pi"].index:
            rows[(t, n)] = G[t] * pi[n] * sj["e"][n] * sj["p_d_n"].loc[n]
    return pd.DataFrame(rows).T.fillna(0.0)


def immigres_recents(g: pd.DataFrame | None = None, duree: float = 5.0) -> pd.Series:
    """Entrées annuelles de nouveaux immigrés en emploi par domaine (personnes) [D/A] : immigrés en emploi arrivés depuis
    moins de 5 ans (recensement 2022) / 5. Flux net des départs et des sorties d'emploi pendant les premières années :
    ordre de grandeur des entrées en emploi des nouveaux arrivants à migrations inchangées (projection Insee)."""
    g = agregats_rp(BASE) if g is None else g
    r = _emploi(g[g.recent == 1]).groupby("domaine").poids.sum() / duree
    return r.reindex(list(DOMAINES)).fillna(0.0)


def mobilite_nette(a0: int = 2011, a1: int = 2016, ages0=(25, 49)) -> pd.Series:
    """Taux annuel de mobilité nette en cours de carrière par domaine [E] : pseudo-cohortes entre deux recensements de
    même nomenclature (PCS 2003). Pour les générations âgées de `ages0` en a0 (donc ages0 + Δ en a1, Δ = a1 − a0) :
    m_d = [E_d(a1, âges + Δ) − E_d(a0, âges)] / (Δ · E_d(a0, âges)). Solde des changements de métier, des entrées en
    emploi depuis le chômage ou l'inactivité (reprises, migrations) et des sorties avant 55 ans (hors retraites) ;
    sert au « déséquilibre après mobilités » (les jeunes débutants et les départs en fin de carrière sont exclus)."""
    D = a1 - a0
    e0 = _emploi(agregats_rp(a0))
    e1 = _emploi(agregats_rp(a1))
    x0 = e0[(e0.age >= ages0[0]) & (e0.age <= ages0[1])].groupby("domaine").poids.sum()
    x1 = e1[(e1.age >= ages0[0] + D) & (e1.age <= ages0[1] + D)].groupby("domaine").poids.sum()
    return ((x1 - x0) / (D * x0)).reindex(list(DOMAINES)).fillna(0.0)


# ----------------------------------------------------------------------------------------------------------------
# 5. Projection stock-flux : départs, postes à pourvoir, déséquilibres
# ----------------------------------------------------------------------------------------------------------------
def _stock_initial(g: pd.DataFrame) -> tuple[np.ndarray, list, list]:
    e = _emploi(g[g.niveau != "ZZ"]).groupby(["domaine", "niveau", "sexe", "age"]).poids.sum()
    doms = list(DOMAINES)
    E = np.zeros((len(doms), len(NIVEAUX), 2, len(AGES)))
    for (d, n, s, a), v in e.items():
        E[doms.index(d), NIVEAUX.index(n), 0 if s == "M" else 1, int(a) - AGES[0]] += v
    return E, doms, ["M", "F"]


def _profil_entrants(g: pd.DataFrame, doms: list) -> np.ndarray:
    """Répartition par sexe et âge des entrants d'un domaine [A] : actifs occupés de 18 à 34 ans du domaine (2022)."""
    e = _emploi(g[(g.age >= 18) & (g.age <= 34)]).groupby(["domaine", "sexe", "age"]).poids.sum()
    P = np.zeros((len(doms), 2, len(AGES)))
    for (d, s, a), v in e.items():
        if d in doms:
            P[doms.index(d), 0 if s == "M" else 1, int(a) - AGES[0]] += v
    return P / P.sum(axis=(1, 2), keepdims=True)


def _composition_entrants(g: pd.DataFrame, doms: list) -> np.ndarray:
    """Diplôme des entrants d'un domaine [A] : actifs occupés de 25 à 34 ans du domaine (2022)."""
    e = _emploi(g[(g.age >= 25) & (g.age <= 34) & (g.niveau != "ZZ")]).groupby(["domaine", "niveau"]).poids.sum()
    C = np.zeros((len(doms), len(NIVEAUX)))
    for (d, n), v in e.items():
        C[doms.index(d), NIVEAUX.index(n)] += v
    return C / C.sum(axis=1, keepdims=True)


def projeter(eb: pd.DataFrame | None = None, derive: bool = True, regle: str = "actuelle", source_sortie: str = "m9",
             pi: pd.Series | None = None, immigration_sup: pd.DataFrame | None = None,
             reconversions: pd.DataFrame | None = None, g: pd.DataFrame | None = None, mobilite: bool = True) -> dict:
    """Projection annuelle 2023-… par domaine.

    Équations (par domaine d) :
      départs_d(t) = Σ_{n,s,x} E_{d,n,s,x}(t−1) · q_s(x, t−1)
      créations_d(t) = D_d(t) − D_d(t−1)                (D : demande_metiers)
      postes_d(t) = max(0, départs_d(t) + créations_d(t)) ; si départs + créations < 0, le stock survivant est réduit
      au prorata (sorties hors fin de carrière)
      E(t) = vieillissement[E(t−1)(1 − q)] + postes_d(t) · c_{d,n} · profil_{d,s,x}
      débutants_d(t) = Σ_n JD_{d,n}(t) ; immigrés_d(t) = IM_d + immigration_sup ; reconversions_d(t) (levier)
      déséquilibre_d(t) = postes_d(t) − débutants_d(t) − immigrés_d(t) − reconversions_d(t)
      après mobilités : postes_d(t) − débutants_d(t) − m_d · E_d^{25-54}(t−1) − reconversions_d(t) (m_d : mobilite_nette,
      qui inclut les entrées de migrants d'âge actif : les immigrés ne sont alors pas retranchés une seconde fois)
    Composition des entrants c_{d,n} : jeunes actifs 25-34 ans du domaine, déformée par un levier de formation au prorata
    de l'offre de débutants : c'_{d,n} ∝ c_{d,n} · JD'_{d,n}/JD_{d,n} [H]."""
    g = agregats_rp(BASE) if g is None else g
    eb = emploi_branches() if eb is None else eb
    D = demande_metiers(eb, derive=derive)
    ans = list(D.index)
    E, doms, sx = _stock_initial(g)
    D = D.reindex(columns=doms).fillna(0.0)
    # D(2022) = stock initial (même champ) ; écart résiduel (diplôme inconnu) neutralisé par un facteur par domaine
    ech = D.loc[BASE].values / np.maximum(E.sum(axis=(1, 2, 3)), 1.0)
    D = D / ech
    P = _profil_entrants(g, doms)
    C0 = _composition_entrants(g, doms)
    JD0 = jeunes_debutants(ans, g=g)
    JD = jeunes_debutants(ans, pi=pi, g=g) if pi is not None else JD0
    C = C0.copy()
    if pi is not None:
        r0 = JD0.groupby(level=1).sum().reindex(NIVEAUX).T.reindex(doms).fillna(0.0).values
        r1 = JD.groupby(level=1).sum().reindex(NIVEAUX).T.reindex(doms).fillna(0.0).values
        f = np.where(r0 > 0, r1 / np.maximum(r0, 1e-9), 1.0)
        C = C0 * f
        C = C / C.sum(axis=1, keepdims=True)
    q = taux_sortie(ans, regle, source_sortie)
    IM = immigres_recents(g).reindex(doms).values
    try:
        MOB = mobilite_nette().reindex(doms).fillna(0.0).values if mobilite else None
    except (FileNotFoundError, KeyError):
        MOB = None
    i25, i54 = 25 - AGES[0], 54 - AGES[0]
    lignes, stock_niv = [], {BASE: E.sum(axis=(0, 2, 3))}
    stock_dn = {BASE: E.sum(axis=(2, 3))}
    for t in ans[1:]:
        mob = MOB * E[..., i25:i54 + 1].sum(axis=(1, 2, 3)) if MOB is not None else np.full(len(doms), np.nan)
        Q = np.stack([q[(s, t - 1)] for s in sx])                         # (2, âges)
        sort = E * Q[None, None, :, :]
        dep = sort.sum(axis=(1, 2, 3))
        surv = E - sort
        nouveau = np.zeros_like(E)
        nouveau[..., 1:] = surv[..., :-1]
        cre = D.loc[t].values - D.loc[t - 1].values
        brut = dep + cre
        postes = np.maximum(brut, 0.0)
        tot_surv = nouveau.sum(axis=(1, 2, 3))
        red = np.where(brut < 0, D.loc[t].values / np.maximum(tot_surv, 1.0), 1.0)
        nouveau *= red[:, None, None, None]
        nouveau += postes[:, None, None, None] * C[:, :, None, None] * P[:, None, :, :]
        E = nouveau
        jd = JD.xs(t, level=0).sum(axis=0)
        jd = jd.reindex(doms).fillna(0.0).values
        im = IM.copy()
        if immigration_sup is not None and t in immigration_sup.index:
            im = im + immigration_sup.loc[t].reindex(doms).fillna(0.0).values
        rc = np.zeros(len(doms))
        if reconversions is not None and t in reconversions.index:
            rc = reconversions.loc[t].reindex(doms).fillna(0.0).values
        for i, d in enumerate(doms):
            lignes.append({"annee": t, "domaine": d, "emploi": float(E[i].sum()), "departs": float(dep[i]),
                           "creations": float(cre[i]), "postes": float(postes[i]), "debutants": float(jd[i]),
                           "immigres": float(im[i]), "reconversions": float(rc[i]),
                           "desequilibre": float(postes[i] - jd[i] - im[i] - rc[i]), "mobilite": float(mob[i]),
                           "desequilibre_apres_mobilite": float(postes[i] - jd[i] - mob[i] - rc[i])})
        stock_niv[t] = E.sum(axis=(0, 2, 3))
        stock_dn[t] = E.sum(axis=(2, 3))
    res = pd.DataFrame(lignes)
    niv = pd.DataFrame(stock_niv, index=list(NIVEAUX)).T
    return {"par_domaine": res, "emploi_par_niveau": niv, "demande": D, "doms": doms,
            "emploi_domaine_niveau": stock_dn}


def synthese(p: dict, debut: int = 2023, fin: int = 2032) -> pd.DataFrame:
    """Moyennes annuelles par domaine sur [debut, fin] (milliers) et taux en % de l'emploi."""
    r = p["par_domaine"]
    r = r[(r.annee >= debut) & (r.annee <= fin)]
    s = r.groupby("domaine")[["emploi", "departs", "creations", "postes", "debutants", "immigres", "reconversions",
                              "desequilibre", "mobilite", "desequilibre_apres_mobilite"]].mean() / 1e3
    s["desequilibre_apres_mobilite_pct"] = 100 * s.desequilibre_apres_mobilite / s.emploi
    s["taux_departs_pct"] = 100 * s.departs / s.emploi
    s["desequilibre_pct"] = 100 * s.desequilibre / s.emploi
    s["intitule"] = [DOMAINES[d] for d in s.index]
    return s.sort_values("desequilibre_pct", ascending=False)


def totaux(p: dict, debut: int = 2023, fin: int = 2032) -> dict:
    r = p["par_domaine"]
    r = r[(r.annee >= debut) & (r.annee <= fin)]
    a = r.groupby("annee")[["departs", "creations", "postes", "debutants", "immigres", "desequilibre", "mobilite",
                            "desequilibre_apres_mobilite"]].sum().mean() / 1e3
    pos = r[r.desequilibre > 0].groupby("annee").desequilibre.sum().mean() / 1e3
    out = {k: float(v) for k, v in a.items()}
    out["part_remplacement"] = out["departs"] / out["postes"] if out["postes"] else float("nan")
    out["desequilibre_positif"] = float(pos)
    return out


# ----------------------------------------------------------------------------------------------------------------
# 6. Leviers → séries pour le cœur
# ----------------------------------------------------------------------------------------------------------------
# Réponse des contrats d'apprentissage aux aides à l'embauche : estimée sur l'enquête Emploi 2019-2025
# (labo/fiches/C/c3_apprentissage.py) ; valeur reportée par `parametres_estimes()`.
PARAMETRES_ESTIMES = FICHE / "c_parametres_estimes.json"


def parametres_estimes() -> dict:
    import json
    return json.loads(PARAMETRES_ESTIMES.read_text()) if PARAMETRES_ESTIMES.exists() else {}


def levier_formation(choc_sup_pts: float, debut: int = 2030, g: pd.DataFrame | None = None) -> pd.Series:
    """Structure par diplôme des générations entrantes avec `choc_sup_pts` points de diplômés du supérieur en plus
    (N4 + N5 au prorata), pris à parts égales sur N1 et N2+N3 (convention de M36.qualite_travail) [H]. Appliqué à
    toutes les années (le paramètre `debut` sert à l'interface temporelle `series_coeur`)."""
    sj = structure_jeunes(g)
    pi = sj["pi"].copy()
    d = choc_sup_pts / 100.0
    sup = pi["N4"] + pi["N5"]
    pi["N4"] += d * pi["N4"] / sup
    pi["N5"] += d * pi["N5"] / sup
    pi["N1"] -= d / 2
    mid = pi["N2"] + pi["N3"]
    pi["N2"] -= d / 2 * pi["N2"] / mid
    pi["N3"] -= d / 2 * pi["N3"] / mid
    return pi


def levier_immigration(entrees_travail_k: float, debut: int = 2028, annees=range(2023, 2048),
                       domaines_cibles: dict | None = None, g: pd.DataFrame | None = None) -> dict:
    """Immigration professionnelle ciblée : `entrees_travail_k` milliers d'entrées par an au motif « travail » (M29,
    lecture seule) à partir de `debut`. Emplois par an (M29 : activité, chômage, réémigration, intégration) ventilés
    par domaine : `domaines_cibles` {domaine: part} ou, à défaut, structure des immigrés récents en emploi (2022).
    Renvoie {"emplois_domaine": flux annuel d'entrées en emploi (personnes) par domaine, "m29": projection}."""
    import m29_migrations as M29
    sc = M29.Scenario("C_immigration", entrees={"travail": {"delta": entrees_travail_k, "debut": debut, "montee": 1}})
    pr = M29.projeter(sc, list(annees))
    col = "emplois" if "emplois" in pr.columns else [c for c in pr.columns if c.startswith("emploi")][0]
    stock = pr[col].reindex(list(annees)).fillna(0.0)
    flux = stock.diff().fillna(stock).clip(lower=0.0)                  # entrées nettes en emploi de l'année
    unite = 1e3 if stock.abs().max() < 1e4 else 1.0                    # M29 : milliers → personnes
    if domaines_cibles:
        parts = pd.Series(domaines_cibles, dtype=float)
    else:
        parts = immigres_recents(g)
    parts = parts / parts.sum()
    em = pd.DataFrame({t: flux[t] * unite * parts for t in flux.index}).T.reindex(columns=list(DOMAINES)).fillna(0.0)
    return {"emplois_domaine": em, "m29": pr, "emplois_stock": stock * unite}


def levier_reconversions(par_an: dict, debut: int = 2027, fin: int = 2047) -> pd.DataFrame:
    """Formation continue qualifiante : `par_an` {domaine: personnes reconverties par an vers ce domaine} (par exemple
    des places supplémentaires de formations certifiantes). Les reconvertis viennent d'autres domaines (pas d'effet
    sur l'emploi total ; effet sur le déséquilibre du domaine cible) [H]."""
    ans = range(BASE + 1, fin + 1)
    return pd.DataFrame({t: (pd.Series(par_an, dtype=float) if t >= debut else pd.Series(dtype=float)) for t in ans}).T.fillna(0.0)


def levier_apprentissage(variation_aide_eur: float, debut: int = 2027, fin: int = 2047, params: dict | None = None) -> pd.DataFrame:
    """Effet d'une variation de l'aide à l'embauche d'un apprenti (€ par contrat, 1re année) sur le stock d'apprentis
    en emploi (personnes), d'après la semi-élasticité estimée (c3_apprentissage). Renvoie année → (stock d'apprentis
    supplémentaires, dont emplois nets supplémentaires, coût budgétaire M€). Part des apprentis supplémentaires qui
    sont des emplois nets (non des étudiants ou des salariés qui auraient été en emploi de toute façon) : paramètre
    estimé ou, à défaut, NaN (non transmis au cœur)."""
    p = parametres_estimes() if params is None else params
    a = p.get("apprentissage", {})
    se = a.get("semi_elasticite_par_1000eur")
    stock0 = a.get("stock_2024")
    net = a.get("part_emplois_nets")
    rows = {}
    for t in range(BASE + 1, fin + 1):
        if t < debut or se is None or stock0 is None:
            rows[t] = {"apprentis_sup": 0.0, "emplois_nets_sup": 0.0, "cout_meur": 0.0}
            continue
        d = stock0 * (np.exp(se * variation_aide_eur / 1000.0) - 1.0)
        rows[t] = {"apprentis_sup": d, "emplois_nets_sup": d * net if net is not None else float("nan"),
                   "cout_meur": (stock0 + d) * variation_aide_eur / 1e6 * a.get("part_1re_annee", 0.5)
                   + d * a.get("aide_base_eur", 0.0) / 1e6 * a.get("part_1re_annee", 0.5)}
    return pd.DataFrame(rows).T


def population_active_par_qualification(p: dict, g: pd.DataFrame | None = None) -> pd.DataFrame:
    """Population active par niveau de diplôme (personnes) : emploi projeté par niveau / (1 − u_n), u_n taux de chômage
    des 25-64 ans par niveau (recensement 2022) [D], supposé constant [H]."""
    g = agregats_rp(BASE) if g is None else g
    x = g[(g.age >= 25) & (g.age <= 64) & (g.niveau.isin(NIVEAUX))]
    e = x[x.statut == "emploi"].groupby("niveau").poids.sum()
    c = x[x.statut == "chomage"].groupby("niveau").poids.sum()
    u = (c / (c + e)).reindex(list(NIVEAUX))
    return p["emploi_par_niveau"].div(1 - u, axis=1)


def indice_composition(p: dict) -> pd.Series:
    """Croissance annuelle (points de %) de l'indice de composition du travail par diplôme calculé sur l'emploi projeté
    par M37 (Törnqvist, salaires relatifs EU KLEMS de M36, niveaux regroupés en 3) : contrôle de cohérence avec
    M36.qualite_travail (qui suppose des taux d'emploi par âge constants et ignore la demande par métier)."""
    niv = p["emploi_par_niveau"]
    k3 = pd.DataFrame({k: niv[[n for n in NIVEAUX if M36.KLEMS3[n] == k]].sum(axis=1) for k in ("faible", "intermediaire", "eleve")})
    s = k3.div(k3.sum(axis=1), axis=0)
    w = pd.Series(M36.SALAIRE_RELATIF_KLEMS)
    out = {}
    for t in s.index[1:]:
        a, b = s.loc[t - 1], s.loc[t]
        wa = a * w / (a * w).sum(); wb = b * w / (b * w).sum()
        out[t] = 100 * float((((wa + wb) / 2) * np.log(b / a)).sum())
    return pd.Series(out, name="composition_pct")


def series_coeur(levier: str, annees=range(2023, 2048), **kw) -> dict:
    """Interface vers le cœur (M8) : séries exogènes en écart à la référence.
    - « formation » (choc_sup_pts, debut) : productivité (points de log par an, M36.productivite_politique_education),
      emploi par niveau de diplôme (projection) ; population active inchangée.
    - « immigration » (entrees_travail_k, debut) : population active et emploi supplémentaires (M29), ventilation par
      métier et par niveau (structure des immigrés récents) ;
    - « apprentissage » (variation_aide_eur, debut) : apprentis et emplois nets supplémentaires, coût.
    La transmission macroéconomique (emploi, dette) dépend de L2-02 (absorption des chocs d'offre) : ces séries sont
    destinées aux champs `Exogenes.productivite`, `population_active`, `emploi_additionnel` du cœur."""
    ans = list(annees)
    if levier == "formation":
        choc, debut = kw.get("choc_sup_pts", 10.0), kw.get("debut", 2030)
        prod = M36.productivite_politique_education(choc, cohorte_debut=debut).reindex(ans).fillna(0.0)
        return {"productivite": prod, "population_active": pd.Series(0.0, index=ans)}
    if levier == "immigration":
        r = levier_immigration(kw.get("entrees_travail_k", 20.0), kw.get("debut", 2028), ans,
                               kw.get("domaines_cibles"))
        pr = r["m29"]
        acol = "actifs" if "actifs" in pr.columns else None
        pa = pr[acol].reindex(ans).fillna(0.0) if acol else r["emplois_stock"] / 1e3
        return {"population_active": pa, "emploi": r["emplois_stock"].reindex(ans) / 1e3,
                "emplois_domaine": r["emplois_domaine"]}
    if levier == "apprentissage":
        a = levier_apprentissage(kw.get("variation_aide_eur", 1000.0), kw.get("debut", 2027), max(ans))
        return {"emploi_additionnel": (a.emplois_nets_sup / 1e3).reindex(ans), "apprentis": a.apprentis_sup.reindex(ans),
                "cout_meur": a.cout_meur.reindex(ans)}
    raise ValueError(levier)
