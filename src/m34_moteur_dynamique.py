"""M34 — Moteur macro-micro dynamique (version 0.1).

Relie, année par année, le modèle macroéconomique (M23 / M8, configuration p5) et la population dynamique de
microsimulation (M32 démographie et ménages, M33 statuts et revenus), avec un recalcul annuel des impôts et des
prestations par OpenFisca (M4) et une boucle de rétroaction limitée à la consommation des ménages.

Un « monde » = (trajectoire macroéconomique, hypothèses démographiques, règle de retraite, mesures des ménages).
Le monde de référence et le monde d'un programme partagent l'échantillon de départ et les nombres aléatoires (M32) :
les écarts individuels mesurent l'effet du programme sur les mêmes personnes, suivies dix ans.

Conventions (document 36, § 3) :
1. **Législation indexée sur les prix.** OpenFisca est appliqué avec la législation 2024 (barèmes de l'IR, montants
   des prestations), aux revenus de l'année t exprimés en euros de 2024 (déflatés par le prix de la consommation du
   monde), et les résultats sont réexprimés en euros courants : en « politique inchangée », barèmes et prestations
   suivent les prix. Une croissance des salaires réels fait donc monter l'impôt (progressivité à froid) et baisser
   les prestations sous condition de ressources — effet absent de la microsimulation statique.
2. **Mesures des ménages d'un programme** : barème de l'IR et prestations (OpenFisca) recalculés chaque année sur la
   population de l'année ; aides au logement (facteur sur l'aide calculée) ; CSG (taux sur les assiettes dynamiques,
   règles de M10) ; transferts sans équivalent dans la microsimulation répartis selon les clés de M16 (chômeurs,
   prestations, salaires) ; mesures de pension (indexation, minimum vieillesse) appliquées aux pensions individuelles ;
   âge légal par la règle de liquidation du monde (M33). Les taxes sur la consommation passent par le prix de la
   consommation du monde (déflateur) : elles ne sont pas ajoutées une seconde fois.
3. **Boucle de consommation** (§ 4) : la macro détermine les trajectoires ; les ménages en reçoivent salaires,
   emploi, pensions et prix ; OpenFisca calcule leurs revenus disponibles ; la variation du revenu par décile, en
   écart à la référence, corrige le revenu « effectif » de l'équation de consommation de M8 :
       Δ_t = Σ_d ΔR_{d,t} (π_d / π̄ − 1)   (M14 : seul le profil relatif des propensions intervient),
   qui remplace la correction statique de M14 (`mesure_menages["conso"]`, calculée sur les revenus 2024 et indexée
   sur le PIB). La macro est relancée jusqu'à convergence (point fixe).
   Absence de double compte : (i) le niveau du revenu disponible reste celui du compte macroéconomique — seule la
   répartition est injectée, et elle est nulle si le programme touche tous les déciles en proportion de leur revenu ;
   (ii) les revenus du patrimoine ne sont pas repris dans ΔR (M8 traite déjà leur concentration par la propension du
   dernier centile) ; (iii) la référence n'est pas corrigée (la correction est définie en écart à la référence) ;
   (iv) les montants budgétaires des mesures restent ceux de la macro : le rendement dynamique calculé par la
   microsimulation est publié comme contrôle, pas réinjecté.
"""
from __future__ import annotations

import copy
import json
import os
import pathlib
import pickle
import subprocess
import sys
import time

import numpy as np
import pandas as pd

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RACINE / "src"), str(RACINE / "tests"), str(RACINE)]
import m32_population_dynamique as M32  # noqa: E402
import m33_trajectoires as M33  # noqa: E402

TMP = pathlib.Path("/tmp/m34")
ANNEE_BASE = 2024
ANNEES = tuple(range(2025, 2037))
PRESTATIONS = ("rsa", "ppa", "af", "aide_logement")
RECOURS = {"rsa": 0.68, "ppa": 0.66, "af": 1.0, "aide_logement": 1.0}      # M10 (recours apparent en masse)
MOIS = "2024-10"
PART_UE_ENTREES = 0.20
CARRIERES = True          # V3-02 : carrières et pensions individuelles (M35) ; False = moteur v0.1 (pension = 72 % du salaire)
COLS_OF = ["men", "foyer", "role", "LPRM", "NUMF", "LIENF", "age", "STAT_CONJ", "TACT", "STAT", "STOCD", "SURF",
           "DEPT", "EMPL", "salaires", "pensions", "per", "poids", "ETUD", "GS", "SEXE"]


