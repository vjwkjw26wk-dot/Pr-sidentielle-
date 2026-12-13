"""M47 — Leviers de compétences du lot 3 (13 déc. 2026) : apprentissage, formation des demandeurs d'emploi,
reconversions, immigration de travail, mobilité entre métiers.

Chaque levier est traduit en exogènes de M8, en écart à la référence :
- coût public (consommation publique pour la formation, subvention pour l'apprentissage) ;
- chômage structurel (ex.ustar_ajout, crochet decalage_ustar de M45 ; configurations avec metiers_v1) ;
- productivité (ex.productivite, incréments de niveau) après le délai d'acquisition des qualifications ;
- population active (composante M30 « migrations »).
Les effets sont volontairement modestes : la littérature française trouve des effets nets faibles à moyens des politiques
de formation et d'apprentissage. Paramètres : valeur centrale et plage ; [D] donnée, [L] littérature transposée,
[H] hypothèse. Aucune source n'a été relue pour ce module : les ordres de grandeur sont à confirmer (registre L3-02).

Liens avec le reste du modèle : la baisse de u* passe par la courbe de salaires (WS) et la fermeture en écart ; la
productivité par le PIB potentiel et les salaires ; la population active par M30, M31 et l'emploi ; le coût par le solde
public. L'inadéquation (M45) n'est pas recalculée par levier : les reconversions et l'immigration ciblée la réduisent par
une règle explicite (part de l'indice résorbée), faute de flux par domaine pour les leviers.
"""
import numpy as np
import pandas as pd

PARAMS = {
    # apprentissage : contrats supplémentaires (milliers, stock annuel moyen)
    "app_cout_k€": (12.0, 8.0, 20.0, "H", "aide à l'embauche (6 k€ la 1re année) + prise en charge France compétences"),
    "app_effet_net": (0.25, 0.10, 0.40, "L", "emplois nets par contrat (effet d'aubaine de l'ordre de 60-90 %)"),
    "app_gain_qualif": (0.05, 0.02, 0.08, "L", "gain de productivité des diplômés par apprentissage, 2 ans après"),
    "app_part_diplomes": (0.6, 0.5, 0.7, "H", "part des contrats menant à une qualification"),
    "app_delai": (2, 2, 3, "D", "durée d'un CAP ou d'un BTS en apprentissage (ans)"),
    # formation des demandeurs d'emploi (milliers de stagiaires supplémentaires par an)
    "for_cout_k€": (9.0, 6.0, 12.0, "H", "coût pédagogique et rémunération par stagiaire"),
    "for_effet_retour": (0.05, 0.0, 0.10, "L", "hausse du taux de retour à l'emploi à 12 mois des formés"),
    "for_gain_salaire": (0.02, 0.0, 0.05, "L", "gain de productivité des formés reprenant un emploi"),
    "for_delai": (1, 1, 2, "H", "délai entre l'entrée en formation et l'effet (ans)"),
    # reconversions longues vers les métiers en tension (milliers par an)
    "rec_cout_k€": (25.0, 15.0, 35.0, "H", "projet de transition professionnelle, salaire maintenu compris"),
    "rec_reduction_I_par_100k": (0.10, 0.03, 0.20, "H", "part de l'indice d'inadéquation résorbée par 100 000 reconversions/an"),
    "rec_delai": (1, 1, 2, "H", "durée de la reconversion (ans)"),
    # immigration de travail (milliers d'entrées nettes supplémentaires par an)
    "imm_taux_activite": (0.75, 0.65, 0.85, "H", "part des entrants actifs"),
    "imm_taux_emploi": ({1: 0.45, 3: 0.60, 10: 0.68}, None, None, "L", "taux d'emploi par ancienneté de séjour (profil OCDE/Insee)"),
    "imm_sorties": (0.03, 0.01, 0.05, "H", "retours et départs annuels du stock"),
    "imm_ciblage_I": (0.05, 0.0, 0.10, "H", "part de l'indice résorbée par 100 000 entrées ciblées sur les métiers en tension"),
    "imm_productivite_rel": (0.85, 0.75, 1.0, "L", "productivité relative des entrants les premières années"),
    # mobilité entre métiers (variation de la vitesse de résorption de l'inadéquation)
    "mob_kappa": (0.035, 0.0125, 0.15, "E", "points de u* par point d'indice (M45, κ_eff)"),
}


