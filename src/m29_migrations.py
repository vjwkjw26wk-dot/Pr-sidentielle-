"""M29 — Migrations : flux par motif, stock, départs, intégration et finances publiques (version 0.1, laboratoire).

Objet : simuler les effets démographiques, économiques et budgétaires d'un **écart** de migrations par rapport à la
référence (projection centrale de l'Insee 2026, qui contient implicitement les migrations « à politique inchangée »).
Le module ne présuppose aucun résultat : il traduit des leviers distincts en populations, en actifs, en emplois et en
dépenses, puis transmet ces écarts au modèle bouclé M8 (qui calcule production, salaires, recettes, chômage).

Leviers distingués (ils n'ont pas les mêmes conséquences) :
  1. entrées : variation des entrées annuelles par motif (travail, famille, études, humanitaire, UE, autres) ;
  2. stock : départs supplémentaires de personnes déjà présentes (profil « séjour irrégulier » ou « ensemble ») ;
  3. composition : variation des entrées d'un motif compensée par un autre (cas particulier de 1) ;
  4. conditions : accès aux prestations (délai de résidence, champ), AME, droit au travail des demandeurs d'asile,
     politique d'intégration (formation linguistique et professionnelle).
Variante purement démographique : solde migratoire total visé, au profil par âge marginal de l'Insee (méthode
`m1_demographie.GenerateurScenarios`), avec des taux d'activité moyens par âge (lacune IMM-01).

Chaîne pour un écart de migrations (cohortes d'écart, suivies par sexe, âge, motif et durée de séjour) :
  entrées/départs → mortalité (quotients Insee) et réémigration (hasard par motif et durée) → naissances (fécondité
  des immigrées) → actifs = Σ population × activité(motif, sexe, durée) → emplois (chômage propre aux nouveaux
  arrivants) → efficacité relative (salaire relatif) → M8 : population active, chômage structurel (composition),
  productivité moyenne (composition) ; dépenses : éducation, santé, prestations non contributives, asile, AME,
  pensions acquises → M8 : consommation publique (volume), prestations (M€ courants).
Les impôts et cotisations ne sont pas calculés ici : ils résultent de M8 (emploi, salaires, consommation).

Statut des paramètres : [F] fait observé, [E] estimation publiée, [H] hypothèse (fourchette dans `FOURCHETTES`).
Sources : labo/sources.yaml (clés entre crochets dans les commentaires). Fiche : labo/fiches/IMM.md.
"""
from __future__ import annotations

import copy
import pathlib
import sys
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

AGES = np.arange(106)          # 0..105
DMAX = 40                      # durée de séjour suivie (au-delà : groupe terminal)
MOTIFS = ("travail", "famille", "etudes", "humanitaire", "ue", "autres")
SEXES = ("F", "H")
BASE = 2024                    # année des montants (euros 2024)

# ------------------------------------------------------------------------------------------------------------------
# 1. Flux de référence (année 2024)
# ------------------------------------------------------------------------------------------------------------------
# Entrées d'immigrés en 2024 : 313 200, dont 83 300 nés en Europe ; la moitié a 19-36 ans, un quart moins de 19 ans,
# âge médian 26 ans, 53 % de femmes [F, insee_entrees_2024]. Part UE/AELE : ≈ 20 % (somme partielle des pays de
# l'UE publiés 42 100 + autres pays de l'UE) [H]. Répartition des 80 % restants selon les premiers titres de séjour
# 2024 (343 024 : étudiants 109 300, familial 90 600, humanitaire ≈ 55 000, économique 55 600, divers ≈ 33 000)
# [F, dgef_titres_2024], les mineurs (sans titre) étant rattachés au motif familial [H].
ENTREES_2024 = 313.2           # milliers [F]
PARTS_MOTIF = {"ue": 0.20, "etudes": 0.24, "famille": 0.27, "humanitaire": 0.12, "travail": 0.11, "autres": 0.06}
PART_FEMMES = {"travail": 0.35, "famille": 0.68, "etudes": 0.52, "humanitaire": 0.40, "ue": 0.50, "autres": 0.50}  # [H] calées sur 53 % au total [F]

# Profils d'âge à l'entrée (densité sur 0-105) : mélanges de lois log-normales décalées [H], contrôlés contre l'âge
# médian (26 ans) et la part des moins de 19 ans (≈ 25 %) des entrants 2024 (test `tests/test_labo_m29.py`).
_PROFILS_AGE = {  # (poids, mode, dispersion) par composante
    "travail": [(1.0, 31, 7.0)],
    "famille": [(0.50, 8, 5.0), (0.50, 30, 7.0)],     # enfants rejoignant ; conjoints
    "etudes": [(1.0, 22, 3.0)],
    "humanitaire": [(0.30, 10, 5.0), (0.70, 28, 8.0)],
    "ue": [(0.22, 8, 5.0), (0.78, 31, 9.0)],
    "autres": [(0.25, 10, 6.0), (0.75, 33, 10.0)],
}


def profil_age(motif: str) -> np.ndarray:
    v = np.zeros(len(AGES))
    for w, m, s in _PROFILS_AGE[motif]:
        v += w * np.exp(-0.5 * ((AGES - m) / s) ** 2)
    return v / v.sum()


# ------------------------------------------------------------------------------------------------------------------
# 2. Réémigration, fécondité, intégration
# ------------------------------------------------------------------------------------------------------------------
# Hasard annuel de départ selon la durée (≤ 5 ans / au-delà) [H] : calé pour que ≈ 25-30 % d'une cohorte d'entrants
# soit repartie après 10 ans, ordre de grandeur des sorties d'immigrés estimées par l'Insee (≈ 80-100 000 par an pour
# ≈ 300 000 entrées) [E, insee_flux]. Étudiants : départs élevés à la fin des études ; une part croissante reste
# (DGEF, parcours des étudiants primo-arrivants) [E, dgef_etudiants].
HASARD_DEPART = {"travail": (0.06, 0.02), "famille": (0.015, 0.01), "etudes": (0.14, 0.03),
                 "humanitaire": (0.01, 0.008), "ue": (0.09, 0.03), "autres": (0.05, 0.02)}
