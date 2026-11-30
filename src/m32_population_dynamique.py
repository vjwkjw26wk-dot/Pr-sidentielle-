"""M32 — Population dynamique de microsimulation (moteur macro-micro dynamique, version 0.1, phase « dynamique »).

Fait vieillir, année après année, l'échantillon de ménages de la microsimulation statique (M4/M10 : recensement 2022,
revenus 2024, sous-échantillon des prestations de 0,5 % des ménages ordinaires) et le renouvelle :

  état au 1er janvier t  →  décès, naissances, départs du foyer parental, veuvage, migrations, calage  →  1er janvier t+1

Principes (document 36, § 2) :
- **Individus représentatifs pondérés, suivis par identifiant** : chaque personne garde un identifiant stable et sa
  génération de naissance réelle (année de base 2024 − âge révolu − 1). Les nouveaux venus (naissances, immigrés) reçoivent un
  identifiant déterministe (fonction de la mère ou du donneur et de l'année).
- **Nombres aléatoires communs** : chaque événement d'une personne est tiré avec un nombre uniforme qui ne dépend que de
  (identifiant, année, événement). Deux mondes (référence, programme) partagent donc les mêmes tirages : leurs écarts
  ne viennent que des écarts de probabilités ou de cibles, pas du bruit d'échantillonnage.
- **Cohérence avec la démographie projetée (M1 / Insee 2026)** : les probabilités individuelles (quotients de
  mortalité par sexe et âge, différenciés par niveau de vie ; fécondité par âge) viennent des hypothèses Insee du
  scénario ; un calage final des poids des ménages (raking sur sexe × groupe d'âge quinquennal) fait coïncider les
  effectifs avec la projection de la population des ménages ordinaires. Le calage est un ajustement, pas une
  validation : l'écart avant calage est publié (test démographique).
- **Différenciation par programme** : un monde peut recevoir d'autres hypothèses démographiques (solde migratoire par
  âge, fécondité) — par exemple un scénario M29. Aucun lien comportemental n'est imposé par défaut.

Simplifications assumées (documentées) :
- mises en couple et séparations simplifiées : les jeunes qui quittent le foyer parental forment un ménage d'une
  personne ; les personnes seules de 18 à 50 ans se mettent en couple (appariement par rang d'âge) au taux déduit du
  profil transversal du recensement ; les couples de moins de 65 ans se séparent au taux de 1,5 % par an (la femme et
  les enfants mineurs forment un nouveau ménage) ; les veufs et veuves restent dans leur ménage. Le test sur la part
  des personnes seules mesure la dérive ;
- les immigrés entrent comme ménages d'une personne (adultes) ou rattachés à un ménage immigré de la même année
  (mineurs) ; les émigrations nettes réduisent les poids des personnes de l'âge concerné ;
- la population des collectivités (EHPAD, foyers, casernes) reste hors champ, comme dans la microsimulation statique :
  les cibles sont les effectifs Insee multipliés par le rapport ménages ordinaires / population totale de l'année de
  base (par sexe et groupe d'âge).
"""
from __future__ import annotations

import dataclasses
import pathlib
import sys

import numpy as np
import pandas as pd

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

ANNEE_BASE = 2024
PI_F = 100 / 205
GROUPES = list(range(0, 100, 5))                    # groupes quinquennaux 0-4 … 95-99 (100+ dans le dernier)
# Mortalité différentielle par décile de niveau de vie [L : Blanpain, Insee Première 1687 (2018) — écart d'espérance
# de vie à 35 ans de 13 ans (hommes) et 8 ans (femmes) entre les 5 % les plus modestes et les plus aisés ; rapport des
# quotients D1/D10 ≈ 2,4 aux âges actifs, plus faible aux grands âges]. Le niveau moyen par âge et sexe reste celui de
# l'Insee (normalisation à chaque âge) : seul le profil social est imposé.
MORT_PENTE = {"H": np.log(2.6) / 9, "F": np.log(2.0) / 9}
MORT_ATTENUATION_80 = 0.5
# Fécondité : les femmes vivant en couple ont un risque de naissance plus élevé [L : Insee, 85 % des naissances de
# mères en couple cohabitant] ; rapport de risque couple / hors couple fixé à 4 puis normalisé par âge.
RR_COUPLE = 4.0
# Départ du foyer parental : probabilité par âge déduite du profil transversal du recensement (part des 18-34 ans
# vivant chez leurs parents), voir `profil_decohabitation`.
AGE_DECOHAB = (18, 35)
# Pension de réversion moyenne pour une veuve (DREES, fin 2023 : 1 580 − 1 306 € bruts par mois, M4) ; veufs : un
# tiers [H : droits plus faibles et condition de ressources].
REVERSION_ANNUELLE = {"F": (1580 - 1306) * 12 * 0.9, "H": (1580 - 1306) * 12 * 0.9 / 3}


# ------------------------------------------------------------------------------------------------------------------
# Nombres aléatoires communs
# ------------------------------------------------------------------------------------------------------------------
EVENEMENTS = {"deces": 1, "naissance": 2, "sexe": 3, "decohab": 4, "migr": 5, "transition": 6, "salaire": 7,
              "entree": 8, "retraite": 9, "migr_statut": 10, "mere": 11, "separation": 12, "union": 13}


