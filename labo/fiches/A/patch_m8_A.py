"""Chantier A (L2-02) : options d'absorption des chocs d'offre dans M8 (désactivées par défaut).
Écrit src/m8_modele.py en une seule opération (fichier temporaire + os.replace), avec assertions."""
import os, pathlib
F = pathlib.Path(__file__).resolve().parents[3] / "src" / "m8_modele.py"
s = F.read_text()
assert "choc_productivite" not in s, "patch déjà appliqué"
R = []

def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)

# 1. interrupteurs
rep('''                                  #   partir des dividendes (les profits induits des mesures, M14, passent par ce compte)
}
''', '''                                  #   partir des dividendes (les profits induits des mesures, M14, passent par ce compte)
    # ---- lot 2, chantier A (L2-02, déc. 2026) : absorption des chocs d'offre. Défauts = comportement antérieur à l'identique
    "choc_productivite": "brut",  # "efficience" : le choc `Exogenes.productivite` (π, productivité par tête) est un choc
                                  #   d'efficience du travail E (progrès technique au sens de Harrod), cohérent avec la
                                  #   demande de travail CES dont la tendance est déjà nette de l'effet du coût réel :
                                  #   cible d'emploi et terme de court terme × (1 − σ) (le coût réel, qui suit la
                                  #   productivité, porte le reste : à long terme Δln N = Δln q − π) ; potentiel : E × e^π
                                  #   dans la CES marchande (au lieu de + π sur le log du PIB total). "brut" : π retiré de
                                  #   l'emploi à production et coût réel donnés, + π sur le potentiel (v0.7) — à long terme
                                  #   la productivité par tête monte de π/(1 − σ) (fiche labo/fiches/A/RAPPORT.md)
    "investissement_cible": "effective",  # "anticipee" : la production de la cible de long terme de l'investissement des
                                  #   branches est la production effective + θ_K × écart d'offre non réalisé (voir
                                  #   Modele._ecart_offre) ; nul face à un choc de demande pur
    "conso_revenu": "courant",    # "permanent" : la cible de long terme de la consommation est le revenu réel courant
                                  #   + θ_C × écart d'offre non réalisé (révision du revenu permanent par les ménages non
                                  #   contraints) ; nul face à un choc de demande pur
}
''')
rep('''SPEC_DEFAUTS_V2 = {"marche_travail": "v12"}
''', '''SPEC_DEFAUTS_V2 = {"marche_travail": "v12",
                   # chantier A (L2-02) : sans effet sur la référence calibrée (nuls sans choc d'offre en écart à la
                   # référence du même régime) ; hors clé du cache de la référence, comme marche_travail
                   "choc_productivite": "brut", "investissement_cible": "effective", "conso_revenu": "courant"}
# chantier A (L2-02) : options de la configuration p9 (m23) = p8 + corrections de l'absorption des chocs d'offre
OPTIONS_A = {"choc_productivite": "efficience", "investissement_cible": "anticipee", "conso_revenu": "permanent"}
''')
# 2. paramètres
rep('''PART_K_ANTICIPATION = 1.0  #''', '''THETA_K_ANTICIPATION = 1.0  # chantier A : part de l'écart d'offre non réalisé intégrée à la production de la cible de capital
#                           (1 = la cible de long terme porte sur la production de long terme, le potentiel) [H] ; 0,5 en sensibilité
THETA_C_PERMANENT = 0.65    # chantier A : part des ménages qui révisent leur revenu permanent = 1 − part des ménages contraints
#                           (« main-à-la-bouche ») ; 0,25-0,35 dans les modèles estimés de la zone euro (Coenen et Straub 2005 ;
#                           Ratto, Roeger et in 't Veld 2009, QUEST III) et 0,2-0,35 de ménages contraints en Europe (Kaplan,
#                           Violante et Weidner 2014) [L] ; plage 0,5-0,8
TOL_OFFRE = 1e-12           # chantier A : en deçà, la composante d'offre exogène est nulle (bruit d'arrondi)
PART_K_ANTICIPATION = 1.0  #''')
# 3. potentiel CES : choc d'efficience
rep('''    def ln_potentiel_ces(self, t, k_agg, n_star, q_nm, n_nm):''', '''    def ln_potentiel_ces(self, t, k_agg, n_star, q_nm, n_nm, choc_e=0.0):''')
rep('''        eff = np.exp(c["gE"] * (t - B))
''', '''        eff = np.exp(c["gE"] * (t - B) + choc_e)       # chantier A : choc_e = choc d'efficience cumulé (option « efficience »)
''')
# 4. méthode : composante d'offre exogène et écart d'offre non réalisé
rep('''    def _deplacement_ws(self, ex, t) -> float:''', '''    def _offre_exogene(self, ex, a, cum_prod, u_star, n_nm) -> float:
        """Chantier A (L2-02) : composante d'offre EXOGÈNE de l'écart du PIB potentiel de long terme (capital ajusté) à la
        référence du même régime, année a (log) : productivité (choc d'efficience π sur la VA marchande, part s_m ; π sur
        le total en convention « brut ») + emploi structurel marchand (population active `pa_base` → actuelle, chômage
        structurel de référence → endogène), pondéré par s_m. Exclut le capital et le volume non marchand (endogènes à
        la demande). Nulle dans la trajectoire de référence."""
        s_m = sum(self.va_br0[b] for b in self.BR) / sum(self.va_br0.values())
        d_prod = s_m * cum_prod if SPEC["choc_productivite"] == "efficience" else cum_prod
        pa = float(ex.population_active[a])
        base = getattr(ex, "pa_base", None)
        pa0 = float(base[a]) if base is not None and a in base.index else pa
        us = u_star(a)
        us0 = float(ex.ustar_reference[a]) if ex.ustar_reference and a in ex.ustar_reference else us
        ns, ns0 = pa * (1 - us / 100), pa0 * (1 - us0 / 100)
        d_lab = float(np.log(max(ns - n_nm, 1.0) / max(ns0 - n_nm, 1.0)))
        return float(d_prod + s_m * d_lab)

    def _ecart_offre(self, ex, t, cum_prod, u_star, hist_vol):
        """Chantier A (L2-02) : écart d'offre non encore réalisé par la demande, connu au début de l'année t (données de
        t − 1). Écart de production en écart à la référence du même régime, mesuré par le marché du travail (loi d'Okun,
        mêmes grandeurs que la fermeture Z) : −OKUN × [(u − u*) − (u − u*)_réf] ; seule la part de même signe que la
        composante d'offre exogène s, et bornée par elle, est retenue :
            ĝ = clip(OKUN/100 × [(u − u*) − (u − u*)_réf], [min(0, s), max(0, s)]).
        Choc de demande pur (s = 0) : ĝ = 0 (l'investissement et la consommation suivent la production et le revenu
        effectifs, comme en p8). Choc d'offre favorable : ĝ > 0 tant que le chômage reste au-dessus de celui de la
        référence. Renvoie (ĝ, s)."""
        a = t - 1
        if ex.u_reference is None or ex.ustar_reference is None or a <= self.B or a not in ex.u_reference or a not in hist_vol:
            return 0.0, 0.0
        s_ = self._offre_exogene(ex, a, cum_prod, u_star, hist_vol[a]["n_nm"])
        if abs(s_) <= TOL_OFFRE:
            return 0.0, 0.0
        g1 = (hist_vol[a]["u"] - u_star(a)) - (float(ex.u_reference[a]) - float(ex.ustar_reference[a]))
        return float(np.clip(OKUN / 100 * g1, min(0.0, s_), max(0.0, s_))), s_

    def _deplacement_ws(self, ex, t) -> float:''')