ICF_IMMIGREES = 2.3            # [F/E] indicateur conjoncturel de fécondité des femmes immigrées (Insee, ≈ 2,3) ; fourchette 1,9-2,6

# Taux d'emploi par motif, sexe et durée : E(d) = E∞ − (E∞ − E0)·exp(−d/τ) ; ancrages :
#   ELIPA 2 (titres 2018, hors étudiants) : 1 an après le titre, 73 % des hommes et 37 % des femmes en emploi ;
#   4 ans après, 68 % ; chômage des primo-arrivants 14 % en 2022 [F, elipa2] ;
#   ensemble des immigrés de 15-64 ans : taux d'emploi 62,4 % (2024), activité 71 % (2025) ; chômage hors UE 13,5 %,
#   UE 8 % [F, insee_emploi_2024, dsed_activite_2025].
# Étudiants : emploi d'appoint pendant 3 ans, puis taux des diplômés pour ceux qui restent [H].
# Calage (29/11/2026) : structure relative par motif issue des ancrages ci-dessus [H], puis facteurs communs par sexe
# sur E0 (F 0,673 ; H 0,888) et E∞ (F 1,124 ; H 1,094) et τ = 7,3 ans, estimés par moindres carrés sur les taux
# d'emploi des immigrés du recensement 2022 par sexe et durée de séjour (< 5, 5-9, 10-19, 20-29 ans ; 15-64 et
# 25-54 ans) : écart absolu moyen 1,5 point sur 16 cellules (5,0 points avant calage) [F, rp2022_fichier_detail ;
# labo/fiches/IMM/validation_rp2022.md]. Limite : coupe transversale (effets de cohorte et sorties sélectives
# confondus avec la durée).
EMPLOI = {  # motif: {sexe: (E0, E∞)} pour les 18-64 ans — calés sur le recensement 2022 (voir ci-dessus)
    "travail": {"H": (0.755, 0.897), "F": (0.471, 0.809)},
    "famille": {"H": (0.533, 0.810), "F": (0.202, 0.618)},
    "etudes": {"H": (0.710, 0.897), "F": (0.485, 0.854)},
    "humanitaire": {"H": (0.311, 0.766), "F": (0.101, 0.540)},
    "ue": {"H": (0.693, 0.853), "F": (0.444, 0.764)},
    "autres": {"H": (0.488, 0.722), "F": (0.202, 0.506)},
}
EMPLOI_ETUDIANT = 0.22         # [H] pendant les études (3 premières années)
TAU_INTEGRATION = 7.3          # [E] calé sur le recensement 2022 (fourchette 5-10)
CHOMAGE_ARRIVEE = 0.20         # taux de chômage des actifs à l'arrivée (hors UE) [H] → 11 % à long terme
CHOMAGE_LT = {"ue": 0.08, "autre": 0.11}  # [F] (UE 8 % ; hors UE 13,5 % pour l'ensemble, plus faible à durée longue [H])
# Efficacité relative (salaire horaire relatif × heures relatives) des emplois occupés, par motif : début → long terme
# [H] ; ordre de grandeur : écart de salaire moyen des immigrés de 15 à 25 % (fourchette 0,75-0,90).
EFFICACITE = {"travail": (0.90, 0.98), "famille": (0.70, 0.82), "etudes": (0.95, 1.05), "humanitaire": (0.65, 0.80),
              "ue": (0.95, 1.00), "autres": (0.70, 0.80)}

# ------------------------------------------------------------------------------------------------------------------
# 3. Dépenses publiques par personne (euros 2024, indexés ensuite sur le PIB nominal par habitant de la référence)
# ------------------------------------------------------------------------------------------------------------------
COUT_ELEVE = 8_700             # 3-17 ans, dépense publique moyenne par élève [E, depp_die] (fourchette 8 000-9 500)
COUT_ETUDIANT = 11_500         # enseignement supérieur, dépense publique par étudiant [E, depp_die]
SANTE_MOYENNE = 3_600          # consommation publique de santé par habitant (ONDAM ≈ 255 Md€) [F] ; profil par âge [H] :
SANTE_PROFIL = [(0, 18, 0.55), (18, 40, 0.55), (40, 60, 0.95), (60, 75, 1.9), (75, 106, 3.4)]
SANTE_RELATIF_ARRIVEE = 0.85   # moindre recours les premières années [H]
ARE_MOYENNE = 17_000           # allocation chômage moyenne par chômeur indemnisable, telle que versée par M8 [H] (RT-13)
# Prestations non contributives par personne bénéficiaire potentielle [H, calées sur les masses CNAF] :
FAMILLE_PAR_ENFANT = 2_600     # prestations familiales (≈ 35 Md€ / 13,6 M d'enfants couverts) [F, cnaf_chiffres]
LOGEMENT_PAR_PERSONNE = 520    # aides au logement : 16 Md€ / 68 M hab. ≈ 235 € ; ×2,2 pour les ménages immigrés récents [H]
MINIMA_PAR_ADULTE = 520        # RSA + prime d'activité ≈ 22 Md€ / 42 M adultes ≈ 520 € [F] ; la condition de
#                                cinq ans de séjour régulier pour le RSA des étrangers hors UE (CASF L262-4) [F]
MINIMA_DELAI = 5               # années [F]
ASILE_PAR_ARRIVANT = 14_000    # ADA + hébergement par demandeur et par an de procédure (≈ 2 Md€ / 145 000) [E, plf_asile] ;
DEMANDES_PAR_PROTEGE = 2.5     # demandeurs pris en charge par personne protégée (taux de protection ≈ 40 %) [H] — RT-14 :
#                                le levier « humanitaire » s'interprète comme une baisse des demandes, pas des rejets
ASILE_DUREE = 1.3              # durée moyenne de prise en charge (années) [H]
AME_PAR_BENEFICIAIRE = 2_650   # 1,2 Md€ / ≈ 460 000 bénéficiaires [F, plf_ame]
PENSION_COMPLETE = 22_000      # pension moyenne de droit direct (≈ 1 750 €/mois brut) [F, drees] ; proratisée par la durée
#                                d'activité en France / 43 ans × efficacité relative [H]
TRANSFERTS_A_L_ETRANGER = 0.05  # part du revenu d'activité des nouveaux arrivants envoyée à l'étranger [H] : non représentée en v0.1