# ==================================================================================================================
# 1. OpenFisca annuel (processus séparé : mémoire)
# ==================================================================================================================
def _travailleur(chemin_entree: str, chemin_sortie: str):
    """Exécuté dans un processus neuf : IR (chaîne de validation_M4) et prestations (M4) d'une population."""
    import m4_openfisca as mo
    import m4_prestations as mp
    import validation_M4 as v4
    d = pd.read_pickle(chemin_entree)
    ind, fo = d["ind"], d["fo"]
    out = {}
    if d.get("ir", True):
        e = {"f2dc": fo.au_dividendes, "f2tr": fo.au_interets, "f3vg": fo.au_plus_values,
             "f4ba": fo.au_foncier + fo.au_independants, "f8tk": fo.f8tk,
             **{c[4:]: fo[c] for c in fo.columns if c.startswith("dep_")}}
        r = mo.impot(ind, ANNEE_BASE, variables=("nbptr", "ip_net", "prelevement_forfaitaire_unique_ir",
                                                  "credits_impot", "reductions", "rfr"),
                     entrees_foyer=e, entrees_individu={"f6ns": "per"})
        # RFR complet : RFR d'OpenFisca (salaires, pensions, revenus du capital et au barème déclarés) + revenus du RFR
        # non imposés au barème (poste « exonéré » de M4) + heures supplémentaires exonérées ; à l'année de base, il
        # reproduit le RFR DGFiP attribué au foyer par M4 (convention de M10)
        rfr = (r.rfr_of + fo.au_exonere.reindex(r.index).fillna(0) + fo.hs_foyer.reindex(r.index).fillna(0)
               + fo.rfr_resid.reindex(r.index).fillna(0))
        avant = r.ip_net_of + r.prelevement_forfaitaire_unique_ir_of + v4.cehr(fo.assign(rfr=rfr.reindex(fo.index).fillna(0))).reindex(r.index).fillna(0)
        avant = avant.where(avant >= 61, 0.0)
        net = avant - r.credits_impot_of - r.reductions_of - fo.resid.reindex(r.index).fillna(0.0)
        out["ir"] = pd.DataFrame({"ir_net": net, "rfr": rfr, "nbptr": r.nbptr_of})
    if d.get("prest", True):
        # prestations : revenus d'activité complets (heures supplémentaires et salaires étrangers compris), comme M10
        ind_p = ind.assign(salaires=ind.salaires + ind.hs + ind.sal_etranger)
        p = mp.prestations(ind_p, MOIS, variables=PRESTATIONS, p_emploi=0.75)
        m_ = pd.Series(p.index.str.rsplit("_", n=1).str[0], index=p.index)
        out["prest"] = pd.DataFrame({v: (p[v] * 12 * RECOURS[v]).groupby(m_).sum() for v in PRESTATIONS})
    pd.to_pickle(out, chemin_sortie)


def openfisca(P: pd.DataFrame, F: pd.DataFrame, deflateur: float, reforme: dict | None, nom: str,
              ir: bool = True, prest: bool = True) -> dict:
    """Impôt net par foyer et prestations par ménage (euros courants) d'une population vivante. Les montants
    monétaires sont déflatés (euros 2024) pour la législation 2024, puis réexprimés en euros courants."""
    TMP.mkdir(exist_ok=True)
    v = P[P.vivant].copy()
    ind = v[COLS_OF + ["hs", "sal_etranger"]].copy()
    ind.index = v.id.astype(str).to_numpy()
    for c in ("salaires", "pensions", "per", "hs", "sal_etranger"):
        ind[c] = ind[c].astype(float) / deflateur
    ind["TACT"] = ind.TACT.astype(str)
    fo = F.reindex(ind.foyer.unique()).copy()
    for c in [c for c in fo.columns if c.startswith(("au_", "dep_"))] + ["f8tk", "reste_of", "resid", "rfr_resid"]:
        fo[c] = fo[c].fillna(0.0).astype(float) / deflateur
    fo["hs_foyer"] = (v.hs / deflateur).groupby(v.foyer).sum().reindex(fo.index).fillna(0.0).to_numpy()
    fo["couple"] = ind.groupby("foyer").role.apply(lambda r: (r == "conj").any()).reindex(fo.index).fillna(False)
    fo = fo.fillna(0.0)
    e = TMP / f"of_{nom}_in.pkl"
    s = TMP / f"of_{nom}_out.pkl"
    pd.to_pickle({"ind": ind, "fo": fo, "ir": ir, "prest": prest}, e)
    env = dict(os.environ)
    env.pop("M4_REFORME", None)
    if reforme:
        f = TMP / f"reforme_{nom}.json"
        deb = str(reforme.get("debut", "2024-01-01"))
        deb = "2024-01-01" if deb[:4] > "2024" else deb
        f.write_text(json.dumps({"debut": deb, "parametres": _reforme_2024(reforme["parametres"])}), encoding="utf-8")
        env["M4_REFORME"] = str(f)
    code = (f"import sys; sys.path[:0]=[{str(RACINE / 'src')!r},{str(RACINE / 'tests')!r}]; "
            f"import m34_moteur_dynamique as M; M._travailleur({str(e)!r}, {str(s)!r})")
    for essai in range(3):                 # un processus concurrent peut saturer la mémoire : nouvel essai
        r_ = subprocess.run([sys.executable, "-c", code], env=env)
        if r_.returncode == 0:
            break
        time.sleep(30)
    else:
        raise RuntimeError(f"OpenFisca : échec répété ({nom})")
    out = pd.read_pickle(s)
    if "ir" in out:
        out["ir"] = out["ir"] * deflateur
        out["ir"]["nbptr"] = out["ir"]["nbptr"] / deflateur
    if "prest" in out:
        out["prest"] = out["prest"] * deflateur
    return out


