"""Z1 (10 déc. 2026) : options de fermeture des variantes dans M8, désactivées par défaut. Écriture atomique."""
import pathlib, os
f = pathlib.Path(__file__).resolve().parents[3] / "src" / "m8_modele.py"
s = f.read_text()
a1 = '''    "conso_revenu": "courant",    # "permanent" : la cible de long terme de la consommation est le revenu réel courant
                                  #   + θ_C × écart d'offre non réalisé (révision du revenu permanent par les ménages non
                                  #   contraints) ; nul face à un choc de demande pur
}
'''
n1 = '''    "conso_revenu": "courant",    # "permanent" : la cible de long terme de la consommation est le revenu réel courant
                                  #   + θ_C × écart d'offre non réalisé (révision du revenu permanent par les ménages non
                                  #   contraints) ; nul face à un choc de demande pur
    # ---- chantier Z1 (10 déc. 2026, L2-03) : diagnostic de la fermeture résiduelle Z. Défaut = comportement antérieur.
    "fermeture_variantes": "z",   # "z" : Zdev intégral (ρ Σ [(u − u*) − (u − u*)_réf], convention p5-p13) ; "aucune" :
                                  #   Zdev = 0 (Z gelé à la référence : les variantes ne se ferment que par les canaux
                                  #   explicites) ; "bornee" : l'état intégral Zdev est borné (anti-emballement) à
                                  #   ± fermeture_borne % du PIB en volume de l'année précédente [H, expérimental]
    "fermeture_borne": None,      # borne de |Zdev| en % du PIB (option "bornee" ; Z1 : 0,5 et 1) [H]
}
'''
a2 = '''SPEC_DEFAUTS_V2 = {"marche_travail": "v12", "fermeture_comptable": False,
'''
n2 = '''SPEC_DEFAUTS_V2 = {"marche_travail": "v12", "fermeture_comptable": False,
                   # chantier Z1 : options de la fermeture des variantes (sans effet sur la référence calibrée)
                   "fermeture_variantes": "z", "fermeture_borne": None,
'''
a3 = '''                niv["Zdev"] = niv.get("Zdev", 0.0) + ex.fermeture_ecart * g1 * OKUN / 100
                Z_dem = float(ex.z_reference[t]) + niv["Zdev"] * (sum(self.va0) + sum(self.tx0))
'''
n3 = '''                niv["Zdev"] = niv.get("Zdev", 0.0) + ex.fermeture_ecart * g1 * OKUN / 100
                if SPEC["fermeture_variantes"] == "aucune":     # chantier Z1 : Z gelé à la référence
                    niv["Zdev"] = 0.0
                elif SPEC["fermeture_variantes"] == "bornee":   # chantier Z1 : état intégral borné (% du PIB de t − 1)
                    _bz = float(SPEC["fermeture_borne"]) / 100 * float(A["pib"].get(t - 1, m.pib[B])) / (sum(self.va0) + sum(self.tx0))
                    niv["Zdev"] = float(np.clip(niv["Zdev"], -_bz, _bz))
                Z_dem = float(ex.z_reference[t]) + niv["Zdev"] * (sum(self.va0) + sum(self.tx0))
'''
for a, n in ((a1, n1), (a2, n2), (a3, n3)):
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, n)
tmp = f.with_suffix(".py.z1tmp"); tmp.write_text(s); os.replace(tmp, f)
print("ok")