FOURCHETTES = {  # paramètres [H] variés dans les tests de sensibilité (bas, central, haut)
    "TAU_INTEGRATION": (5.0, 7.3, 10.0), "ICF_IMMIGREES": (1.9, 2.3, 2.6), "EFFICACITE_ECHELLE": (0.9, 1.0, 1.1),
    "EMPLOI_ECHELLE": (0.9, 1.0, 1.1), "HASARD_ECHELLE": (0.6, 1.0, 1.5), "COUT_COLLECTIF": (0.0, 0.0, 4_500),
}
COUT_COLLECTIF = 0.0           # biens publics purs par habitant (défense, administration générale) : 0 au coût marginal
#                                (convention centrale) ; ≈ 4 500 € au coût moyen (variante, convention OCDE « biens publics »)


# ------------------------------------------------------------------------------------------------------------------
# 4. Scénarios
# ------------------------------------------------------------------------------------------------------------------
@dataclass
class Scenario:
    """Écart à la référence. Montants en milliers de personnes par an.
    entrees : {motif: {"delta": milliers/an} ou {"facteur": f (−0,5 = −50 %)}, + "debut", "montee" (années)}
    departs : {"milliers": par an, "debut", "duree", "profil": "irreguliers" | "ensemble"}
    prestations : {"familles": part supprimée, "logement": ..., "minima": ..., "champ": "hors_ue" | "etrangers",
                   "delai": années de résidence (None = toute la durée), "stock_concerne_m": millions de personnes
                   du stock existant concernées (None = estimation interne), "debut"}
    ame : {"suppression": True, "report": part des coûts reportée sur l'hôpital et l'urgence, "debut"}
    integration : {"gain_emploi": points (0,05 = +5 pts à durée longue), "motifs": [...], "cout": € par entrant, "debut"}
    travail_asile : {"gain_emploi_d0": points la première année pour le motif humanitaire, "debut"}
    solde_total : {année: solde migratoire total visé, en PERSONNES par an (comme l'Insee)} — variante démographique."""
    nom: str
    entrees: dict = field(default_factory=dict)
    departs: dict = field(default_factory=dict)
    prestations: dict = field(default_factory=dict)
    ame: dict = field(default_factory=dict)
    integration: dict = field(default_factory=dict)
    travail_asile: dict = field(default_factory=dict)
    solde_total: dict = field(default_factory=dict)
    parametres: dict = field(default_factory=dict)       # surcharges de FOURCHETTES (sensibilité)
    description: str = ""


def _frac(t, debut, montee=1):
    return 0.0 if t < debut else min(1.0, (t - debut + 1) / max(1, montee))


# ------------------------------------------------------------------------------------------------------------------
# 5. Projection des cohortes d'écart
# ------------------------------------------------------------------------------------------------------------------
_DEMO = {}


def demographie():
    """Quotients de mortalité et calendrier de fécondité de la projection centrale Insee 2026 (cache)."""
    if not _DEMO:
        import insee_projections as ip
        d = ip.charger("00_central")
        _DEMO.update(q={"F": d["qF"], "H": d["qH"]}, fec=d["fec"], smF=d["smF"], smH=d["smH"])
        h = ip.charger("15_smi_haut")
        _DEMO.update(marg_F=(h["smF"] - d["smF"]), marg_H=(h["smH"] - d["smH"]))
    return _DEMO


_NORM = {}


def _norme_sante() -> float:
    """RT-08 : facteur qui ramène la moyenne du profil de santé par âge à 1 sur la population 2024."""
    if "s" not in _NORM:
        import insee_projections as ip
        d = ip.charger("00_central")
        pop = (d["popF"] + d["popH"])[BASE].reindex(AGES).fillna(0).to_numpy()
        prof = np.zeros(len(AGES))
        for a0, a1, k in SANTE_PROFIL:
            prof[a0:a1] = k
        _NORM["s"] = float(pop.sum() / (pop * prof).sum())
    return _NORM["s"]


def _q(sexe, t):
    q = demographie()["q"][sexe]
    c = t if t in q.columns else (max(q.columns) if t > max(q.columns) else min(q.columns))
    return q[c].reindex(AGES).ffill().fillna(0).to_numpy()


def _fec(t):
    f = demographie()["fec"]
    c = t if t in f.columns else max(f.columns)
    v = f[c].reindex(AGES).fillna(0).to_numpy()
    return v / v.sum() * ICF_IMMIGREES if v.sum() > 0 else v


def _emploi(motif, sexe, d, age, p):
    """Taux d'emploi (personnes en emploi / population) d'une personne de durée de séjour d (années révolues)."""
    if age < 18 or age > 66:
        return 0.0
    if motif == "etudes" and d < 3:
        e = EMPLOI_ETUDIANT
    else:
        e0, ei = EMPLOI[motif][sexe]
        dd = d - 3 if motif == "etudes" else d
        e = ei - (ei - e0) * np.exp(-dd / p["TAU_INTEGRATION"])
    if age >= 60:
        e *= max(0.0, 1 - (age - 59) / 7)       # sorties d'activité entre 60 et 66 ans [H]
    return float(np.clip(e * p["EMPLOI_ECHELLE"], 0, 0.97))