def p(cle, niveau="central"):
    v = PARAMS[cle]
    return v[0] if niveau == "central" else (v[1] if niveau == "bas" else v[2])


def _emploi_rel(t, debut, montee=3):
    return min(1.0, (t - debut + 1) / montee) if t >= debut else 0.0


def appliquer(ex, mod, leviers: dict, debut: int = 2028, niveau: str = "central", I_ref: dict | None = None):
    """leviers : {"apprentissage": k, "formation": k, "reconversion": k, "immigration": k (entrées/an),
    "immigration_ciblee": bool}. Modifie ex en place ; renvoie le détail des canaux par année."""
    import m30_population_active as M30
    idx = ex.conso_publique.index
    pib0 = float(mod.macro.pib_cp[2025]) if 2025 in mod.macro.pib_cp.index else float(mod.macro.pib_cp.iloc[-1])
    g_part = float(mod.apu.loc[mod.B].p3)
    emploi0 = 30_000.0      # emploi total (milliers), ordre de grandeur 2023-2025 [D, Insee] : sert à convertir en niveau de productivité
    pa0 = float(ex.population_active[mod.B])
    I_ref = I_ref or {2027: 0.053, 2030: 0.028, 2036: 0.023, 2046: 0.016}
    Iref = pd.Series(I_ref).reindex(range(min(idx), max(idx) + 1)).interpolate().bfill().ffill()
    cout_g, cout_sub = pd.Series(0.0, index=idx), pd.Series(0.0, index=idx)   # M€ de 2025
    du, dprod_niv, dpa = pd.Series(0.0, index=idx), pd.Series(0.0, index=idx), pd.Series(0.0, index=idx)
    emp_imm, pop_imm = pd.Series(0.0, index=idx), pd.Series(0.0, index=idx)
    k = float(leviers.get("apprentissage", 0.0))
    if k:
        for t in idx:
            r = _emploi_rel(t, debut, 2)
            cout_sub[t] += r * k * p("app_cout_k€", niveau)
            du[t] -= 100 * r * k * p("app_effet_net", niveau) / pa0
            d = int(p("app_delai", niveau))
            ans_diplomes = max(0, t - debut - d + 1)
            dprod_niv[t] += min(ans_diplomes, 40) * k * p("app_part_diplomes", niveau) * p("app_gain_qualif", niveau) / emploi0
    k = float(leviers.get("formation", 0.0))
    if k:
        for t in idx:
            r = 1.0 if t >= debut else 0.0
            cout_g[t] += r * k * p("for_cout_k€", niveau)
            d = int(p("for_delai", niveau))
            if t >= debut + d:
                du[t] -= 100 * k * p("for_effet_retour", niveau) / pa0
                cohortes = min(t - debut - d + 1, 20)
                dprod_niv[t] += cohortes * k * p("for_effet_retour", niveau) * p("for_gain_salaire", niveau) / emploi0
    k = float(leviers.get("reconversion", 0.0))
    dI = pd.Series(0.0, index=idx)
    if k:
        for t in idx:
            cout_g[t] += (k * p("rec_cout_k€", niveau)) if t >= debut else 0.0
            if t >= debut + int(p("rec_delai", niveau)):
                dI[t] -= min(1.0, k / 100 * p("rec_reduction_I_par_100k", niveau)) * float(Iref[t])
    k = float(leviers.get("immigration", 0.0))
    if k:
        prof = p("imm_taux_emploi")
        te = lambda a: np.interp(a, sorted(prof), [prof[x] for x in sorted(prof)])  # noqa: E731
        for t in idx:
            if t < debut:
                continue
            stock_actif, emplois = 0.0, 0.0
            for c in range(debut, t + 1):
                survie = (1 - p("imm_sorties", niveau)) ** (t - c)
                stock_actif += k * survie * p("imm_taux_activite", niveau)
                emplois += k * survie * te(t - c + 1)
            dpa[t] = stock_actif
            emp_imm[t] = emplois
            pop_imm[t] = stock_actif / p("imm_taux_activite", niveau)
            # chômage des entrants au-delà du taux moyen : relève u* au prorata (part non employée des actifs entrants)
            du[t] += 100 * max(stock_actif - emplois, 0.0) / (pa0 + stock_actif) - 100 * 0.07 * stock_actif / (pa0 + stock_actif)
            dprod_niv[t] -= (1 - p("imm_productivite_rel", niveau)) * emplois / emploi0 * min(1.0, 5 / max(1, t - debut + 1))
            if leviers.get("immigration_ciblee"):
                dI[t] -= min(1.0, k / 100 * p("imm_ciblage_I", niveau)) * float(Iref[t])
    du = du + 100 * p("mob_kappa", niveau) * dI
    # exogènes de M8
    pts = cout_g / pib0 * 100
    ex.conso_publique = ex.conso_publique * (1 + pts / 100 * float(mod.macro.pib_cp[mod.B]) / g_part)
    if cout_sub.abs().sum():
        # subvention à l'embauche d'apprentis : dépense publique sans effet direct de demande (terme de calage
        # « depenses » de M8, en points de PIB, part constante du PIB de 2025) ; la baisse du coût du travail des
        # apprentis est représentée par l'effet net sur l'emploi (u*)
        cal = dict(getattr(ex, "calage", None) or {})
        d0 = cal.get("depenses")
        dep = {} if d0 is None else {int(k_): float(v_) for k_, v_ in dict(d0).items()}
        for t in idx:
            dep[int(t)] = float(dep.get(int(t), 0.0)) + float(cout_sub[t]) / pib0 * 100
        cal["depenses"] = pd.Series(dep) if isinstance(d0, pd.Series) else dep
        ex.calage = cal
    ua = getattr(ex, "ustar_ajout", None)
    ua = pd.Series(ua if ua is not None else {}, dtype=float)
    ex.ustar_ajout = {int(t): float(ua.get(t, 0.0)) + float(du[t]) for t in idx}
    pr = ex.productivite if ex.productivite is not None else pd.Series(0.0, index=idx)
    inc = dprod_niv.diff().fillna(dprod_niv)
    ex.productivite = pr.reindex(idx).fillna(0.0) + inc
    if dpa.abs().sum():
        M30.ajouter(ex, "migrations", dpa)
    return pd.DataFrame({"cout_conso_M€": cout_g, "cout_subvention_M€": cout_sub, "delta_ustar_pt": du,
                         "productivite_niveau": dprod_niv, "population_active_k": dpa, "delta_indice": dI,
                         "emplois_immigres_k": emp_imm, "population_immigree_k": pop_imm})