def _reforme_2024(par: dict) -> dict:
    """Législation 2024 réformée : les dates d'effet postérieures à 2024 sont ramenées au 1er janvier 2024 (la réforme
    est appliquée aux années où la mesure est en vigueur) ; les dates de 2024 (ex. RSA au 1er octobre, après la
    revalorisation d'avril) sont conservées."""
    out = {}
    for k, v in par.items():
        if isinstance(v, dict) and "debut" in v and str(v["debut"])[:4] > "2024":
            v = {**v, "debut": "2024-01-01"}
        out[k] = v
    return out


# ==================================================================================================================
# 2. État de départ
# ==================================================================================================================
def etat_de_base() -> dict:
    """Population de départ (sous-échantillon 0 de M10) et variables fiscales des foyers (décomposition des autres
    revenus de la chaîne M4, résidus de réductions et crédits). Mis en cache."""
    f = TMP / "etat_base.pkl"
    if f.exists():
        return pd.read_pickle(f)
    TMP.mkdir(exist_ok=True)
    import m10_couplage as C
    import m4_population as m4
    import validation_M4 as v4
    C.evaluer("base", None)                                  # résidus RICI (resid_base.pkl) et prestations de base
    ind, fo = M32.base_depuis_m10(0)
    d = pd.read_pickle(v4.TMP / "prep.pkl")
    fo_all, reste_all = d["fo"], d["reste"]
    tot = m4.totaux_cases(2024)
    au = m4.repartir_autres(fo_all, reste_all, tot, eta_capital=0.8)
    if v4.RECALER:
        cov = fo_all.poids.sum() / m4.charger_ircom().foyers.sum()
        au = m4.recaler_capital_deciles(fo_all, au, m4.deciles_rfr_par_part(fo_all, fo_all.nbptr), m4.lire_deciles_dgfip(2024),
                                        masse_bareme=(tot["foncier"] + tot["independants"]) * cov)
    for c in au.columns:
        fo["au_" + c] = au[c].reindex(fo.index).fillna(0.0)
    fo["resid"] = pd.read_pickle(C.TMP / "resid_base.pkl").reindex(fo.index).fillna(0.0)
    fo["reste_of"] = fo["reste"]                            # revenus du RFR hors salaires et pensions (cases OF exclues)
    fo["reste_base"] = fo["reste"]
    # résidu de RFR par foyer (écart entre le RFR DGFiP attribué par M4 et le RFR reconstitué par OpenFisca avec les
    # cases décomposées : abattements et déductions traités différemment) : conservé et indexé, comme le résidu des
    # réductions et crédits d'impôt ; garantit l'identité de l'année de base avec la microsimulation statique
    fo["rfr_resid"] = 0.0
    etat = M32.initialiser(ind, fo)
    of = openfisca(etat["P"], etat["F"], 1.0, None, "base_residu", prest=False)
    etat["F"]["rfr_resid"] = (fo.rfr - of["ir"].rfr.reindex(fo.index).fillna(0.0)).fillna(0.0)
    pd.to_pickle(etat, f)
    return etat