def _chomage(motif, d, p):
    lt = CHOMAGE_LT["ue"] if motif == "ue" else CHOMAGE_LT["autre"]
    if motif == "ue":
        return lt
    return lt + (CHOMAGE_ARRIVEE - lt) * np.exp(-d / p["TAU_INTEGRATION"])


def _efficacite(motif, d, p):
    a, b = EFFICACITE[motif]
    return (b - (b - a) * np.exp(-d / 8.0)) * p["EFFICACITE_ECHELLE"]


def parametres(sc: Scenario) -> dict:
    p = {k: v[1] for k, v in FOURCHETTES.items()}
    p.update(sc.parametres or {})
    return p


def projeter(sc: Scenario, annees) -> pd.DataFrame:
    """Projette les cohortes d'écart. Renvoie, par année : population (totale, immigrés, descendants), actifs, emplois,
    efficacité des emplois, effectifs scolarisés, et dépenses publiques par catégorie (M€ de 2024)."""
    p = parametres(sc)
    ans = list(annees)
    # état : N[motif, sexe, âge, durée] ; descendants D[sexe, âge]
    N = np.zeros((len(MOTIFS), 2, len(AGES), DMAX + 1))
    D = np.zeros((2, len(AGES)))
    N2 = np.zeros_like(N)      # cohortes issues d'un solde net visé (variante démographique) : sans réémigration
    prof = {m: profil_age(m) for m in MOTIFS}
    rows = []
    for t in ans:
        # --- entrées de l'année t (milieu d'année : exposées à la moitié des risques, comptées au 1er janvier t+1)
        E = np.zeros_like(N)
        E2 = np.zeros_like(N)
        for i, m in enumerate(MOTIFS):
            spec = sc.entrees.get(m)
            if not spec:
                continue
            f = _frac(t, spec.get("debut", 2028), spec.get("montee", 1))
            base = ENTREES_2024 * PARTS_MOTIF[m]
            delta = spec["delta"] if "delta" in spec else spec.get("facteur", 0.0) * base
            for j, s in enumerate(SEXES):
                ps = PART_FEMMES[m] if s == "F" else 1 - PART_FEMMES[m]
                E[i, j, :, 0] += f * delta * ps * prof[m]
        # --- variante démographique : solde total visé, profil par âge marginal Insee, motifs au prorata [H]
        if sc.solde_total:
            dem = demographie()
            cible = pd.Series(sc.solde_total, dtype=float).reindex(range(min(sc.solde_total), max(ans) + 1)).interpolate().ffill()
            if t in cible.index:
                cen = float(dem["smF"].get(t, dem["smF"].iloc[:, -1]).sum() + dem["smH"].get(t, dem["smH"].iloc[:, -1]).sum())
                delta = cible[t] / 1e3 - cen / 1e3
                c = t if t in dem["marg_F"].columns else max(dem["marg_F"].columns)
                mF = dem["marg_F"][c].reindex(AGES).fillna(0).to_numpy(); mH = dem["marg_H"][c].reindex(AGES).fillna(0).to_numpy()
                tot = mF.sum() + mH.sum()
                for i, m in enumerate(MOTIFS):        # motifs au prorata des entrées 2024 [H]
                    E2[i, 0, :, 0] += delta * PARTS_MOTIF[m] * mF / tot
                    E2[i, 1, :, 0] += delta * PARTS_MOTIF[m] * mH / tot
        # --- départs supplémentaires depuis le stock existant (personnes présentes en référence)
        dep = 0.0
        if sc.departs:
            dp = sc.departs
            if dp.get("debut", 2028) <= t < dp.get("debut", 2028) + dp.get("duree", 5):
                dep = dp["milliers"]
        # vieillissement et sorties : N(t+1)[a+1, d+1] = N(t)[a, d] · (1 − q) · (1 − h)
        nouveau = np.zeros_like(N)
        nouveau2 = np.zeros_like(N)
        for i, m in enumerate(MOTIFS):
            h0, h1 = HASARD_DEPART[m]
            hz = np.array([h0 if d < 5 else h1 for d in range(DMAX + 1)]) * p["HASARD_ECHELLE"]
            for j, s in enumerate(SEXES):
                q = _q(s, t)
                surv = (1 - q)[:, None] * (1 - hz)[None, :]
                x = N[i, j] * surv + E[i, j] * ((1 - q / 2)[:, None] * (1 - hz / 2)[None, :])
                y = np.zeros_like(x)
                y[1:, 1:] = x[:-1, :-1]
                y[1:, DMAX] += x[:-1, DMAX]
                y[-1, :] += x[-1, :]
                nouveau[i, j] = y
                x2 = N2[i, j] * (1 - q)[:, None] + E2[i, j] * (1 - q / 2)[:, None]   # solde net : pas de hasard
                y2 = np.zeros_like(x2)
                y2[1:, 1:] = x2[:-1, :-1]
                y2[1:, DMAX] += x2[:-1, DMAX]
                y2[-1, :] += x2[-1, :]
                nouveau2[i, j] = y2
        naiss = 0.0
        fec = _fec(t)
        femmes = (N + N2)[:, 0].sum(axis=(0, 2))
        naiss = float((fec * femmes).sum())
        Dn = np.zeros_like(D)
        for j, s in enumerate(SEXES):
            q = _q(s, t)
            Dn[j, 1:] = (D[j] * (1 - q))[:-1]
            Dn[j, 0] = naiss * (0.488 if s == "F" else 0.512) * (1 - q[0] / 2)
        N, N2, D = nouveau, nouveau2, Dn
        # --- indicateurs au 1er janvier t+1 (attribués à l'année t+1 ; moyenne annuelle approchée)
        rows.append(_indicateurs(t + 1, N + N2, D, p, sc, dep, E + E2))
    out = pd.DataFrame(rows).set_index("annee")
    out.attrs["etat"] = (N + N2, D, p)                    # état final des cohortes (validation)
    if sc.departs:
        out = _ajouter_departs(out, sc, p)
    return out


