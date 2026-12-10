"""M36 — Compétences : qualifications, métiers et capital humain (lots 2 et 3, décembre 2026).

Source principale : recensement de la population 2022, fichier détail des individus (Insee, ouvert ; 17,5 millions
d'enregistrements pondérés). Variables : âge révolu, sexe, diplôme (DIPL), type d'activité (TACT), branche (NA38),
profession (PROF, PCS 2020 ; domaines = catégorie socioprofessionnelle à 2 positions, 29 postes), pondération IPONDI.

Contenu
- `agregats()` : effectifs pondérés âge × sexe × diplôme × domaine × branche × statut, mis en cache (outputs/).
- `matrice_emploi()` : emploi par branche du modèle (25 marchandes + L, O, P, Q) × domaine de métier × diplôme (5 niveaux).
- `departs_retraite()` : besoins de remplacement par domaine (pyramide des âges des actifs occupés et taux de sortie par
  âge [H, calés sur l'âge moyen de départ ; à remplacer par les taux de M9]).
- `qualite_travail()` : indice de composition du travail par cohorte (Törnqvist, salaires relatifs par niveau
  d'éducation d'EU KLEMS), projeté par renouvellement des générations, et effet d'une politique d'éducation.

Niveaux de diplôme (5) : N1 aucun diplôme, CEP, brevet (CITE 0-2) ; N2 CAP-BEP ; N3 baccalauréat ; N4 bac + 2 ;
N5 bac + 3 et plus. Correspondance avec les 3 niveaux d'EU KLEMS : faible = N1, intermédiaire = N2 + N3, élevé = N4 + N5.

Distinction des trois notions (consigne du lot 2) :
1. composition : part des diplômés dans l'emploi (comptable, observée) ;
2. rendement : écart de salaire associé au diplôme (salaires relatifs EU KLEMS, observé) ;
3. effet causal : part du rendement qui reflète un gain de productivité dû à l'éducation, et non la sélection —
   `PART_CAUSALE` [L : les estimations par variables instrumentales du rendement de l'éducation sont proches des MCO
   (Card 1999) ; valeur centrale 0,8, plage 0,5-1,0], plus une externalité sociale éventuelle `EXTERNALITE` [L : 0 en
   central, 0,3 en variante haute].
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

RACINE = pathlib.Path(__file__).resolve().parents[1]
RP = RACINE / "data" / "raw" / "insee_rp2022_indreg.parquet"
CACHE = RACINE / "outputs" / "m36_agregats_rp2022.parquet"

NIVEAUX = ("N1", "N2", "N3", "N4", "N5")
DIPL5 = {"01": "N1", "02": "N1", "03": "N1", "11": "N1", "12": "N1", "13": "N2", "14": "N3", "15": "N3", "16": "N4",
         "17": "N5", "18": "N5", "19": "N5"}
KLEMS3 = {"N1": "faible", "N2": "intermediaire", "N3": "intermediaire", "N4": "eleve", "N5": "eleve"}
NA38_BRANCHE = {"AZ": "A", "BZ": "B", "CA": "C10-C12", "CB": "C13-C15", "CC": "C16-C18", "CD": "C19", "CE": "C20",
                "CF": "C21", "CG": "C22_C23", "CH": "C24_C25", "CI": "C26", "CJ": "C27", "CK": "C28", "CL": "C29_C30",
                "CM": "C31-C33", "DZ": "D", "EZ": "E", "FZ": "F", "GZ": "G", "HZ": "H", "IZ": "I", "JA": "J", "JB": "J",
                "JC": "J", "KZ": "K", "LZ": "L", "MA": "M_N", "MB": "M_N", "MC": "M_N", "NZ": "M_N", "OZ": "O", "PZ": "P",
                "QA": "Q", "QB": "Q", "RZ": "R-U", "SZ": "R-U", "TZ": "R-U", "UZ": "R-U"}
DOMAINES = {"10": "Agriculteurs", "21": "Artisans", "22": "Commerçants", "23": "Chefs d'entreprise", "31": "Professions libérales",
            "33": "Cadres de la fonction publique", "34": "Professeurs, professions scientifiques", "35": "Information, arts, spectacles",
            "37": "Cadres administratifs et commerciaux", "38": "Ingénieurs et cadres techniques", "42": "Enseignants, professions intermédiaires",
            "43": "Professions intermédiaires de la santé et du travail social", "44": "Clergé, religieux", "45": "Professions intermédiaires administratives de la fonction publique",
            "46": "Professions intermédiaires administratives et commerciales", "47": "Techniciens", "48": "Contremaîtres, agents de maîtrise",
            "52": "Employés civils et agents de service de la fonction publique", "53": "Agents de sécurité", "54": "Employés administratifs d'entreprise",
            "55": "Employés de commerce", "56": "Personnels des services directs aux particuliers", "62": "Ouvriers qualifiés de type industriel",
            "63": "Ouvriers qualifiés de type artisanal", "64": "Chauffeurs", "65": "Ouvriers qualifiés de la manutention et du transport",
            "67": "Ouvriers non qualifiés de type industriel", "68": "Ouvriers non qualifiés de type artisanal", "69": "Ouvriers agricoles"}

# Salaires relatifs par niveau d'éducation (masse salariale / emploi), ensemble de l'économie, EU KLEMS 2025, moyenne
# 2019-2021 (labo/fiches/L2/resultats/l202_composition.json) [D]
SALAIRE_RELATIF_KLEMS = {"eleve": 1.243, "intermediaire": 0.824, "faible": 0.753}
PART_CAUSALE = 0.8
EXTERNALITE = 0.0


def agregats(rafraichir: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not rafraichir:
        return pd.read_parquet(CACHE)
    import pyarrow.parquet as pq
    cols = ["AGEREV", "SEXE", "DIPL", "NA38", "PROF", "TACT", "IPONDI"]
    t = pq.read_table(RP, columns=cols).to_pandas()
    t["age"] = pd.to_numeric(t.AGEREV, errors="coerce")
    t = t[(t.age >= 15) & (t.age <= 79)]
    t["niveau"] = t.DIPL.astype(str).map(DIPL5).fillna("ZZ")          # ZZ : élèves et étudiants (hors champ)
    t["branche"] = t.NA38.astype(str).map(NA38_BRANCHE).fillna("ZZ")
    t["domaine"] = t.PROF.astype(str).str[:2].where(lambda s: s.isin(list(DOMAINES)), "ZZ")
    t["statut"] = t.TACT.astype(str).map({"11": "emploi", "12": "chomage"}).fillna("inactif")
    t["poids"] = pd.to_numeric(t.IPONDI, errors="coerce")
    g = t.groupby(["age", "SEXE", "niveau", "domaine", "branche", "statut"], observed=True).poids.sum().reset_index()
    CACHE.parent.mkdir(exist_ok=True)
    g.to_parquet(CACHE)
    return g


def matrice_emploi(g: pd.DataFrame | None = None) -> pd.DataFrame:
    """Emploi (milliers) par branche × domaine × niveau de diplôme, actifs occupés 15-79 ans."""
    g = agregats() if g is None else g
    e = g[(g.statut == "emploi") & (g.branche != "ZZ") & (g.domaine != "ZZ")]
    return (e.groupby(["branche", "domaine", "niveau"]).poids.sum() / 1e3).rename("emploi_k").reset_index()


def taux_sortie_age(age: np.ndarray) -> np.ndarray:
    """Probabilité annuelle de sortie de l'emploi pour retraite par âge [H] : 0 avant 57 ans, montée jusqu'à 64 ans,
    sortie quasi complète à 67 ans ; profil calé pour un âge moyen de sortie proche de 63 ans."""
    p = np.zeros_like(age, dtype=float)
    p = np.where(age >= 57, 0.03, p)
    p = np.where(age >= 60, 0.10, p)
    p = np.where(age >= 62, 0.30, p)
    p = np.where(age >= 64, 0.45, p)
    p = np.where(age >= 66, 0.60, p)
    p = np.where(age >= 67, 0.80, p)
    return p


def departs_retraite(horizon: int = 10, g: pd.DataFrame | None = None) -> pd.DataFrame:
    """Départs cumulés en retraite sur `horizon` ans par domaine (milliers), par vieillissement de la pyramide 2022 des
    actifs occupés sans nouvelle entrée (méthode des besoins de remplacement de « Métiers en 2030 », simplifiée)."""
    g = agregats() if g is None else g
    e = g[(g.statut == "emploi") & (g.domaine != "ZZ")].groupby(["domaine", "age"]).poids.sum().unstack(fill_value=0.0)
    out = {}
    for d, row in e.iterrows():
        ages = np.array(row.index, dtype=float); stock = row.values.astype(float).copy(); dep = 0.0
        for _ in range(horizon):
            s = taux_sortie_age(ages) * stock
            dep += s.sum()
            stock = np.concatenate([[0.0], (stock - s)[:-1]])          # vieillissement d'un an
        out[d] = {"emploi_2022_k": float(row.sum() / 1e3), "departs_k": float(dep / 1e3),
                  "taux_departs_pct": float(100 * dep / max(row.sum(), 1.0)), "intitule": DOMAINES.get(d, d)}
    return pd.DataFrame(out).T.sort_values("taux_departs_pct", ascending=False)


def parts_education_par_age(g: pd.DataFrame | None = None, statut: str = "emploi") -> pd.DataFrame:
    """Parts des 3 niveaux EU KLEMS par âge (actifs occupés par défaut), recensement 2022."""
    g = agregats() if g is None else g
    e = g[(g.statut == statut) & (g.niveau != "ZZ")].copy()
    e["k3"] = e.niveau.map(KLEMS3)
    t = e.groupby(["age", "k3"]).poids.sum().unstack(fill_value=0.0)
    return t.div(t.sum(axis=1), axis=0)


def qualite_travail(annees=range(2022, 2051), choc_eleve_pts: float = 0.0, cohorte_debut: int = 2030,
                    age_fin_etudes: int = 25, part_causale: float = PART_CAUSALE, externalite: float = EXTERNALITE,
                    g: pd.DataFrame | None = None) -> pd.DataFrame:
    """Indice de qualité du travail projeté par renouvellement des générations.

    Hypothèses [H] : la structure d'éducation de chaque génération (lue à 30-34 ans pour les jeunes) reste celle
    observée en 2022 ; les générations qui atteignent `age_fin_etudes` après 2022 ont celle des 30-34 ans de 2022 ;
    emploi par âge à sa structure 2022 (taux d'emploi par âge constants). Politique : à partir de la génération qui finit
    ses études en `cohorte_debut`, `choc_eleve_pts` points de diplômés du supérieur en plus, pris à parts égales sur les
    niveaux faible et intermédiaire.
    Sorties : croissance annuelle de l'indice (comptable), contribution à la productivité attribuable à l'éducation
    (× part causale × (1 + externalité)), et écart dû à la politique."""
    g = agregats() if g is None else g
    parts = parts_education_par_age(g)
    emp = g[(g.statut == "emploi")].groupby("age").poids.sum()
    jeunes = parts.loc[30:34].mean()
    w = pd.Series(SALAIRE_RELATIF_KLEMS)
    out = {}
    for t in annees:
        dt = t - 2022
        comp = pd.Series(0.0, index=w.index); comp_p = comp.copy()
        for a, n in emp.items():
            if a < 15 or a > 74:
                continue
            gen_age_2022 = a - dt                       # âge en 2022 de la génération qui a a ans en t
            fin = t - (a - age_fin_etudes)              # année de fin d'études de cette génération
            base = parts.loc[gen_age_2022] if gen_age_2022 >= 30 and gen_age_2022 in parts.index else jeunes
            s = base.copy()
            comp += n * s
            if choc_eleve_pts and fin >= cohorte_debut and a >= age_fin_etudes:
                s2 = s.copy(); d = choc_eleve_pts / 100
                s2["eleve"] += d; s2["faible"] -= d / 2; s2["intermediaire"] -= d / 2
                comp_p += n * s2
            else:
                comp_p += n * s
        out[t] = (comp / comp.sum(), comp_p / comp_p.sum())
    rows = []
    for t in list(out)[1:]:
        s0, s1 = out[t - 1][0], out[t][0]
        sp0, sp1 = out[t - 1][1], out[t][1]
        # Törnqvist (Jorgenson) : Δln qualité = Σ w̄ Δln(part), w̄ = parts moyennes dans la masse salariale
        def q(a, b):
            wa = (a * w) / (a * w).sum(); wb = (b * w) / (b * w).sum(); wm = (wa + wb) / 2
            return float((wm * np.log(b / a)).sum())
        dq = q(s0, s1); dqp = q(sp0, sp1)
        rows.append({"annee": t, "part_eleve": float(s1["eleve"]), "part_faible": float(s1["faible"]),
                     "composition_pct": 100 * dq, "contribution_productivite_pct": 100 * dq * part_causale * (1 + externalite),
                     "ecart_politique_productivite_pct": 100 * (dqp - dq) * part_causale * (1 + externalite)})
    d = pd.DataFrame(rows).set_index("annee")
    d["ecart_politique_niveau_pct"] = d.ecart_politique_productivite_pct.cumsum()
    return d


def productivite_politique_education(choc_eleve_pts: float, cohorte_debut: int = 2030, **kw) -> pd.Series:
    """Série `productivite` (points de log par an, écart à la tendance) à donner à M8 pour une politique qui accroît la
    part de diplômés du supérieur des générations futures : le gain passe par le renouvellement des générations, pas
    par un coefficient imposé. Part du travail dans la VA : la contribution à la productivité du travail par tête est
    celle de l'indice de qualité (approximation : élasticité de la production à la qualité du travail = 1 par tête,
    ce qui suppose un capital qui s'ajuste)."""
    d = qualite_travail(choc_eleve_pts=choc_eleve_pts, cohorte_debut=cohorte_debut, **kw)
    return (d.ecart_politique_productivite_pct / 100).rename("productivite")