# ==================================================================================================================
# 3. Niveau de vie des ménages d'une année
# ==================================================================================================================
def niveau_de_vie(P: pd.DataFrame, F: pd.DataFrame, of: dict, mesures: dict, t: int, macro: pd.DataFrame) -> pd.DataFrame:
    """Revenu disponible et niveau de vie par ménage (euros courants), convention M10 :
    revenu = RFR (salaires et pensions après abattements, revenus du capital et autres revenus) − IR net + prestations
    − CSG supplémentaire + transferts (M16)."""
    v = P[P.vivant]
    ordre = v.sort_values(["men", "age"], ascending=[True, False])
    rang = ordre.groupby("men").cumcount()
    uc = pd.Series(np.where(rang == 0, 1.0, np.where(ordre.age >= 14, 0.5, 0.3)), index=ordre.index).groupby(ordre.men).sum()
    ir = of["ir"]
    foy = v.groupby("foyer").men.first()
    rfr = ir.rfr.groupby(foy.reindex(ir.index)).sum()
    irn = ir.ir_net.groupby(foy.reindex(ir.index)).sum()
    pr = of["prest"].reindex(uc.index).fillna(0.0)
    # condition de résidence (RSA et prime d'activité) : cinq ans de titre de séjour pour les ressortissants hors UE
    # [D : CASF L262-4] ; les ménages d'immigrés arrivés depuis moins de cinq ans n'y ont droit que pour la part UE des
    # entrées (20 %, M29)
    rec = v[(v.origine == "migrant") & (v.entree > t - 5)].men.unique()
    if len(rec):
        for c in ("rsa", "ppa"):
            pr.loc[pr.index.isin(rec), c] *= PART_UE_ENTREES
    if mesures.get("aides_logement") and t >= mesures["aides_logement"][1]:
        pr["aide_logement"] = pr["aide_logement"] * mesures["aides_logement"][0]
    M = pd.DataFrame(index=uc.index)
    M["uc"] = uc
    M["poids"] = v.groupby("men").poids.first()
    M["rfr"] = rfr.reindex(M.index).fillna(0.0)
    M["ir"] = irn.reindex(M.index).fillna(0.0)
    for c in PRESTATIONS:
        M[c] = pr[c]
    M["prest"] = pr[list(PRESTATIONS)].sum(axis=1)
    M["salaires"] = v.salaires.where(v.etat == "E", 0.0).groupby(v.men).sum().reindex(M.index).fillna(0.0)
    M["chomage"] = v.salaires.where(v.etat == "U", 0.0).groupby(v.men).sum().reindex(M.index).fillna(0.0)
    M["pensions"] = v.pensions.groupby(v.men).sum().reindex(M.index).fillna(0.0)
    M["patrimoine"] = (F.reste_of.reindex(foy.index).fillna(0).groupby(foy).sum()).reindex(M.index).fillna(0.0)
    # CSG (mesure du programme) : règles de M10 sur les assiettes dynamiques, en euros courants
    M["csg"] = 0.0
    if mesures.get("csg") and t >= mesures["csg"]["debut"]:
        c = mesures["csg"]
        nb = ir.nbptr.reindex(foy.index).fillna(1.0)
        rfr_f = ir.rfr.reindex(foy.index).fillna(0.0)
        defl = float(macro.pc[t] / macro.pc[ANNEE_BASE])
        s = c["seuils"]
        seuil = (s["plein"] + 2 * (nb - 1) * s["demi_part"] * 1.55) * defl
        sal_f = v.salaires.where(v.etat == "E", 0.0).groupby(v.foyer).sum().reindex(foy.index).fillna(0.0)
        pen_f = v.pensions.groupby(v.foyer).sum().reindex(foy.index).fillna(0.0).where(rfr_f >= seuil, 0.0)
        d = c["points_activite"] / 100 * sal_f * c["k_a"] + c["points_retraite"] / 100 * pen_f * c["k_p"]
        M["csg"] = d.groupby(foy).sum().reindex(M.index).fillna(0.0)
    # transferts sans équivalent dans la microsimulation (clés de M16), montants indexés sur le PIB nominal du monde
    M["transferts"] = 0.0
    for montant, cle, deb in mesures.get("transferts", []):
        if t < deb or not montant:
            continue
        k_ = {"chomeurs": v.etat.eq("U").groupby(v.men).sum(), "prestations": M.prest,
              "salaires": M.salaires, "patrimoine": M.patrimoine}[cle].reindex(M.index).fillna(0.0)
        tot = float((k_ * M.poids).sum())
        if tot > 0:
            # montant (M€ 2025, part de la population couverte par l'échantillon) × indice du PIB nominal
            M["transferts"] += k_ * montant * 1e6 * mesures.get("couverture", 1.0) * float(macro.pib_nominal[t] / macro.pib_nominal[2025]) / tot
    M["revenu"] = (M.rfr - M.ir + M.prest - M.csg + M.transferts).clip(lower=0.0)
    M["nv"] = M.revenu / M.uc
    M["nv_reel"] = M.nv / float(macro.pc[t] / macro.pc[ANNEE_BASE])
    pr_ = v[v.LPRM.astype(str) == "1"].drop_duplicates("men").set_index("men")
    M["age_pr"] = pr_.age.reindex(M.index)
    M["generation_pr"] = pr_.generation.reindex(M.index)
    M["etat_pr"] = pr_.etat.reindex(M.index)
    M["npers"] = v.groupby("men").size().reindex(M.index)
    M["adultes"] = (v.age >= 18).groupby(v.men).sum().reindex(M.index)
    M["enfants"] = (v.age < 18).groupby(v.men).sum().reindex(M.index)
    M["origine"] = pr_.origine.reindex(M.index)
    return M


def deciles(x: pd.Series, w: pd.Series) -> pd.Series:
    o = x.sort_values().index
    c = w.reindex(o).cumsum() / w.sum()
    return pd.Series(np.minimum((c * 10).astype(int) + 1, 10), index=o).reindex(x.index)


# ==================================================================================================================
# 4. Simulation d'un monde
# ==================================================================================================================
PART_SALAIRES_PUBLICS = 0.248   # rémunérations des APU / D1 des ménages, comptes 2025 [F] (M8 `_preparer_salaire_public`)