def _indicateurs(t, N, D, p, sc, dep, E):
    actifs = emplois = eff = pens = sante = minima = logement = chom_sd = 0.0
    scol = etud = enfants = 0.0
    pop_imm = N.sum()
    for i, m in enumerate(MOTIFS):
        for j, s in enumerate(SEXES):
            X = N[i, j]
            for d in range(DMAX + 1):
                col = X[:, d]
                if np.abs(col).sum() <= 1e-12:
                    continue
                u = _chomage(m, d, p)
                for a in range(15, 70):
                    e = _emploi(m, s, d, a, p)
                    if e <= 0:
                        continue
                    emplois += col[a] * e
                    actifs += col[a] * e / (1 - u)
                    if d < 2:
                        chom_sd += col[a] * e / (1 - u) * u
                    eff += col[a] * e * _efficacite(m, d, p)
                scol += col[3:18].sum()
                if m == "etudes" and d < 3:
                    etud += col[18:30].sum()
                enfants += col[0:18].sum()
                # pensions acquises : personnes de 63 ans et plus, prorata de la durée en France
                vieux = col[63:].sum()
                if vieux > 0:
                    ages_arr = max(0, d)
                    pens += vieux * PENSION_COMPLETE * min(1.0, ages_arr / 43) * _efficacite(m, d, p)
                # santé
                for a0, a1, k in SANTE_PROFIL:
                    sante += col[a0:a1].sum() * SANTE_MOYENNE * _norme_sante() * k * (SANTE_RELATIF_ARRIVEE if d < 3 else 1.0)
                adultes = col[18:].sum()
                hors_ue = m != "ue"
                minima += adultes * MINIMA_PAR_ADULTE * (1.0 if (not hors_ue or d >= MINIMA_DELAI) else 0.0)
                logement += col.sum() * LOGEMENT_PAR_PERSONNE
    # RT-07 (partiel) : les descendants de 18 à 64 ans travaillent (taux d'emploi 58 %, efficacité 0,9) [F, insee_emploi_2024]
    desc_act = D[:, 18:65].sum()
    emplois += desc_act * 0.58; actifs += desc_act * 0.58 / 0.85; eff += desc_act * 0.58 * 0.9
    enfants_desc = D[:, :18].sum()
    scol += D[:, 3:18].sum()
    sante += sum(D[:, a0:a1].sum() * SANTE_MOYENNE * _norme_sante() * k for a0, a1, k in SANTE_PROFIL)
    logement += D.sum() * LOGEMENT_PAR_PERSONNE * 0.5      # [H] enfants : comptés à moitié (aide calculée par ménage)
    famille = (enfants + enfants_desc) * FAMILLE_PAR_ENFANT
    # asile : arrivants humanitaires de l'année (pris en charge ≈ 1,3 an) ; AME : non représentée dans les flux
    hum = E[MOTIFS.index("humanitaire")].sum()
    asile = hum * ASILE_PAR_ARRIVANT * ASILE_DUREE * DEMANDES_PAR_PROTEGE
    return {"annee": t, "population": pop_imm + D.sum(), "immigres": pop_imm, "descendants": D.sum(),
            "actifs": actifs, "emplois": emplois, "chomeurs_sans_droits": chom_sd, "efficacite": eff / emplois if emplois else 1.0,
            "eleves": scol, "etudiants": etud,
            "education_Meur": (scol * COUT_ELEVE + etud * COUT_ETUDIANT) / 1e3,   # milliers × € → M€
            "sante_Meur": sante / 1e3, "famille_Meur": famille / 1e3, "logement_Meur": logement / 1e3,
            "minima_Meur": minima / 1e3, "asile_Meur": asile / 1e3, "pensions_Meur": pens / 1e3,
            "collectif_Meur": (pop_imm + D.sum()) * p["COUT_COLLECTIF"] / 1e3}


def taux_par_duree(N, p, ages=(15, 64)):
    """Taux d'emploi et d'activité des cohortes par sexe et tranche de durée de séjour (validation contre le
    recensement 2022). Renvoie un DataFrame (sexe, tranche) → population, actifs, emplois, taux."""
    tranches = [("<5", 0, 4), ("5-9", 5, 9), ("10-19", 10, 19), ("20-29", 20, 29)]
    rows = []
    for j, s in enumerate(SEXES):
        for nom, d0, d1 in tranches:
            pop = act = emp = 0.0
            for i, m in enumerate(MOTIFS):
                for d in range(d0, min(d1, DMAX) + 1):
                    u = _chomage(m, d, p)
                    for a in range(ages[0], ages[1] + 1):
                        x = N[i, j, a, d]
                        e = _emploi(m, s, d, a, p)
                        pop += x; emp += x * e; act += x * e / (1 - u) if e > 0 else 0.0
            rows.append({"sexe": s, "duree": nom, "population": pop, "taux_emploi": emp / pop if pop else np.nan,
                         "taux_activite": act / pop if pop else np.nan})
    return pd.DataFrame(rows)


STOCK_IRREGULIER_MAX = 900     # milliers : borne haute du stock en séjour irrégulier (≈ 460 000 bénéficiaires de l'AME,
#                                estimations de 0,6 à 0,9 M) [H] — RT-06 : au-delà, le levier « stock » est refusé
COUT_ELOIGNEMENT = 15_000      # € par éloignement (rétention, escorte, transport, procédure) [H] ; ordre de grandeur :
#                                ≈ 1,8 Md€/an pour la lutte contre l'immigration irrégulière et 11 400 éloignements forcés
#                                en 2022 (Cour des comptes) — coût moyen bien supérieur, non marginal