def cap_residents_initiaux(a, b, canaux, conv=None):
    """L6-05 (13 déc. 2026) : bénéfices de l'immigration de travail pour la population résidente initiale (M€ de 2025 par
    an). CAP de l'ensemble des résidents (M46 : revenu disponible réel de tous les ménages + services) moins :
    (1) le revenu disponible des entrants : salaire net (0,77 du coût salarial par tête [H]) × productivité relative ×
    emplois des entrants, plus un revenu de remplacement pour les entrants actifs sans emploi (0,3 du salaire net [H]) ;
    (2) la dilution des services publics individualisables entre plus d'habitants (volume inchangé, M43 au coût) :
    part des entrants dans la population × services individualisables.
    Variante « ensemble » : CAP de M46 inchangé (les entrants sont des résidents comme les autres)."""
    import m43_niveau_vie_elargi as M43
    import m46_evaluation as E46
    conv = conv or E46.CONVENTIONS
    pc0 = float(b.pc[conv["annee_prix"]])
    w_net = 0.77 * a.salaire / a.pc * pc0                             # k€ par tête (salaire de M8 en k€) : × milliers = M€
    emp, act = canaux.emplois_immigres_k.reindex(a.index).fillna(0.0), canaux.population_active_k.reindex(a.index).fillna(0.0)
    rev = w_net * p("imm_productivite_rel") * emp + 0.3 * w_net * (act - emp).clip(lower=0)
    pop0 = 68_000.0                                                     # milliers d'habitants (ordre de grandeur) [D]
    serv = M43.G_2023 * M43.PART_INDIV * 1.07 * canaux.population_immigree_k.reindex(a.index).fillna(0.0) / pop0
    return rev + serv