class Monde:
    def __init__(self, nom: str, macro: pd.DataFrame, demo: "M32.Demographie", regle: str = "actuelle",
                 reforme: dict | None = None, debut: int = 9999, mesures: dict | None = None,
                 migrants: dict | None = None, pensions_cible: dict | None = None, ref_liquidation: dict | None = None):
        self.nom, self.macro, self.demo, self.regle = nom, macro, demo, regle
        self.pensions_cible = pensions_cible          # {année: masse des pensions visée (euros), monde du programme}
        self.ref_liquidation = ref_liquidation        # {id: année de liquidation dans la référence} (V7-PA-02)
        self.reforme, self.debut = reforme, debut
        self.mesures = mesures or {}
        self.migrants = migrants or {}


def liquidations_reference(res_ref: dict) -> dict:
    """{id: année de liquidation} dans la référence (dernier instantané où la personne figure) — V7-PA-02."""
    out = {}
    for t in sorted(res_ref["personnes"]):
        pers = res_ref["personnes"][t]
        if "annee_liquidation" in pers:
            x = pers[pers.annee_liquidation.notna() & (pers.annee_liquidation > 0)]
            out.update(dict(zip(x.id, x.annee_liquidation)))
    return out


def cible_pensions(res_ref: dict, macro_ref: pd.DataFrame, macro_prog: pd.DataFrame) -> dict:
    """Masse des pensions visée dans le monde du programme : masse de la microsimulation de référence + écart
    macroéconomique (ajustement des pensions de M9/M31 — âge légal avec transmission 0,6, coefficient marginal 0,55,
    revalorisations — et effet de l'indexation sur les prix). Sans cet alignement, les pensions individuelles (72 % du
    dernier salaire, sans décote ni durée d'assurance : lacune V3-02) surestiment l'effet d'un abaissement de l'âge."""
    out = {}
    for t, pers in res_ref["personnes"].items():
        if t not in macro_prog.index or t == ANNEE_BASE:
            continue
        m_ref = float((pers.pensions * pers.poids).sum())
        prix = float(macro_prog.fp_prestations_base[t] / macro_ref.fp_prestations_base[t])
        out[t] = m_ref * prix + float(macro_prog.fp_pensions_ajust[t] - macro_ref.fp_pensions_ajust[t]) * 1e6
    return out


def preparer_macro(tr: pd.DataFrame) -> pd.DataFrame:
    """Colonnes macroéconomiques utilisées par la microsimulation (trajectoire M23)."""
    m = tr.copy()
    if "population_active" not in m:
        m["population_active"] = m.emploi / (1 - m.chomage / 100)
    if "prestations_pensions" not in m:
        for c in ("pensions", "fp_pensions", "depenses_pensions"):
            if c in m:
                m["prestations_pensions"] = m[c]
                break
    return m