def _ajouter_departs(out, sc, p):
    """Départs supplémentaires depuis le stock existant : personnes présentes depuis plusieurs années, profil
    « séjour irrégulier » (adultes 20-45 ans, emploi 50 % dont 40 % déclaré, AME, sans prestations) [H] ou « ensemble »
    (profil moyen des immigrés : 76 % de 15-64 ans employés à 62 %, 5 % d'enfants scolarisés) [F, rp2022]. Coût des
    éloignements compté (RT-06) ; mortalité et retours ultérieurs négligés."""
    dp = sc.departs
    prof = dp.get("profil", "irreguliers")
    if prof == "irreguliers" and dp["milliers"] * dp.get("duree", 5) > STOCK_IRREGULIER_MAX:
        raise ValueError(f"départs cumulés ({dp['milliers'] * dp.get('duree', 5):.0f} milliers) > stock irrégulier plausible")
    emploi, eff, declare = (0.50, 0.70, 0.40) if prof == "irreguliers" else (0.76 * 0.62, 0.85, 1.0)
    out["ame_Meur"] = out["ame_Meur"] if "ame_Meur" in out else 0.0          # RT-05 : colonne initialisée
    out["eloignements_Meur"] = 0.0
    cum = 0.0
    for t in out.index:
        flux = 0.0
        if dp.get("debut", 2028) < t <= dp.get("debut", 2028) + dp.get("duree", 5):
            cum += dp["milliers"]; flux = dp["milliers"]
        k = -cum                                  # milliers de personnes en moins
        out.loc[t, "population"] += k
        out.loc[t, "immigres"] += k
        e = k * emploi
        tot = out.loc[t, "emplois"] + e * declare
        out.loc[t, "efficacite"] = ((out.loc[t, "efficacite"] * out.loc[t, "emplois"] + e * declare * eff) / tot) if abs(tot) > 1e-9 else 1.0
        out.loc[t, "emplois"] += e * declare      # seuls les emplois déclarés entrent dans les comptes [H]
        out.loc[t, "actifs"] += e * declare / (1 - 0.11)
        out.loc[t, "eloignements_Meur"] += flux * COUT_ELOIGNEMENT / 1e3
        if prof == "irreguliers":
            out.loc[t, "ame_Meur"] += k * AME_PAR_BENEFICIAIRE * 0.6 / 1e3
        else:
            out.loc[t, "sante_Meur"] += k * SANTE_MOYENNE / 1e3
            out.loc[t, "education_Meur"] += k * 0.05 * COUT_ELEVE / 1e3
            out.loc[t, "famille_Meur"] += k * 0.25 * FAMILLE_PAR_ENFANT / 1e3
            out.loc[t, "logement_Meur"] += k * LOGEMENT_PAR_PERSONNE / 1e3
            out.loc[t, "minima_Meur"] += k * 0.8 * MINIMA_PAR_ADULTE / 1e3
        out.loc[t, "collectif_Meur"] += k * p["COUT_COLLECTIF"] / 1e3
    return out


# ------------------------------------------------------------------------------------------------------------------
# 6. Conditions d'accès aux prestations, AME, intégration (stock existant)
# ------------------------------------------------------------------------------------------------------------------
# Stock concerné par une restriction de prestations aux étrangers hors UE : ≈ 11 % des foyers allocataires sont de
# nationalité étrangère, ≈ 16 % des personnes couvertes nées à l'étranger [F, cnaf_etrangers] ; citoyens de l'EEE
# ≈ 2 % des bénéficiaires des allocations familiales [F, an_qe_29143]. Part des montants CAF (≈ 96 Md€, dont prestations
# familiales ≈ 35 Md€, logement ≈ 16 Md€, RSA et prime d'activité ≈ 22 Md€) versée à des foyers étrangers hors UE :
# ≈ 11 % ± 3 points [H : part des foyers × montant relatif ≈ 1,2, moins la part UE].
MASSES_CAF_MD = {"familles": 35.0, "logement": 16.0, "minima": 22.0}
PART_HORS_UE = 0.11            # [H] fourchette 0,08-0,14
# Part de ces montants versée à des personnes résidant depuis moins de N années [H] : 25 % pour 5 ans (les
# résidents récents sont surreprésentés parmi les allocataires des minima).
PART_RECENTS_5ANS = 0.25
# Protections juridiques qui limitent le champ effectif (part des montants hors UE non atteignable) [H] :
# réfugiés (convention de Genève, égalité de traitement), accords d'association UE-Maghreb-Turquie (égalité de
# traitement en sécurité sociale pour les travailleurs et leur famille), principe d'égalité (Conseil constitutionnel).
PART_PROTEGEE = 0.60           # RT-11 : central 0,60 [H] ; variantes 0,35 (révision constitutionnelle et renégociations)
#                                et 1,0 (droit constant : décision n° 2024-6 RIP, directives 2011/98, 2003/109, 2011/95, CEDH)


def economies_prestations(sc: Scenario, t: int) -> dict:
    """Économie statique (M€ de 2024, signe +) d'une restriction d'accès aux prestations pour le stock existant,
    avant réactions. Renvoie aussi l'effet sur l'emploi (milliers) et les départs induits [H], tous deux nuls par défaut."""
    pr = sc.prestations
    if not pr or t < pr.get("debut", 2028):
        return {"economie_Meur": 0.0}
    part = PART_HORS_UE          # RT-02 : les citoyens de l'UE sont protégés par le droit de l'Union quel que soit le champ
    if pr.get("delai") is not None:
        part *= min(1.0, PART_RECENTS_5ANS * pr["delai"] / 5)
    part *= (1 - pr.get("part_protegee", PART_PROTEGEE))
    eco = sum(MASSES_CAF_MD[k] * 1e3 * part * pr.get(k, 0.0) for k in MASSES_CAF_MD)
    return {"economie_Meur": eco}


def effets_ame(sc: Scenario, t: int) -> float:
    a = sc.ame
    if not a or t < a.get("debut", 2028) or not a.get("suppression"):
        return 0.0
    return -AME_PAR_BENEFICIAIRE * 460 / 1e3 * (1 - a.get("report", 0.35))   # M€ (économie nette : signe −)