# 5. calcul de l'écart d'offre au début de l'année (après le calcul de Z)
rep('''            self._Z_hist[t] = Z_dem
''', '''            self._Z_hist[t] = Z_dem
            # chantier A (L2-02) : écart d'offre non réalisé (données de t − 1), pour l'investissement et la consommation
            g_inv = g_con = 0.0
            if SPEC["investissement_cible"] == "anticipee" or SPEC["conso_revenu"] == "permanent":
                gs_A, s_A = self._ecart_offre(ex, t, cum_prod, u_star, hist_vol)
                if SPEC["investissement_cible"] == "anticipee":
                    g_inv = _par(ex, "THETA_K_ANTICIPATION") * gs_A
                if SPEC["conso_revenu"] == "permanent":
                    g_con = _par(ex, "THETA_C_PERMANENT") * gs_A
''')
# 6. demande de travail : choc d'efficience
rep('''                    g_b = self.g_prod[b] + (0.0 if ex.productivite is None else float(ex.productivite.get(t, 0.0)))
''', '''                    g_b = self.g_prod[b] + (0.0 if ex.productivite is None else float(ex.productivite.get(t, 0.0)))
                    # chantier A : choc d'efficience du travail → (1 − σ) à coût réel donné (le coût réel porte σ)
                    f_e = (1 - E.SIGMA_TRAVAIL) if SPEC["choc_productivite"] == "efficience" else 1.0
''')
rep('''+ self.g_prod[b] * (t - 1 - B) + cum_prod + cible_k))''', '''+ self.g_prod[b] * (t - 1 - B) + f_e * cum_prod + cible_k))''')
rep('''                          - (g_b - self.g_prod[b]) + _cal(ex, "emploi", t) * _part_calage_emploi(ex, b, t))''',
    '''                          - f_e * (g_b - self.g_prod[b]) + _cal(ex, "emploi", t) * _part_calage_emploi(ex, b, t))''')