def uniforme(ids, annee: int, evenement: str) -> np.ndarray:
    """U(0,1) déterministe pour chaque (identifiant, année, événement) — splitmix64 vectorisé."""
    with np.errstate(over="ignore"):
        x = np.asarray(ids, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15)
        x ^= np.uint64((annee * 1_000 + EVENEMENTS[evenement]) & 0xFFFFFFFF) * np.uint64(0xBF58476D1CE4E5B9)
        x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        x = x ^ (x >> np.uint64(31))
    return (x >> np.uint64(11)).astype(np.float64) / float(1 << 53)


# ------------------------------------------------------------------------------------------------------------------
# Hypothèses démographiques d'un monde
# ------------------------------------------------------------------------------------------------------------------
@dataclasses.dataclass
class Demographie:
    """Hypothèses Insee (âges × années, convention « âge atteint dans l'année ») et écarts propres au monde."""
    qF: pd.DataFrame
    qH: pd.DataFrame
    fec: pd.DataFrame
    smF: pd.DataFrame
    smH: pd.DataFrame
    popF: pd.DataFrame
    popH: pd.DataFrame
    naissances: pd.Series
    nom: str = "00_central"
    # écarts de population (personnes, par sexe {F, H} : DataFrame âges × années au 1er janvier) — ex. scénario M29
    delta_pop: dict | None = None
    facteur_fecondite: dict | None = None          # {année: facteur} appliqué à fec (variante de politique familiale)

    @classmethod
    def insee(cls, scenario: str = "00_central") -> "Demographie":
        import insee_projections as ip
        d = ip.charger(scenario)
        nais = d["naiss_age"].sum() if "naiss_age" in d else None
        return cls(d["qF"], d["qH"], d["fec"], d["smF"], d["smH"], d["popF"], d["popH"], nais, nom=scenario)

    def q(self, sexe: str, ages_atteints: np.ndarray, t: int) -> np.ndarray:
        Q = self.qF if sexe == "F" else self.qH
        c = t if t in Q.columns else max(Q.columns)
        return Q[c].reindex(np.clip(ages_atteints, 0, Q.index.max())).fillna(1.0).to_numpy()

    def f(self, ages_atteints: np.ndarray, t: int) -> np.ndarray:
        c = t if t in self.fec.columns else max(self.fec.columns)
        v = self.fec[c].reindex(ages_atteints).fillna(0.0).to_numpy()
        if self.facteur_fecondite:
            v = v * float(self.facteur_fecondite.get(t, 1.0))
        return v

    def solde(self, sexe: str, t: int) -> pd.Series:
        S = self.smF if sexe == "F" else self.smH
        c = t if t in S.columns else max(S.columns)
        return S[c]

    def population(self, sexe: str, t: int) -> pd.Series:
        """Population au 1er janvier t par âge (personnes), y compris l'écart propre au monde."""
        P = self.popF if sexe == "F" else self.popH
        c = t if t in P.columns else max(P.columns)
        p = P[c].astype(float).copy()
        if self.delta_pop is not None and t in self.delta_pop[sexe].columns:
            p = p.add(self.delta_pop[sexe][t].reindex(p.index).fillna(0.0), fill_value=0.0)
        return p

    def naissances_totales(self, t: int) -> float:
        """Naissances de l'année t (Insee), corrigées du facteur de fécondité et de l'écart de population féminine."""
        base = float(self.naissances[t]) if self.naissances is not None and t in self.naissances.index else np.nan
        return base