def simuler_monde(monde: Monde, etat0: dict, annees=ANNEES, journal=print, of_annees=None) -> dict:
    """Fait évoluer la population de 2024 à max(annees) et calcule chaque année les revenus des ménages."""
    etat = copy.deepcopy(etat0)
    P = etat["P"]
    rapports = etat.setdefault("rapports", None)
    if rapports is None:
        rapports = M32.rapports_menages_ordinaires(P, M32.Demographie.insee())
    etat["rapports"] = rapports
    decohab = M32.profil_decohabitation(P)
    union = M32.profil_union(P)
    macro = preparer_macro(monde.macro)
    # V7-PA-01 (audit V7) : la microsimulation ne distingue pas les agents publics ; l'alignement des salaires suit
    # l'indice de la masse salariale totale par salarié : (1 − s_p) × salaire marchand + s_p × salaire public (point
    # d'indice compris, mesures["point_indice"] = (hausse, début)). Le point d'indice n'est plus versé en transfert.
    if "salaire_public_idx" in macro:
        pi_h, pi_d = (monde.mesures or {}).get("point_indice", (0.0, 9999))
        pub = macro.salaire_public_idx * pd.Series([1.0 + (pi_h if a >= pi_d else 0.0) for a in macro.index], index=macro.index)
        macro["salaire_alignement"] = (1 - PART_SALAIRES_PUBLICS) * macro.salaire / float(macro.salaire[ANNEE_BASE]) + \
            PART_SALAIRES_PUBLICS * pub / float(pub[ANNEE_BASE])
    # le recensement compte les chômeurs DÉCLARÉS (taux de 11 % parmi les 15-74 ans), la macro le chômage BIT (7,4 %) :
    # le taux de l'échantillon suit le taux macroéconomique à écart constant (celui de l'année de base) : le concept du
    # recensement est gardé (cohérent avec les revenus attribués aux chômeurs par M4) et les variations sont celles de
    # la macro
    base_act = M33.base_activite(etat["P"])
    if CARRIERES:
        # V3-02 : carrières imputées (M35) ; τ calé sur la population de base (commun à tous les mondes)
        import m35_carrieres as M35
        res_carr = M35.initialiser(etat["P"], ANNEE_BASE)
        etat["tau"] = M35.calibrer_tau(etat["P"])
        etat["imputation_carrieres"] = {**res_carr, "tau": etat["tau"]}
    etat["ecart_chomage"] = base_act["u_total"] - float(macro.chomage[ANNEE_BASE]) / 100
    mats = M33.matrice_annuelle()
    res = {"menages": {}, "personnes": {}, "journal_demo": [], "journal_m33": [], "of_total": {}}
    of_annees = set(of_annees or annees) | {ANNEE_BASE}
    # année de base : niveau de vie statique (législation 2024, revenus 2024)
    t0 = time.time()
    of = openfisca(etat["P"], etat["F"], 1.0, None, f"{monde.nom}_{ANNEE_BASE}")
    res["menages"][ANNEE_BASE] = niveau_de_vie(etat["P"], etat["F"], of, {}, ANNEE_BASE, macro)
    res["personnes"][ANNEE_BASE] = _instantane(etat["P"])
    for t in annees:
        etat["indice_prix"] = float(macro.pc[t] / macro.pc[ANNEE_BASE])
        etat["nv_menage"] = res["menages"][max(res["menages"])].nv
        etat = M32.evoluer(etat, monde.demo, t - 1, rapports, decohab, monde.migrants, union=union)
        if CARRIERES and len(etat.get("meres_annee", [])):
            import m35_carrieres as M35
            M35.naissances(etat["P"], etat["meres_annee"])
        # nouveaux foyers (départs, immigrés) : variables fiscales nulles
        F = etat["F"]
        nouveaux = pd.Index(etat["P"].foyer[etat["P"].vivant].unique()).difference(F.index)
        if len(nouveaux):
            F = pd.concat([F, pd.DataFrame(0.0, index=nouveaux, columns=[c for c in F.columns if F[c].dtype != object])])
            etat["F"] = F
        etat["smic_mesure"] = (monde.mesures or {}).get("smic")
        etat = M33.annee(etat, t, macro, base_act, mats, monde.regle if t >= monde.debut else "actuelle")
        if monde.pensions_cible and t in monde.pensions_cible and t >= monde.debut:
            # cohérence micro-macro des pensions en écart à la référence (voir `cible_pensions`) : l'écart porte sur les
            # pensions liquidées depuis l'entrée en vigueur du programme (cohortes touchées par la règle d'âge) ; les
            # pensions plus anciennes ne sont pas modifiées (elles suivent déjà les prix du monde)
            # V7-PA-02 (audit V7) : (i) l'écart ne porte que sur les personnes dont la date de liquidation diffère de
            # celle de la référence (appariement par id ; à défaut d'appariement, sur tous les liquidants depuis le
            # début du programme) ; (ii) le facteur n'est pas cumulé : il s'applique chaque année à la pension non
            # alignée (pension / facteur de l'année précédente, colonne k_pens)
            Pp = etat["P"]
            Pp["k_pens"] = Pp["k_pens"].fillna(1.0) if "k_pens" in Pp else 1.0
            rec = Pp.vivant & (Pp.etat == "R") & (Pp.annee_liquidation >= monde.debut)
            if monde.ref_liquidation is not None:
                l_ref = Pp.id.map(monde.ref_liquidation)
                rec = rec & ~(l_ref == Pp.annee_liquidation)
            brut = Pp.pensions / Pp.k_pens
            m_rec = float((brut * Pp.poids)[rec].sum())
            m_old = float((Pp.pensions * Pp.poids)[Pp.vivant & ~rec].sum())
            if m_rec > 0:
                kp = float(np.clip((monde.pensions_cible[t] - m_old) / m_rec, 0.5, 1.5))
                Pp.loc[rec, "pensions"] = brut[rec] * kp
                Pp.loc[rec, "k_pens"] = kp
                etat.setdefault("alignement_pensions", {})[t] = kp
        cap = macro.revenus_patrimoine_menages + macro.ebe_menages if "revenus_patrimoine_menages" in macro else macro.pib_nominal
        k_cap = float(cap[t] / cap[ANNEE_BASE])
        etat["F"]["reste_of"] = etat["F"]["reste_base"] * k_cap
        for c in [c for c in etat["F"].columns if c.startswith("au_")]:
            etat["F"][c + "_t"] = etat["F"][c] * k_cap
        if t in of_annees:
            defl = float(macro.pc[t] / macro.pc[ANNEE_BASE])
            Fo = etat["F"].copy()
            for c in [c for c in Fo.columns if c.startswith("au_") and not c.endswith("_t")]:
                Fo[c] = Fo[c + "_t"]
            Fo["resid"] = Fo["resid"] * defl
            Fo["rfr_resid"] = Fo["rfr_resid"] * k_cap
            for c in [c for c in Fo.columns if c.startswith("dep_")] + ["f8tk"]:
                Fo[c] = Fo[c] * defl
            ref = monde.reforme if (monde.reforme and t >= monde.debut) else None
            Pt = pensions_programme(etat["P"], {k: v for k, v in monde.mesures.items()
                                                if not (monde.pensions_cible and k == "indexation_pensions")}, t, defl)
            of = openfisca(Pt, Fo, defl, ref, f"{monde.nom}_{t}")
            res["menages"][t] = niveau_de_vie(Pt, Fo, of, monde.mesures if t >= monde.debut else {}, t, macro)
            res["of_total"][t] = {"ir_net_M": float((of["ir"].ir_net * Fo.poids.reindex(of["ir"].index).fillna(0)).sum()) / 1e6,
                                  **{v: float((of["prest"][v] * res["menages"][t].poids).sum()) / 1e6 for v in PRESTATIONS}}
        res["personnes"][t] = _instantane(etat["P"])
        journal(f"[{monde.nom}] {t} : population {etat['journal'][-1]['population_ponderee'] / 1e6:.2f} M, "
                f"{time.time() - t0:.0f} s")
    res["journal_demo"] = etat["journal"]
    res["journal_m33"] = etat.get("journal_m33", [])
    res["ecart_chomage"] = etat.get("ecart_chomage")
    res["alignement_pensions"] = etat.get("alignement_pensions", {})
    res["imputation_carrieres"] = etat.get("imputation_carrieres")
    res["etat_final"] = {"P": etat["P"][["id", "men", "age", "sexe", "generation", "etat", "origine", "vivant", "poids"]]}
    return res