# ------------------------------------------------------------------------------------------------------------------
# 7. Transmission au modèle bouclé (programme M23)
# ------------------------------------------------------------------------------------------------------------------
def resultats(sc: Scenario, annees=range(2026, 2048)) -> pd.DataFrame:
    """Tableau complet : projection des cohortes + conditions + intégration (M€ de 2024)."""
    r = projeter(sc, annees)
    for c in ("ame_Meur", "eloignements_Meur"):
        if c not in r:
            r[c] = 0.0
    # RT-11 : une restriction des prestations s'applique aussi aux cohortes d'écart hors UE (sinon, combinée à une baisse
    # des entrées, les prestations des entrants évités seraient comptées deux fois)
    pr = sc.prestations
    if pr:
        f = 1 - (1 - pr.get("part_protegee", PART_PROTEGEE)) * (1 - PARTS_MOTIF["ue"])
        for k, col in (("familles", "famille_Meur"), ("logement", "logement_Meur"), ("minima", "minima_Meur")):
            if pr.get(k):
                masque = r.index >= pr.get("debut", 2028)
                r.loc[masque, col] *= 1 - (1 - f) * pr[k]
    r["prestations_conditions_Meur"] = [-economies_prestations(sc, t)["economie_Meur"] for t in r.index]
    if sc.ame.get("suppression") and sc.departs:     # RT-09 b : l'économie d'AME des départs n'est pas cumulable
        masque = r.index >= sc.ame.get("debut", 2028)
        r.loc[masque, "ame_Meur"] *= sc.ame.get("report", 0.35)
    r["ame_Meur"] += [effets_ame(sc, t) for t in r.index]
    ig = sc.integration
    r["integration_Meur"] = 0.0
    if ig:
        # coût d'une politique d'intégration (formation linguistique et professionnelle) par entrant de l'année
        for t in r.index:
            if t >= ig.get("debut", 2028):
                r.loc[t, "integration_Meur"] = ig.get("cout", 0.0) * ENTREES_2024 * sum(PARTS_MOTIF[m] for m in ig.get("motifs", MOTIFS)) / 1e3
    return r


def depenses_publiques(r: pd.DataFrame) -> pd.DataFrame:
    """Ventilation M8 : consommation publique (éducation, santé, asile hébergement, intégration, AME, biens collectifs)
    et prestations en espèces (familles, logement, minima, pensions, allocation de demandeur d'asile)."""
    conso = (r.education_Meur + r.sante_Meur + 0.7 * r.asile_Meur + r.integration_Meur + r.ame_Meur + r.collectif_Meur
             + r.get("eloignements_Meur", 0.0))
    # RT-13 : M8 verse l'allocation chômage moyenne aux chômeurs ajoutés ; les primo-arrivants (< 2 ans) n'ont pas de
    # droits : correction négative
    prest = (r.famille_Meur + r.logement_Meur + r.minima_Meur + r.pensions_Meur + 0.3 * r.asile_Meur
             + r.prestations_conditions_Meur - r.get("chomeurs_sans_droits", 0.0) * ARE_MOYENNE / 1e3)
    return pd.DataFrame({"conso_publique_Meur": conso, "prestations_Meur": prest})


def gains_integration(sc: Scenario, env, ex) -> None:
    """Politique d'intégration ou droit au travail des demandeurs d'asile : hausse du taux d'emploi des immigrés récents
    du stock existant [H] (ordre de grandeur : formation linguistique, +4 à +6 pts de participation, Lochmann,
    Rapoport et Speciale, 2019 [E, lochmann2019])."""
    ig, ta = sc.integration, sc.travail_asile
    if not ig and not ta:
        return
    pa = ex.population_active.copy()
    for t in pa.index:
        k = 0.0
        if ig and t >= ig.get("debut", 2028):
            # RT-10 : l'effet porte sur toutes les cohortes formées depuis le début de la politique (effet durable),
            # retenue ≈ 80 % [H]
            n_rec = ENTREES_2024 * sum(PARTS_MOTIF[m] for m in ig.get("motifs", MOTIFS)) * (t - ig.get("debut", 2028) + 1) * 0.8
            k += n_rec * 0.75 * ig.get("gain_emploi", 0.0)            # 75 % d'âge actif [H]
        if ta and t >= ta.get("debut", 2028):
            k += ENTREES_2024 * PARTS_MOTIF["humanitaire"] * 0.75 * ta.get("gain_emploi_d0", 0.0)
        pa[t] = pa[t] + k
    ex.population_active = pa


