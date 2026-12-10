"""C3 — Référence pC1 / pC3 : M/PIB, solde extérieur, φ, saturation des parts importées par produit.
Usage : python3 labo/fiches/C3/c3_reference.py [--recalibrer]
--recalibrer : supprime le fichier de cache de la référence pC3 (la clé du cache de m8_reference ne contient pas le code
de m40_commerce : à faire après toute modification de m40, voir labo/propositions/C3_crochets.md)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
import m8_modele as M8
import m8_reference as RF

ICI = pathlib.Path(__file__).parent
RES = ICI / "resultats"
RACINE = pathlib.Path(__file__).resolve().parents[3]

# Clé du cache de la référence calibrée (m8_reference.compte_reference) : les interrupteurs de SPEC_DEFAUTS_V2 en sont
# exclus QUELLE QUE SOIT LEUR VALEUR ; « mecanismes », « interets_detenteurs » et « phi_borne_haute » (consolidation C)
# y figurent : p13, pC1, pC3 et pC5 partagent donc le même fichier de cache et la référence pC3 serait simulée avec les
# termes de calage de p13 (années observées 2023-2025 non reproduites). Correctif local à ce processus (aucun fichier
# partagé modifié) : ces trois clés entrent dans la clé du cache ; correctif proposé : labo/propositions/C3_crochets.md.
CLES_C = ("mecanismes", "interets_detenteurs", "phi_borne_haute")


class _DefautsHorsCle(dict):
    """Mêmes valeurs par défaut (SPEC.update(SPEC_DEFAUTS_V2) les rétablit toujours) ; seul le test d'appartenance
    (utilisé par la clé du cache) exclut les clés de la consolidation C lorsqu'elles QUITTENT leur valeur par défaut :
    la clé de p4-p13 (valeurs par défaut) est inchangée, celles de pC1-pC5 deviennent distinctes."""
    def __contains__(self, k):
        if k in CLES_C and dict.__contains__(self, k) and M8.SPEC.get(k, dict.__getitem__(self, k)) != dict.__getitem__(self, k):
            return False
        return dict.__contains__(self, k)


if not isinstance(M8.SPEC_DEFAUTS_V2, _DefautsHorsCle):
    M8.SPEC_DEFAUTS_V2 = _DefautsHorsCle(M8.SPEC_DEFAUTS_V2)


def cache_pC3(conf="pC3"):
    """Fichier de cache de la référence calibrée de `conf` : reproduit la clé de m8_reference.compte_reference après le
    prélude de m23.Environnement.charger (base 2022, horizon 2047, convention part_constante)."""
    import hashlib, json as _json
    import m7_equations as _E
    import m9_retraites as R9
    M8.configurer_v08()
    M8.SPEC.pop("dette_lambda", None)
    RF.OAT_LOT1_HISTORIQUE = RF.TAUX_COURT_OBSERVE = RF.POSTES_2026_PROLONGES = False
    R9.PART_REGIMES_POINTS = 0.0
    for _k, _v in R9.DEFAUTS_OPTIONS_P.items():
        setattr(R9, _k, _v)
    _E.PHILLIPS = _E.PHILLIPS_V12
    RF.TRAJECTOIRE_OAT = "gel"
    RF.VIEILLISSEMENT_REFERENCE = False
    G.CONFIGURATIONS[conf]()
    spec_cle = {k: v for k, v in M8.SPEC.items() if k not in M8.SPEC_DEFAUTS_V2}
    spec_txt = _json.dumps(spec_cle, sort_keys=True) + f"|sigma={_E.SIGMA_TRAVAIL}"
    if _E.PHILLIPS != _E.PHILLIPS_V12:
        spec_txt += f"|phillips={_E.PHILLIPS}"
    spec_txt += "|depense=part_constante"
    if RF.TRAJECTOIRE_OAT != "gel":
        spec_txt += f"|oat={RF.TRAJECTOIRE_OAT}|persistance={RF.PERSISTANCE_ECART_OAT}"
    if RF.VIEILLISSEMENT_REFERENCE:
        spec_txt += f"|vieillissement={RF.PART_EDUC_SANTE_CONSO_PUBLIQUE}"
    if RF.OAT_LOT1_HISTORIQUE:
        spec_txt += "|oat_historique"
    if RF.TAUX_COURT_OBSERVE:
        spec_txt += "|taux_court_observe"
    if RF.POSTES_2026_PROLONGES:
        spec_txt += "|postes_2026"
    if R9.PART_REGIMES_POINTS:
        spec_txt += f"|points={R9.PART_REGIMES_POINTS}"
    opts_p = {k: getattr(R9, k) for k in ("PRIX_OBSERVES_REFERENCE", "LIQUIDATION_AOD_INTEGRALE", "LISSAGE_GENERATION",
                                          "ANNEE_DEBUT_POINTS", "PHASE_25_ANS", "REGLES_AGIRC_ARRCO_COR")
              if getattr(R9, k, None) not in (False, None)}
    if opts_p:
        spec_txt += "|pensions_P=" + _json.dumps(opts_p, sort_keys=True)
    return RACINE / "outputs" / f"compte_reference_2022_2047_{hashlib.sha1(spec_txt.encode()).hexdigest()[:8]}.pkl"


def charger_pC3(recalibrer=False):
    """Charge l'environnement pC3 ; repère (et, si demandé, supprime d'abord) son fichier de cache."""
    f = cache_pC3()
    (RES / "cache_pC3.txt").write_text(f.name)
    if recalibrer and f.exists():
        f.unlink()
        RF._CACHE.clear()
    return G.Environnement.charger("pC3", "part_constante")


def saturation(env, traj):
    """Nombre de produits (concurrents) dont la part importée atteint 100 % dans au moins un emploi final intérieur ou
    dans les consommations intermédiaires, pour φ de chaque année."""
    mod = env.mod
    out = {}
    for t in traj.index:
        phi = float(traj.phi_imports[t]) if "phi_imports" in traj else np.nan
        phi_p = 1.0 + (phi - 1.0) * mod.concurrent
        sat, sat_phi = set(), set()
        for k in ("C", "G", "I", "S"):
            s0 = np.asarray(mod.part_imp[k])
            sh = s0 * phi_p
            ok = np.asarray(mod.struct[k]) > 0
            sat |= {mod.P[i] for i in np.where((sh >= 0.999) & ok)[0]}
            sat_phi |= {mod.P[i] for i in np.where((sh >= 0.999) & ok & (s0 < 0.999))[0]}   # saturés du fait de φ
        pim = mod.part_imp_ci * phi_p[:, None]
        sat_ci = {mod.P[i] for i in np.where((pim >= 0.999).any(axis=1))[0]}
        out[t] = {"phi": phi, "produits_satures_FD": len(sat), "dont_par_phi": len(sat_phi), "produits_satures_CI": len(sat_ci)}
    return pd.DataFrame(out).T


def tableau(env, code="R0"):
    r = G.simuler(env, G.regime_central(code, "centrale"))
    b = r["trajectoire"]
    d = pd.DataFrame({"M/PIB_vol": b.m / b.pib, "X/PIB_vol": b.x / b.pib, "solde_ext_%PIB": 100 * b.solde_exterieur / b.pib_nominal,
                      "solde_biens_services_%PIB": 100 * (b.solde_exterieur - b.revenus_primaires_nets) / b.pib_nominal,
                      "revenus_primaires_%PIB": 100 * b.revenus_primaires_nets / b.pib_nominal,
                      "croissance_X_%": 100 * np.log(b.x / b.x.shift(1)), "croissance_M_%": 100 * np.log(b.m / b.m.shift(1)),
                      "croissance_PIB_%": 100 * np.log(b.pib / b.pib.shift(1)), "Z_%PIB": 100 * b.supplement_demande_fermeture / b.pib})
    return b, d.join(saturation(env, b))


def main():
    recal = "--recalibrer" in sys.argv
    L = ["# C3 — Référence pC1 / pC3 (R0 et R2 centrale)", ""]
    envs = {"pC1": G.Environnement.charger("pC1", "part_constante"), "pC3": charger_pC3(recal)}
    ans = [2019, 2025, 2026, 2031, 2036, 2041, 2046]
    out = {}
    for c, env in envs.items():
        for code in ("R0", "R2"):
            b, d = tableau(env, code)
            out[(c, code)] = d
            L += [f"## {c}, {code}", "", d.loc[[a for a in ans if a in d.index]].round(3).to_markdown(), ""]
    L += ["## Termes de calage de la référence (somme des ajouts au taux de croissance, log)", ""]
    cal = {}
    for c, env in envs.items():
        k_ = env.R["exogenes"].calage
        for k in ("x", "m", "investissement", "c"):
            cal[(c, k)] = {"2023-2025": k_[k].loc[2023:2025].sum(), "2026-2031": k_[k].loc[2026:2031].sum(),
                           "2032-2047": k_[k].loc[2032:2047].sum()}
    L += [pd.DataFrame(cal).T.round(3).to_markdown(), ""]
    L += ["## Indicateurs de référence (c_commun.reference)", ""]
    for c in envs:
        L += [f"### {c}", "", reference(c).round(2).to_markdown(), ""]
    (RES / "c3_reference.md").write_text("\n".join(L))
    pd.concat(out).to_csv(RES / "c3_reference.csv")
    print("\n".join(L))


if __name__ == "__main__":
    main()