def pensions_programme(P: pd.DataFrame, mesures: dict, t: int, defl: float) -> pd.DataFrame:
    """Mesures de pension du programme appliquées aux pensions de l'année (sans modifier l'état) :
    indexation (points de revalorisation au-delà des prix pendant `duree` ans, cumulés) ; minimum vieillesse
    (hausse relative de l'ASPA, versée aux retraités dont la pension est inférieure au minimum)."""
    ip, mv = mesures.get("indexation_pensions"), mesures.get("minimum_vieillesse")
    if not ip and not mv:
        return P
    P = P.copy()
    if ip and t >= ip[2]:
        n = min(t - ip[2] + 1, ip[1])
        P["pensions"] = P.pensions * (1 + ip[0] / 100) ** n
    if mv and t >= mv[1]:
        aspa = M33.ASPA_2024 * defl
        bas = P.vivant & (P.etat == "R") & (P.pensions < aspa)
        P.loc[bas, "pensions"] = P.loc[bas, "pensions"] + mv[0] * aspa
    return P


def _instantane(P: pd.DataFrame) -> pd.DataFrame:
    c = ["id", "men", "age", "sexe", "generation", "etat", "origine", "poids", "salaires", "pensions", "LPRM", "GS"] + \
        [x for x in ("trim", "annee_liquidation", "decote_trim", "surcote_trim") if x in P.columns]
    return P.loc[P.vivant, c].copy()


# ==================================================================================================================
# 5. Boucle de consommation
# ==================================================================================================================
def correction_conso(ref: dict, var: dict, annees, pmc: str = "central", couverture: float = 1.0) -> dict:
    """Δ_t (M€ courants) = Σ_d ΔR_{d,t} (π_d / π̄ − 1), ΔR hors revenus du patrimoine, déciles de niveau de vie de
    chaque monde ; masses ramenées à la population totale (couverture des ménages ordinaires)."""
    import m14_heterogeneite as H14
    pi = H14.profil(pmc)
    out = {}
    for t in annees:
        if t not in ref["menages"] or t not in var["menages"]:
            continue
        R = []
        for mo in (ref, var):
            M = mo["menages"][t]
            rev = (M.revenu - M.patrimoine).clip(lower=0) * M.poids
            d = deciles(M.nv, M.poids * M.npers)
            R.append(rev.groupby(d).sum().reindex(range(1, 11)).fillna(0.0))
        dR = (R[1] - R[0]) / couverture
        pbar = float((pi * R[0].to_numpy()).sum() / R[0].sum())
        out[t] = float((dR.to_numpy() * (pi / pbar - 1)).sum()) / 1e6
    return out


# ==================================================================================================================
# 6. Indicateurs distributifs et générationnels
# ==================================================================================================================
def groupes_menages(M: pd.DataFrame) -> dict:
    age = pd.cut(M.age_pr, [0, 30, 45, 60, 75, 200], right=False,
                 labels=["moins de 30 ans", "30-44 ans", "45-59 ans", "60-74 ans", "75 ans et plus"]).astype(str)
    gen = pd.cut(M.generation_pr, [1900, 1945, 1955, 1965, 1975, 1985, 1995, 2010, 2100], right=False,
                 labels=["avant 1945", "1945-1954", "1955-1964", "1965-1974", "1975-1984", "1985-1994",
                         "1995-2009", "après 2010"]).astype(str)
    statut = M.etat_pr.map({"E": "en emploi", "U": "chômeur", "R": "retraité", "I": "inactif"}).fillna("inactif")
    fam = np.where(M.adultes <= 1, np.where(M.enfants == 0, "personne seule", "famille monoparentale"),
                   np.where(M.enfants == 0, "couple sans enfant", np.where(M.enfants <= 2, "couple, 1-2 enfants", "couple, 3 enfants ou plus")))
    return {"age": age, "generation": gen, "statut": statut, "famille": pd.Series(fam, index=M.index)}