def programme(sc: Scenario, env, annees=None):
    """Programme M23 : applique l'écart de migrations aux exogènes de l'environnement."""
    import m23_regimes as G
    import m8_modele as M8
    annees = annees or env.annees
    r = resultats(sc, range(min(annees) - 1, max(annees) + 1))
    dep = depenses_publiques(r)
    ref = env.reference
    # indexation des montants de 2024 sur le PIB nominal par habitant de la référence [H]
    pop = _population_reference()
    idx = (ref.pib_nominal / pop.reindex(ref.index).interpolate().ffill()) / (float(ref.pib_nominal[BASE]) / float(pop[BASE]))
    deflateur = ref.pib_nominal / ref.pib

    def appliquer(mod, ex):
        # population active et chômage structurel (composition)
        import m30_population_active as M30
        pa = ex.population_active.copy()
        dpa_m = {}
        cs = ex.chomage_structurel.copy()
        prod = (ex.productivite.copy() if ex.productivite is not None else pd.Series(0.0, index=pa.index))
        niveau_prec = 0.0
        for t in pa.index:
            if t not in r.index:
                continue
            da = float(r.actifs[t])                                  # milliers
            de = float(r.emplois[t])
            base_pa = float(pa[t])
            u_ref = float(cs.get(t, cs.iloc[-1]))
            u_nouv = 100 * (1 - de / da) if abs(da) > 1e-9 else u_ref
            dpa_m[t] = da
            cs[t] = (u_ref * base_pa + u_nouv * da) / (base_pa + da)
            # productivité moyenne par emploi (effet de composition) : log(1 + s·(eff − 1)), s = part des emplois
            emploi_ref = base_pa * (1 - u_ref / 100)
            s = de / (emploi_ref + de)
            # RT-04 : effet de composition sur l'efficacité du travail ; M8 traite `productivite` comme une PGF ajoutée
            # au potentiel puis amplifiée par l'ajustement du capital (×1/(1−α)) : on transmet (1 − α) × l'effet
            niveau = (1 - M8.ALPHA_K) * float(np.log(1 + s * (float(r.efficacite[t]) - 1)))
            prod[t] = prod.get(t, 0.0) + (niveau - niveau_prec)
            niveau_prec = niveau
        # refonte v2 : population active par le point d'entrée unique (M30, composante « migrations »)
        M30.poser(ex, "migrations", pd.Series(dpa_m))
        ex.chomage_structurel, ex.productivite = cs, prod
        gains_integration(sc, env, ex)
        # dépenses publiques
        g_part = mod.T.Fd.loc[mod.P, ["P3_S13", "P3_S15"]].values.sum() + mod.T.Fm.loc[mod.P, ["P3_S13", "P3_S15"]].values.sum()
        B = mod.B
        cp = ex.conso_publique.copy()
        cp_B = float(cp[B])
        aj = (ex.ajust_prestations.copy() if ex.ajust_prestations is not None else pd.Series(0.0, index=cp.index))
        for t in cp.index:
            if t not in dep.index or t < 2026:
                continue
            # consommation publique en volume : M€ de 2024 → M€ courants (indexés sur le PIB nominal par habitant) →
            # volume aux prix de l'année de base (déflateur du PIB [H]) ; ajout absolu à l'indice (g_part = niveau de B)
            nominal = float(dep.conso_publique_Meur[t]) * float(idx.get(t, 1.0))
            defl_B = float(mod.macro.pib_cp[B]) / float(mod.macro.pib[B])        # année de base (observée)
            vol_B = nominal / (float(deflateur[t]) / defl_B)
            cp[t] = cp[t] + cp_B * vol_B / g_part
            aj[t] = aj.get(t, 0.0) + float(dep.prestations_Meur[t]) * float(idx.get(t, 1.0))
        ex.conso_publique, ex.ajust_prestations = cp, aj

    return G.Programme(sc.nom, appliquer, sc.description or sc.nom)


_POP = {}


def _population_reference() -> pd.Series:
    if not _POP:
        import insee_projections as ip
        d = ip.charger("00_central")
        _POP["s"] = (d["popF"] + d["popH"]).sum() / 1e3              # milliers
    return _POP["s"]


# ------------------------------------------------------------------------------------------------------------------
# 8. Variante démographique pure (IMM-01) : population active avec taux d'activité moyens par âge
# ------------------------------------------------------------------------------------------------------------------
def programme_demographique(solde_total: dict, env, nom: str | None = None):
    """Solde migratoire total visé (milliers par an), profil par âge marginal Insee, taux d'activité moyens par âge
    et sexe (ceux de M9, observés avant 55 ans) — sans différence d'intégration, de chômage ni de productivité.
    Sert de pont avec les variantes Insee et le COR, et de borne « migrants identiques aux résidents »."""
    import m23_regimes as G
    import m9_retraites as R9
    act = R9.ActiviteSeniors()
    dem = demographie()
    ans = env.annees

    def pop_delta():
        ages = AGES
        P = {"F": np.zeros(len(ages)), "H": np.zeros(len(ages))}
        out = {}
        cible = pd.Series(solde_total, dtype=float).reindex(range(min(solde_total), max(ans) + 1)).interpolate().ffill()
        for t in range(min(ans), max(ans) + 1):
            out[t] = {s: P[s].copy() for s in P}
            cen = float(dem["smF"].get(t, dem["smF"].iloc[:, -1]).sum() + dem["smH"].get(t, dem["smH"].iloc[:, -1]).sum())
            delta = (cible[t] - cen) / 1e3 if t in cible.index else 0.0     # milliers (RT-01 : unités homogènes)
            c = t if t in dem["marg_F"].columns else max(dem["marg_F"].columns)
            m = {"F": dem["marg_F"][c].reindex(ages).fillna(0).to_numpy(), "H": dem["marg_H"][c].reindex(ages).fillna(0).to_numpy()}
            tot = m["F"].sum() + m["H"].sum()
            for s in P:
                q = _q(s, t)
                x = P[s] * (1 - q) + delta * m[s] / tot * (1 - q / 2)
                y = np.zeros_like(x); y[1:] = x[:-1]; y[-1] += x[-1]
                P[s] = y
        return out

    D = pop_delta()

    def taux(sx, t):
        r = np.zeros(len(AGES))
        for a0 in range(15, 75, 5):
            a1 = a0 + 4
            if a0 >= 55:
                v = R9.taux_age(np.arange(a0, a1 + 1), t, act.A(sx, t), act.theta[sx], "actuelle", sx)
            else:
                o = act.obs[(act.obs.sexe == sx) & (act.obs.a0 == a0)].set_index("annee").activite
                v = np.full(5, float(o.get(t, o.iloc[-1])))
            r[a0:a1 + 1] = v
        return r

    def appliquer(mod, ex):
        import m30_population_active as M30          # refonte v2 : composante « demographie » de M30
        M30.poser(ex, "demographie", {t: (D[t]["F"] * taux("F", t)).sum() + (D[t]["H"] * taux("M", t)).sum()
                                      for t in ex.population_active.index if t in D})

    prog = G.Programme(nom or f"solde migratoire {solde_total}", appliquer, "variante démographique pure")
    prog.delta_population = {t: float(D[t]["F"].sum() + D[t]["H"].sum()) for t in D}
    prog.delta_population_age = D          # moteur dynamique (M34) : écart par sexe et âge (milliers, 1er janvier)
    return prog