def groupe(age) -> np.ndarray:
    return np.minimum(np.asarray(age) // 5 * 5, 95)


# ------------------------------------------------------------------------------------------------------------------
# Population de base
# ------------------------------------------------------------------------------------------------------------------
COLS_IND = ["men", "foyer", "role", "LPRM", "NUMF", "LIENF", "age", "SEXE", "STAT_CONJ", "TACT", "GS", "STAT", "ETUD",
            "TP", "ILT", "STOCD", "SURF", "DEPT", "REGION", "EMPL", "CATPC", "poids", "salaires", "pensions"]


def base_depuis_m10(k: int = 0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Individus du sous-échantillon k des prestations de M10 (0,5 % des ménages, poids déjà multipliés par 4) et
    variables fiscales de leurs foyers (chaîne de validation_M4, 2 % des ménages). Renvoie (individus, foyers)."""
    import m10_couplage as C
    import validation_M4 as v4
    C.preparer()
    ind = pd.read_pickle(C.TMP / f"prest_ind_{k}.pkl").copy()
    d = pd.read_pickle(v4.TMP / "prep.pkl")
    fo = d["fo"].loc[ind.foyer.unique()].copy()
    fo["reste"] = d["reste"].reindex(fo.index).fillna(0.0)
    fo["f8tk"] = d["f8tk"].reindex(fo.index).fillna(0.0)
    dep = d["dep"].reindex(fo.index).fillna(0.0)
    for c in dep.columns:
        fo["dep_" + c] = dep[c]
    # variables individuelles de la chaîne IR (heures supplémentaires, salaires étrangers, épargne retraite)
    # salaires de la chaîne IR (hors heures supplémentaires exonérées et salaires de source étrangère, comptés à part)
    full = d["ind"]
    assert ind.index.isin(full.index).all(), "sous-échantillon des prestations et chaîne IR non alignés"
    for c in ("hs", "sal_etranger", "per", "salaires"):
        ind[c] = full[c].reindex(ind.index).fillna(0.0).to_numpy()
    return ind, fo


def initialiser(ind: pd.DataFrame, fo: pd.DataFrame, annee: int = ANNEE_BASE) -> dict:
    """Prépare l'état dynamique : identifiants, générations, statuts d'activité, revenus de référence."""
    P = ind.copy()
    P["id_src"] = P.index.astype(str)
    P = P.reset_index(drop=True)
    P["id"] = np.arange(1, len(P) + 1, dtype=np.int64)
    P["age"] = P.age.astype(int)
    P["sexe"] = np.where(P.SEXE.astype(str) == "2", "F", "H")
    P["generation"] = annee - P.age - 1             # année de naissance (âge révolu au 1er janvier)
    P["origine"] = "base"
    P["entree"] = annee
    P["vivant"] = True
    # statuts : E emploi, U chômage, R retraite, I autre inactivité (élèves, étudiants, au foyer, autres)
    tact = P.TACT.astype(str)
    P["etat"] = np.select([tact == "11", tact == "12", tact == "21"], ["E", "U", "R"], "I")
    # dernier salaire annuel connu (euros courants) ; chômeurs de l'année de base : salaire implicite (revenu / 0,64,
    # règle de M33 pour la première année de chômage)
    P["sal_ref"] = np.where(P.etat == "E", P.salaires, np.where(P.etat == "U", P.salaires / 0.64, 0.0))
    P["duree_chomage"] = 0
    P["annee_liquidation"] = np.where(P.etat == "R", annee - 1, 0)
    for c in ("hs", "sal_etranger", "per"):
        if c not in P.columns:
            P[c] = 0.0
    F = fo.copy()
    F["origine"] = "base"
    return {"annee": annee, "P": P, "F": F, "journal": [], "base": {"annee": annee}}


# ------------------------------------------------------------------------------------------------------------------
# Cibles de calage (population des ménages ordinaires)
# ------------------------------------------------------------------------------------------------------------------
def rapports_menages_ordinaires(P: pd.DataFrame, demo: Demographie, annee: int = ANNEE_BASE) -> pd.DataFrame:
    """Rapport (population pondérée de l'échantillon) / (population Insee au 1er janvier de l'année de base), par sexe
    et groupe quinquennal. Couverture des ménages ordinaires et biais d'échantillonnage confondus."""
    out = {}
    for s in ("F", "H"):
        ins = demo.population(s, annee)
        ins_g = ins.groupby(groupe(ins.index)).sum()
        m = P[(P.sexe == s) & P.vivant]
        mg = m.poids.groupby(groupe(m.age)).sum().reindex(ins_g.index).fillna(0.0)
        out[s] = (mg / ins_g).replace([np.inf, -np.inf], np.nan).fillna(0.0)
    return pd.DataFrame(out)


def cibles(demo: Demographie, rapports: pd.DataFrame, t: int) -> pd.DataFrame:
    out = {}
    for s in ("F", "H"):
        ins = demo.population(s, t)
        out[s] = ins.groupby(groupe(ins.index)).sum().reindex(rapports.index).fillna(0.0) * rapports[s]
    return pd.DataFrame(out)


def caler(P: pd.DataFrame, cib: pd.DataFrame, iterations: int = 50, borne: float = 3.0) -> tuple[pd.Series, dict]:
    """Calage des poids des ménages (méthode du raking : w = w0 · exp(x·λ)) sur les effectifs par sexe × groupe d'âge.
    Le poids reste commun à tous les membres d'un ménage. Renvoie (nouveaux poids individuels, diagnostic)."""
    v = P[P.vivant]
    cellules = [(s, g) for s in ("F", "H") for g in cib.index if cib.loc[g, s] > 0]
    col = pd.Series(range(len(cellules)), index=pd.MultiIndex.from_tuples(cellules))
    cle = pd.MultiIndex.from_arrays([v.sexe, groupe(v.age)])
    j = col.reindex(cle).to_numpy()
    ok = ~np.isnan(j)
    men_codes, men_idx = np.unique(v.men.to_numpy(), return_inverse=True)
    X = np.zeros((len(men_codes), len(cellules)))
    np.add.at(X, (men_idx[ok], j[ok].astype(int)), 1.0)
    w0 = v.groupby("men").poids.first().reindex(men_codes).to_numpy()
    T = np.array([cib.loc[g, s] for s, g in cellules])
    lam = np.zeros(len(cellules))
    for _ in range(iterations):
        w = w0 * np.exp(np.clip(X @ lam, -np.log(borne), np.log(borne)))
        tot = X.T @ w
        r = T - tot
        if np.max(np.abs(r) / np.maximum(T, 1.0)) < 1e-7:
            break
        H = (X * w[:, None]).T @ X + 1e-9 * np.eye(len(cellules))
        lam += np.linalg.solve(H, r)
    w = w0 * np.exp(np.clip(X @ lam, -np.log(borne), np.log(borne)))
    avant = X.T @ w0
    diag = {"ecart_relatif_max_avant": float(np.max(np.abs(avant - T) / np.maximum(T, 1.0))),
            "ecart_relatif_max_apres": float(np.max(np.abs(X.T @ w - T) / np.maximum(T, 1.0))),
            "facteur_min": float((w / w0)[w0 > 0].min()), "facteur_max": float((w / w0)[w0 > 0].max())}
    wm = pd.Series(w, index=men_codes)
    return P.men.map(wm).fillna(P.poids), diag


# ------------------------------------------------------------------------------------------------------------------
# Rôles fiscaux et familiaux après les événements
# ------------------------------------------------------------------------------------------------------------------
def reconstituer_roles(P: pd.DataFrame) -> pd.DataFrame:
    """Après décès et départs : chaque foyer a un déclarant (le plus âgé des adultes restants), chaque ménage une
    personne de référence ; un conjoint dont le déclarant est décédé devient déclarant."""
    v = P.vivant
    # foyers sans déclarant vivant
    has_dec = P[v & (P.role == "dec")].foyer.unique()
    orph = P[v & ~P.foyer.isin(has_dec)]
    if len(orph):
        nouv = orph.sort_values("age", ascending=False).groupby("foyer").head(1).index
        P.loc[nouv, "role"] = "dec"
    # plusieurs déclarants ou conjoints dans un foyer (cas résiduels des recompositions) : les surnuméraires forment
    # leur propre foyer
    for role in ("dec", "conj"):
        x = P[v & (P.role == role)].sort_values("age", ascending=False)
        trop = x.index[x.duplicated("foyer")]
        if len(trop):
            P.loc[trop, "foyer"] = "R" + P.loc[trop, "id"].astype(str)
            P.loc[trop, "role"] = "dec"
    assert P.id[v].is_unique, "identifiants non uniques"
    # conjoints sans déclarant (impossible après l'étape précédente) ; pacs majeurs isolés : inchangés
    has_pr = P[v & (P.LPRM.astype(str) == "1")].men.unique()
    sans = P[v & ~P.men.isin(has_pr)]
    if len(sans):
        nouv = sans.sort_values("age", ascending=False).groupby("men").head(1).index
        P.loc[nouv, "LPRM"] = "1"
    return P


# ------------------------------------------------------------------------------------------------------------------
# Profils tirés du recensement
# ------------------------------------------------------------------------------------------------------------------
TAUX_SEPARATION = 0.015     # séparations annuelles des couples cohabitants de moins de 65 ans [L : Insee, ruptures
#                             d'unions (divorces, dissolutions de Pacs, unions libres) ≈ 1,5 % des couples par an]
AGES_UNION = (18, 50)


def en_couple(P: pd.DataFrame) -> pd.Series:
    fam = P.men + "|" + P.NUMF.astype(str)
    adulte = P.vivant & P.LIENF.astype(str).isin(["1", "2"]) & (P.NUMF.astype(str) != "Z")
    n = P[adulte].groupby(fam[adulte]).size()
    return adulte & fam.map(n).fillna(0).ge(2)


def profil_union(P: pd.DataFrame) -> pd.Series:
    """Probabilité annuelle de mise en couple d'une personne seule de l'âge a : flux brut d'entrées en couple
    N(a)·(s(a+1) − s(a) + séparations · s(a)) rapporté aux personnes vivant seules de cet âge (seuls candidats du
    modèle) ; s = part des personnes en couple (profil transversal lissé du recensement)."""
    c = en_couple(P)
    v = P[P.vivant & P.age.between(AGES_UNION[0] - 1, AGES_UNION[1] + 1)]
    s = c[v.index].astype(float).groupby(v.age).apply(lambda x: np.average(x, weights=v.poids[x.index]))
    s = s.rolling(3, center=True, min_periods=1).mean()
    sep = np.where(s.index < 65, TAUX_SEPARATION, 0.0)
    # flux brut d'entrées en couple (personnes) rapporté aux seuls candidats du modèle : personnes vivant seules
    n = v.poids.groupby(v.age).sum()
    seul = v.men.map(P[P.vivant].groupby("men").size()).eq(1)
    cand = v.poids[seul].groupby(v.age[seul]).sum().reindex(n.index).fillna(0.0).rolling(3, center=True, min_periods=1).mean()
    flux = (s.shift(-1) - s + sep * s).clip(lower=0.0) * n
    p = (flux / cand.replace(0, np.nan)).clip(lower=0.0, upper=0.5).fillna(0.0)
    return p.loc[AGES_UNION[0]:AGES_UNION[1]]


def unions_et_separations(P: pd.DataFrame, t: int, union: pd.Series) -> tuple[pd.DataFrame, dict]:
    """Séparations : la femme (et les enfants mineurs de la famille) forme un nouveau ménage et, si le couple était
    marié ou pacsé, un nouveau foyer fiscal. Mises en couple : des personnes seules (ménage d'une personne) de sexe
    opposé et d'âges voisins sont appariées ; la femme rejoint le ménage de l'homme (concubins : foyers distincts).
    Le poids du ménage reformé est celui de l'homme ; le calage de fin d'année corrige les effectifs."""
    J = {}
    v = P.vivant
    # ------------------------------ séparations
    c = en_couple(P)
    fem = P.index[c & (P.sexe == "F") & (P.age < 65)]
    us = uniforme(P.id[fem], t, "separation")
    sep = fem[us < TAUX_SEPARATION]
    J["separations_pondere"] = float(P.poids[sep].sum())
    for i in sep:
        men0, numf = P.at[i, "men"], str(P.at[i, "NUMF"])
        nid = f"S{P.at[i, 'id']}_{t}"
        enfants = P.index[v & (P.men == men0) & (P.NUMF.astype(str) == numf) & (P.LIENF.astype(str) == "3") & (P.age < 18)]
        groupe_ = [i, *enfants]
        P.loc[groupe_, "men"] = "M" + nid
        P.loc[i, ["LPRM", "LIENF"]] = ["1", "1"]
        P.loc[enfants, "LPRM"] = "3"
        if P.at[i, "role"] == "conj" or P.at[i, "STAT_CONJ"] in ("1", "2"):
            P.loc[i, "STAT_CONJ"] = "5"
        if P.at[i, "role"] in ("conj", "pac"):
            P.loc[i, "foyer"] = "F" + nid
            P.loc[i, "role"] = "dec"
        f_ = P.at[i, "foyer"]
        enf_pac = [e for e in enfants if P.at[e, "role"] == "pac"]
        P.loc[enf_pac, "foyer"] = f_
        # l'ex-conjoint resté seul : personne de référence de l'ancien ménage
    # ------------------------------ mises en couple
    seul = P.vivant & P.men.map(P[P.vivant].groupby("men").size()).eq(1) & P.age.between(*AGES_UNION)
    cand = P.index[seul]
    pu = P.age[cand].map(union).fillna(0.0).to_numpy()
    uu = uniforme(P.id[cand], t, "union")
    choisis = cand[uu < pu]
    F_ = P.loc[choisis][P.sexe[choisis] == "F"].sort_values("age")
    H_ = P.loc[choisis][P.sexe[choisis] == "H"].sort_values("age")
    n = min(len(F_), len(H_))
    # appariement par rang d'âge (les hommes sont en moyenne un peu plus âgés : rangs croissants des deux côtés)
    for fi, hi in zip(F_.index[:n], H_.index[:n]):
        P.loc[fi, "men"] = P.at[hi, "men"]
        P.loc[fi, "poids"] = P.at[hi, "poids"]
        P.loc[[fi, hi], "NUMF"] = "1"
        P.loc[hi, ["LIENF", "LPRM"]] = ["1", "1"]
        P.loc[fi, ["LIENF", "LPRM"]] = ["2", "2"]
    J["unions_pondere"] = float(P.poids[H_.index[:n]].sum() * 2)
    return P, J


def profil_decohabitation(P: pd.DataFrame) -> pd.Series:
    """Probabilité annuelle de quitter le foyer parental à l'âge a (18-34) : 1 − s(a+1)/s(a), s = part des personnes de
    l'âge a vivant comme enfant d'une famille (LIENF = 3), profil transversal lissé (recensement 2022)."""
    v = P[(P.age >= AGE_DECOHAB[0] - 1) & (P.age <= AGE_DECOHAB[1] + 1)]
    s = (v.LIENF.astype(str) == "3").astype(float).groupby(v.age).apply(lambda x: np.average(x, weights=v.poids[x.index]))
    s = s.rolling(3, center=True, min_periods=1).mean()
    p = (1 - s.shift(-1) / s).clip(lower=0.0, upper=0.6).fillna(0.0)
    return p.loc[AGE_DECOHAB[0]:AGE_DECOHAB[1]]


# ------------------------------------------------------------------------------------------------------------------
# Une année d'évolution démographique
# ------------------------------------------------------------------------------------------------------------------
def _nv_rang(etat) -> pd.Series:
    """Décile de niveau de vie courant des personnes (pour la mortalité différentielle) ; 5,5 si inconnu."""
    P = etat["P"]
    nv = etat.get("nv_menage")
    if nv is None:
        return pd.Series(5.5, index=P.index)
    x = P.men.map(nv)
    w = P.poids
    o = x.sort_values().index
    c = w.reindex(o).cumsum() / w.sum()
    d = pd.Series(np.minimum((c * 10).astype(int) + 1, 10), index=o).reindex(P.index)
    return d.fillna(5.5).astype(float)


def mortalite(etat, demo: Demographie, t: int) -> pd.Series:
    """Probabilité de décès dans l'année t pour chaque personne vivante au 1er janvier t (âge atteint = âge + 1)."""
    P = etat["P"]
    v = P.vivant.to_numpy()
    q = np.zeros(len(P))
    dec = _nv_rang(etat).to_numpy()
    for s in ("F", "H"):
        m = v & (P.sexe.to_numpy() == s)
        a = P.age.to_numpy()[m] + 1
        q0 = demo.q(s, a, t)
        pente = MORT_PENTE[s] * np.where(a >= 80, MORT_ATTENUATION_80, 1.0)
        rr = np.exp(pente * (5.5 - dec[m]))
        # normalisation par âge : moyenne pondérée des risques relatifs = 1
        w = P.poids.to_numpy()[m]
        df = pd.DataFrame({"a": a, "rr": rr, "w": w})
        moy = df.assign(x=df.rr * df.w).groupby("a").x.sum() / df.groupby("a").w.sum()
        q[m] = np.clip(q0 * rr / moy.reindex(a).to_numpy(), 0, 1)
    return pd.Series(q, index=P.index)


def evoluer(etat: dict, demo: Demographie, t: int, rapports: pd.DataFrame, decohab: pd.Series,
            migrants_parametres: dict | None = None, calage: bool = True, union: pd.Series | None = None) -> dict:
    """Fait passer l'état du 1er janvier t au 1er janvier t+1 (démographie et structures familiales seulement ;
    les statuts d'activité et les revenus sont traités par M33). Modifie et renvoie `etat`."""
    P = etat["P"]
    J = {"annee": t}
    # ---------------------------------------------------------------- 1. décès
    q = mortalite(etat, demo, t)
    u = uniforme(P.id, t, "deces")
    meurt = P.vivant & (u < q)
    J["deces_pondere"] = float(P.poids[meurt].sum())
    J["deces_insee"] = float(sum(demo.q(s, P.age[P.vivant & (P.sexe == s)].to_numpy() + 1, t) @
                                 P.poids[P.vivant & (P.sexe == s)].to_numpy() for s in ("F", "H")))
    # veuvage : conjoint (même famille, adultes 1/2) d'une personne décédée
    morts = P[meurt]
    cle_fam = P.men + "|" + P.NUMF.astype(str)
    couples = morts[morts.LIENF.astype(str).isin(["1", "2"]) & (morts.NUMF.astype(str) != "Z")]
    fam_morts = set(couples.men + "|" + couples.NUMF.astype(str))
    survivant = P.vivant & ~meurt & cle_fam.isin(fam_morts) & P.LIENF.astype(str).isin(["1", "2"])
    P.loc[survivant & P.STAT_CONJ.astype(str).isin(["1", "2"]), "STAT_CONJ"] = "4"
    # réversion : part de la pension du conjoint décédé (forfait DREES), pour les survivants de 55 ans et plus
    rev = survivant & (P.age >= 55)
    P.loc[rev, "pensions"] = P.loc[rev, "pensions"] + P.loc[rev, "sexe"].map(REVERSION_ANNUELLE).to_numpy() * etat.get("indice_prix", 1.0)
    # le survivant qui était conjoint fiscal devient déclarant de son propre foyer (enfants rattachés suivent)
    dec_morts = set(morts[morts.role == "dec"].foyer)
    P.loc[meurt, "vivant"] = False
    P.loc[meurt, "annee_deces"] = t
    J["veuvages_pondere"] = float(P.poids[survivant].sum())
    # ---------------------------------------------------------------- 2. naissances
    femmes = P.vivant & (P.sexe == "F") & (P.age >= 14) & (P.age <= 49)
    a = P.age[femmes].to_numpy() + 1
    f0 = demo.f(a, t)
    en_couple = P.LIENF[femmes].astype(str).isin(["1", "2"]).to_numpy() & (P.NUMF[femmes].astype(str) != "Z").to_numpy()
    rr = np.where(en_couple, RR_COUPLE, 1.0)
    w = P.poids[femmes].to_numpy()
    df = pd.DataFrame({"a": a, "rr": rr, "w": w})
    moy = df.assign(x=df.rr * df.w).groupby("a").x.sum() / df.groupby("a").w.sum()
    pnais = np.clip(f0 * rr / moy.reindex(a).to_numpy(), 0, 0.95)
    # alignement du nombre de naissances sur la fécondité Insee appliquée à la population féminine de l'échantillon
    # (le calage de l'année suivante corrige le reste)
    un = uniforme(P.id[femmes], t, "naissance")
    nait = un < pnais
    meres = P[femmes][nait]
    J["naissances_pondere"] = float(meres.poids.sum())
    etat["meres_annee"] = meres.id.to_numpy()
    J["naissances_attendues"] = float((f0 * w).sum())
    if len(meres):
        bebes = meres.copy()
        bebes["id"] = 10_000_000_000 + meres.id.to_numpy() * 100 + (t - 2000)
        us = uniforme(bebes.id, t, "sexe")
        bebes["sexe"] = np.where(us < PI_F, "F", "H")
        bebes["SEXE"] = np.where(bebes.sexe == "F", "2", "1")
        bebes["age"] = -1                    # 0 au 1er janvier t+1 après le vieillissement
        bebes["generation"] = t
        bebes["origine"] = "naissance"
        bebes["entree"] = t
        bebes["LIENF"] = "3"
        bebes["LPRM"] = np.where(meres.LPRM.astype(str).isin(["1", "2"]), "3", "9")
        bebes["STAT_CONJ"] = "6"
        bebes["TACT"] = "25"
        bebes["ETUD"] = "1"
        bebes["GS"] = "8"
        bebes["etat"] = "I"
        bebes["role"] = "pac"
        bebes["NUMF"] = np.where(meres.NUMF.astype(str) == "Z", "1", meres.NUMF.astype(str))
        for c in ("salaires", "pensions", "sal_ref", "hs", "sal_etranger", "per", "duree_chomage", "annee_liquidation",
                  "trim", "sam", "n_enfants", "decote_trim", "surcote_trim"):
            if c in bebes.columns or c in ("salaires", "pensions", "sal_ref", "hs", "sal_etranger", "per", "duree_chomage", "annee_liquidation"):
                bebes[c] = 0.0 if c not in ("duree_chomage", "annee_liquidation") else 0
        if "a0" in bebes.columns:
            bebes["a0"] = 20.0
        bebes["id_src"] = "naissance"
        P = pd.concat([P, bebes], ignore_index=True)
    # ---------------------------------------------------------------- 3. départs du foyer parental
    enf = P.vivant & (P.LIENF.astype(str) == "3") & P.age.between(*AGE_DECOHAB)
    pd_ = P.age[enf].map(decohab).fillna(0.0).to_numpy()
    ud = uniforme(P.id[enf], t, "decohab")
    part = P[enf][ud < pd_].index
    J["decohabitations_pondere"] = float(P.poids[part].sum())
    if len(part):
        nid = P.loc[part, "id"].astype(str)
        P.loc[part, "men"] = "M" + nid + f"_{t}"
        P.loc[part, "foyer"] = "F" + nid + f"_{t}"
        P.loc[part, "role"] = "dec"
        P.loc[part, ["LPRM", "LIENF", "NUMF"]] = ["1", "Z", "Z"]
        P.loc[part, "STOCD"] = "21"
        P.loc[part, "SURF"] = "2"
    # ---------------------------------------------------------------- 3b. séparations et mises en couple
    if union is not None:
        P, ju = unions_et_separations(P, t, union)
        J.update(ju)
    # ---------------------------------------------------------------- 4. migrations (solde net Insee du monde)
    P, jm = migrations(P, demo, t, rapports, migrants_parametres or {})
    J.update(jm)
    # ---------------------------------------------------------------- 5. vieillissement, rôles, calage
    P.loc[P.vivant, "age"] = P.loc[P.vivant, "age"] + 1
    P = reconstituer_roles(P)
    if calage:
        cib = cibles(demo, rapports, t + 1)
        w, diag = caler(P, cib)
        P.loc[P.vivant, "poids"] = w[P.vivant]
        J["calage"] = diag
    J["population_ponderee"] = float(P.poids[P.vivant].sum())
    J["dec_morts"] = len(dec_morts)
    etat["P"] = P
    etat["annee"] = t + 1
    etat["journal"].append(J)
    return etat


def migrations(P: pd.DataFrame, demo: Demographie, t: int, rapports: pd.DataFrame, par: dict) -> tuple[pd.DataFrame, dict]:
    """Solde migratoire net de l'année t (Insee, par sexe et âge atteint), ramené au champ des ménages ordinaires.
    Solde positif : entrées explicites d'immigrés (clones de donneurs du même sexe et du même âge, avec statut
    d'arrivée M29) ; solde négatif : poids des personnes de l'âge réduits au prorata.
    `par` : {"n_par_an": nombre de clones par an (défaut 120)}."""
    import m29_migrations as M29
    J = {"solde_pondere": 0.0, "entrees_pondere": 0.0}
    n_par_an = int(par.get("n_par_an", 120))
    v = P.vivant
    nouveaux = []
    soldes = {}
    for s in ("F", "H"):
        sm = demo.solde(s, t)
        if demo.delta_pop is not None:
            # l'écart de population du monde est appliqué par le calage ; le solde d'écart en entrées explicites
            dp = demo.delta_pop[s]
            if (t + 1) in dp.columns and t in dp.columns:
                d_flux = (dp[t + 1].reindex(sm.index).fillna(0.0) - dp[t].reindex(sm.index).shift(1).fillna(0.0))
                sm = sm.add(d_flux, fill_value=0.0)
            elif (t + 1) in dp.columns:
                sm = sm.add(dp[t + 1].reindex(sm.index).fillna(0.0), fill_value=0.0)
        r = rapports[s].reindex(groupe(sm.index)).to_numpy()
        soldes[s] = sm * r                      # âge atteint dans l'année → âge au 1er janvier t = A − 1
    tot_pos = sum(float(x.clip(lower=0).sum()) for x in soldes.values())
    J["solde_pondere"] = sum(float(x.sum()) for x in soldes.values())
    for s in ("F", "H"):
        for A, flux in soldes[s].items():
            if flux == 0 or A < 1:
                continue
            a = int(A) - 1
            m = v & (P.sexe == s) & (P.age == a)
            if flux < 0:
                stock = float(P.poids[m].sum())
                if stock > 0:
                    P.loc[m, "poids"] = P.loc[m, "poids"] * max(0.0, 1 + flux / stock)
                continue
            k = max(1, int(round(n_par_an * flux / max(tot_pos, 1.0))))
            donneurs = P[v & (P.sexe == s) & P.age.between(max(a - 2, 0), a + 2)]
            if len(donneurs) == 0:
                continue
            ud = uniforme(donneurs.id, t, "migr")
            choix = donneurs.iloc[np.argsort(ud)[:k]].copy()
            choix["poids"] = flux / len(choix)
            # identifiant unique et déterministe : (année, sexe, âge, rang du clone)
            choix["id"] = (30_000_000_000_000 + (t - 2000) * 10_000_000_000 + (1 if s == "F" else 2) * 1_000_000_000
                           + a * 1_000_000 + np.arange(len(choix)))
            choix["age"] = a
            choix["generation"] = t - a - 1
            choix["origine"] = "migrant"
            choix["entree"] = t
            nouveaux.append(choix)
    if nouveaux:
        N = pd.concat(nouveaux, ignore_index=True)
        nid = N.id.astype(str)
        adultes = N.age >= 18
        # adultes : ménage et foyer propres ; mineurs : rattachés à un adulte immigré de la même année (par tirage)
        N.loc[adultes, "men"] = "I" + nid[adultes] + f"_{t}"
        N.loc[adultes, "foyer"] = "G" + nid[adultes] + f"_{t}"
        N.loc[adultes, ["role", "LPRM", "LIENF", "NUMF"]] = ["dec", "1", "Z", "Z"]
        N.loc[adultes, "STOCD"] = "21"
        N.loc[adultes, "SURF"] = "2"
        mineurs = N.index[~adultes]
        ad = N[adultes]
        if len(mineurs) and len(ad):
            um = uniforme(N.loc[mineurs, "id"], t, "mere")
            hote = ad.iloc[(um * len(ad)).astype(int)]
            N.loc[mineurs, "men"] = hote.men.to_numpy()
            N.loc[mineurs, "foyer"] = hote.foyer.to_numpy()
            N.loc[mineurs, ["role", "LPRM", "LIENF", "NUMF"]] = ["pac", "3", "3", "1"]
            ad_idx = hote.index.unique()
            N.loc[ad_idx, "NUMF"] = "1"
            N.loc[ad_idx, "LIENF"] = "1"
        N["STAT_CONJ"] = np.where(N.age >= 18, "6", "6")
        # statut d'arrivée (M29 : taux d'emploi à l'arrivée par sexe, moyenne des motifs pondérée par les entrées 2024)
        e0 = {sx: sum(M29.PARTS_MOTIF[m] * M29.EMPLOI[m]["F" if sx == "F" else "H"][0] for m in M29.MOTIFS) for sx in ("F", "H")}
        eff = sum(M29.PARTS_MOTIF[m] * M29.EFFICACITE[m][0] for m in M29.MOTIFS)
        ue = uniforme(N.id, t, "migr_statut")
        actif_age = N.age.between(18, 64)
        emploi = actif_age & (ue < N.sexe.map(e0))
        chom = actif_age & ~emploi & (ue < N.sexe.map(e0) + 0.12)
        N["etat"] = np.select([emploi, chom], ["E", "U"], "I")
        N["TACT"] = np.select([emploi, chom], ["11", "12"], np.where(N.age < 18, "22", "24"))
        # salaire d'arrivée : salaire du donneur s'il travaille, sinon salaire moyen de sa catégorie, × efficacité M29
        N["salaires"] = np.where(emploi, np.where(N.sal_ref > 0, N.sal_ref, P.loc[P.etat == "E", "salaires"].median()) * eff, 0.0)
        N["sal_ref"] = N.salaires
        N["pensions"] = 0.0
        N["duree_chomage"] = np.where(chom, 1, 0)
        N["annee_liquidation"] = 0
        for c in ("hs", "sal_etranger", "per"):
            N[c] = 0.0
        N["id_src"] = "migrant"
        if "trim" in N.columns:              # V3-02 : la carrière française commence à l'arrivée
            N["trim"] = 0.0
            N["sam"] = 0.0
            N["n_enfants"] = 0
        J["entrees_pondere"] = float(N.poids.sum())
        J["entrees_n"] = int(len(N))
        P = pd.concat([P, N], ignore_index=True)
    return P, J


# ------------------------------------------------------------------------------------------------------------------
# Indicateurs démographiques de contrôle
# ------------------------------------------------------------------------------------------------------------------
def indicateurs(P: pd.DataFrame) -> dict:
    v = P[P.vivant]
    w = v.poids
    men = v.groupby("men").poids.first()
    return {"population": float(w.sum()), "menages": float(men.sum()),
            "taille_moyenne_menages": float(w.sum() / men.sum()),
            "part_65_plus": float(w[v.age >= 65].sum() / w.sum()),
            "part_moins_20": float(w[v.age < 20].sum() / w.sum()),
            "age_moyen": float(np.average(v.age, weights=w)),
            "personnes_seules": float((v.groupby("men").size() == 1).astype(float).mul(men).sum() / men.sum())}
