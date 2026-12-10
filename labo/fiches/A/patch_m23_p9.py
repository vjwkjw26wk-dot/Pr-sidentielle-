"""Chantier A : ajoute la configuration p9 (= p8 + options d'absorption des chocs d'offre, M8.OPTIONS_A) à m23.
Écriture en une opération (fichier temporaire + os.replace)."""
import os, pathlib
F = pathlib.Path(__file__).resolve().parents[3] / "src" / "m23_regimes.py"
s = F.read_text()
assert '"p9"' not in s
old = '''                  "p8": lambda: (M8.configurer_phase4(marche_travail="ws", salaires="cible_conso"), setattr(E, "PHILLIPS", PHILLIPS_W4),
                                 setattr(RF, "TRAJECTOIRE_OAT", "lot1"), setattr(RF, "VIEILLISSEMENT_REFERENCE", True))}
'''
new = '''                  "p8": lambda: (M8.configurer_phase4(marche_travail="ws", salaires="cible_conso"), setattr(E, "PHILLIPS", PHILLIPS_W4),
                                 setattr(RF, "TRAJECTOIRE_OAT", "lot1"), setattr(RF, "VIEILLISSEMENT_REFERENCE", True)),
                  # p9 (lot 2, chantier A, L2-02) = p8 + absorption des chocs d'offre (M8.OPTIONS_A) : choc de productivité
                  # traité comme un choc d'efficience du travail (cohérent avec la demande de travail CES et le potentiel),
                  # cible de capital sur la production anticipée et consommation sur le revenu permanent (écart d'offre non
                  # réalisé, nul face à un choc de demande). Même référence calibrée que p8 (options hors clé du cache).
                  "p9": lambda: (M8.configurer_phase4(marche_travail="ws", salaires="cible_conso", **M8.OPTIONS_A),
                                 setattr(E, "PHILLIPS", PHILLIPS_W4), setattr(RF, "TRAJECTOIRE_OAT", "lot1"),
                                 setattr(RF, "VIEILLISSEMENT_REFERENCE", True))}
'''
assert s.count(old) == 1
s = s.replace(old, new)
old2 = '''if conf in ("p5", "p5_beta044", "p5x", "p5x_cap", "p5abs", "p6", "p7", "p8"):'''
assert s.count(old2) == 1
s = s.replace(old2, '''if conf in ("p5", "p5_beta044", "p5x", "p5x_cap", "p5abs", "p6", "p7", "p8", "p9"):''')
tmp = F.with_suffix(".py.tmp_A"); tmp.write_text(s); compile(s, str(F), "exec"); os.replace(tmp, F)
print("m23 : p9 ajoutée")
