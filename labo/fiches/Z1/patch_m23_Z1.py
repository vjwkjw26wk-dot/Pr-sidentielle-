"""Z1 (10 déc. 2026) : configurations expérimentales pZ* (p13 + options de fermeture des variantes). Écriture atomique."""
import pathlib, os
f = pathlib.Path(__file__).resolve().parents[3] / "src" / "m23_regimes.py"
s = f.read_text()
a1 = '''                                  setattr(R9, "REGLES_AGIRC_ARRCO_COR", "observe"))}
'''
n1 = '''                                  setattr(R9, "REGLES_AGIRC_ARRCO_COR", "observe")),
                  # chantier Z1 (10 déc. 2026, L2-03) : configurations EXPÉRIMENTALES de diagnostic de la fermeture des
                  # variantes, même référence calibrée que p13 (options hors clé du cache). pZ0 : Zdev = 0 (Z gelé à la
                  # référence) ; pZb05 / pZb1 : |Zdev| ≤ 0,5 / 1 % du PIB ; pZr05 : ρ divisé par 2 (voir charger) [H]
                  "pZ0": lambda: (CONFIGURATIONS["p13"](), M8.SPEC.update({"fermeture_variantes": "aucune"})),
                  "pZb05": lambda: (CONFIGURATIONS["p13"](), M8.SPEC.update({"fermeture_variantes": "bornee", "fermeture_borne": 0.5})),
                  "pZb1": lambda: (CONFIGURATIONS["p13"](), M8.SPEC.update({"fermeture_variantes": "bornee", "fermeture_borne": 1.0})),
                  "pZr05": lambda: CONFIGURATIONS["p13"]()}
'''
a2 = '''        if conf in ("p5", "p5_beta044", "p5x", "p5x_cap", "p5abs", "p6", "p7", "p8", "p9", "p10", "p11", "p12", "p13"):
'''
n2 = '''        if conf in ("p5", "p5_beta044", "p5x", "p5x_cap", "p5abs", "p6", "p7", "p8", "p9", "p10", "p11", "p12", "p13",
                    "pZ0", "pZb05", "pZb1", "pZr05"):
'''
a3 = '''            env.R["exogenes"].fermeture_ecart = RHO_V2
'''
n3 = '''            env.R["exogenes"].fermeture_ecart = RHO_V2 * (0.5 if conf == "pZr05" else 1.0)   # Z1 : pZr05 = ρ / 2
'''
for a, n in ((a1, n1), (a2, n2), (a3, n3)):
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, n)
tmp = f.with_suffix(".py.z1tmp"); tmp.write_text(s); os.replace(tmp, f)
print("ok")