# 7. investissement : production anticipée dans la cible de long terme
rep('''                          + ri["li_1"] * np.log(hb["i"][t - 1] / m_cu1) + ri["lk_1"] * np.log(hb["k"][t - 1]) + ri["lq_1"] * lq1
''', '''                          + ri["li_1"] * np.log(hb["i"][t - 1] / m_cu1) + ri["lk_1"] * np.log(hb["k"][t - 1])
                          + ri["lq_1"] * ((lq1 + g_inv) if g_inv else lq1)      # chantier A : production anticipée
''')
# 8. consommation : revenu permanent
rep('''ecm("c", rc["ecart_1"] * (np.log(A["C"][t - 1]) - np.log(rdbr1)))''',
    '''ecm("c", rc["ecart_1"] * (np.log(A["C"][t - 1]) - np.log(rdbr1) - g_con))''')
# 9. potentiel
rep('''            if SPEC["potentiel"] == "ces_marchand":
                base_f = self.ln_potentiel_ces(t, k_agg, n_star, q_nm, n_nm) + cum_prod
            else:
                base_f = ALPHA_K * np.log(k_agg) + (1 - ALPHA_K) * np.log(n_star) + cum_prod
''', '''            if SPEC["potentiel"] == "ces_marchand":
                if SPEC["choc_productivite"] == "efficience":   # chantier A : efficience du travail marchand
                    base_f = self.ln_potentiel_ces(t, k_agg, n_star, q_nm, n_nm, choc_e=cum_prod)
                else:
                    base_f = self.ln_potentiel_ces(t, k_agg, n_star, q_nm, n_nm) + cum_prod
            else:
                base_f = ALPHA_K * np.log(k_agg) + (1 - ALPHA_K) * np.log(n_star) + (
                    (1 - ALPHA_K) * cum_prod if SPEC["choc_productivite"] == "efficience" else cum_prod)
''')
# 10. restitution (colonnes ajoutées seulement si une option d'anticipation est active)
rep('''                            salaire=w, pc=pc, pva_m=pva_m, px=px, rdb=rdb, phi=phi, **fp))
''', '''                            salaire=w, pc=pc, pva_m=pva_m, px=px, rdb=rdb, phi=phi, **fp,
                            **({"ecart_offre": 100 * gs_A, "offre_exogene": 100 * s_A}
                               if (SPEC["investissement_cible"] == "anticipee" or SPEC["conso_revenu"] == "permanent") else {})))
''')
tmp = F.with_suffix(".py.tmp_A")
tmp.write_text(s)
compile(s, str(F), "exec")
os.replace(tmp, F)
print("m8 modifié")