def comparer(ref: dict, var: dict, t: int) -> dict:
    """Écarts de niveau de vie réel programme − référence en t, sur les ménages présents dans les deux mondes
    (même identifiant ; poids de la référence), par décile de niveau de vie de la référence en t et de 2024, par
    groupe ; gagnants et perdants (seuil ± 0,5 %)."""
    A, B = ref["menages"][t], var["menages"][t]
    com = A.index.intersection(B.index)
    a, b = A.loc[com], B.loc[com]
    w = a.poids * a.npers
    d_rel = (b.nv_reel - a.nv_reel) / a.nv_reel.replace(0, np.nan)
    out = {"couverture_appariement": float(a.poids.sum() / A.poids.sum())}
    dec_t = deciles(a.nv_reel, w)
    base = ref["menages"][ANNEE_BASE]
    dec_0 = deciles(base.nv, base.poids * base.npers).reindex(com)

    def agr(cle):
        r = {}
        for k, idx in a.groupby(cle).groups.items():
            ww = w[idx]
            if ww.sum() <= 0:
                continue
            r[str(k)] = {"pct": float(100 * ((b.nv_reel[idx] - a.nv_reel[idx]) * ww).sum() / (a.nv_reel[idx] * ww).sum()),
                         "euros_uc": float(np.average(b.nv_reel[idx] - a.nv_reel[idx], weights=ww)),
                         "gagnants": float(np.average(d_rel[idx].fillna(0) > 0.005, weights=ww)),
                         "perdants": float(np.average(d_rel[idx].fillna(0) < -0.005, weights=ww)),
                         "poids": float(ww.sum() / w.sum())}
        return r
    out["global"] = agr(pd.Series("ensemble", index=com))["ensemble"]
    out["decile_courant"] = agr(dec_t)
    out["decile_2024"] = agr(dec_0.fillna(0).astype(int))
    for k, s in groupes_menages(a).items():
        out[k] = agr(s)
    # inégalités (population de chaque monde)
    for nom, M in (("reference", A), ("programme", B)):
        ww = M.poids * M.npers
        med = _q(M.nv_reel, ww, 0.5)
        out[f"pauvrete_{nom}"] = float(np.average(M.nv_reel < 0.6 * _q(A.nv_reel, A.poids * A.npers, 0.5), weights=ww) * 100)
        out[f"gini_{nom}"] = _gini(M.nv_reel.to_numpy(), ww.to_numpy())
        out[f"mediane_{nom}"] = med
    return out


def _q(x, w, q):
    o = np.argsort(np.asarray(x))
    xs, ws = np.asarray(x)[o], np.asarray(w)[o]
    c = np.cumsum(ws) / ws.sum()
    return float(xs[min(np.searchsorted(c, q), len(xs) - 1)])


def _gini(x, w):
    o = np.argsort(x)
    x, w = x[o], w[o]
    cw = np.cumsum(w)
    cxw = np.cumsum(x * w)
    return float(1 - 2 * np.sum(w * (cxw - x * w / 2)) / (cw[-1] * cxw[-1]))


def trajectoires_generations(ref: dict, var: dict, annees) -> pd.DataFrame:
    """Niveau de vie réel moyen par génération de naissance des PERSONNES (et non par âge à l'horizon), chaque année,
    référence et programme, sur les personnes présentes dans les deux mondes (poids de la référence)."""
    lignes = []
    for t in [ANNEE_BASE, *annees]:
        if t not in ref["menages"] or t not in var["menages"]:
            continue
        for nom, mo in (("reference", ref), ("programme", var)):
            pers = mo["personnes"][t]
            nv = pers.men.map(mo["menages"][t].nv_reel)
            pers = pers.assign(nv=nv)
            lignes.append(pers.assign(monde=nom, annee=t))
    D = pd.concat(lignes)
    D["generation_cl"] = pd.cut(D.generation, [1900, 1945, 1955, 1965, 1975, 1985, 1995, 2005, 2015, 2100], right=False,
                                labels=["<1945", "1945-54", "1955-64", "1965-74", "1975-84", "1985-94", "1995-2004",
                                        "2005-14", "≥2015"]).astype(str)
    piv = D.pivot_table(index=["annee", "id"], columns="monde", values="nv", aggfunc="first")
    w = D[D.monde == "reference"].set_index(["annee", "id"]).poids
    g = D[D.monde == "reference"].set_index(["annee", "id"]).generation_cl
    piv = piv.join(w).join(g).dropna(subset=["reference", "programme"])
    out = piv.groupby(["generation_cl", piv.index.get_level_values(0)]).apply(
        lambda x: pd.Series({"nv_ref": np.average(x.reference, weights=x.poids), "nv_prog": np.average(x.programme, weights=x.poids),
                             "ecart_pct": 100 * ((x.programme - x.reference) * x.poids).sum() / (x.reference * x.poids).sum()}))
    return out
