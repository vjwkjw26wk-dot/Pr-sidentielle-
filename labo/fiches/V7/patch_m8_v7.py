"""Corrections V7 du modèle macroéconomique M8 (appliquées en une fois : toute modification de m8_modele.py invalide
le cache de la référence calibrée, qu'il faut recalculer pour p5, p5 historique et p4).

- V7-03 : D2 (impôts sur les produits) n'est plus proportionnel à la seule consommation : part liée à la consommation
  des ménages PART_D2_CONSO = 0,41 (TVA et accises sur la consommation ≈ 0,13 de C contre D2/C = 0,319 [H]) ; le reste
  suit le PIB nominal.
- V7-PA-04 : le décalage du chômage structurel Σ/β utilise la pente effective de l'équation de salaire au-dessus du
  chômage structurel (β × ASYM) — SPEC["ustar_asymetrie"] = True ; False redonne le comportement v3.0.
- V7-D06 : le point d'indice (niveaux["salaire_public"]) entre dans le déflateur de la production non marchande (PIB
  nominal) et dans les prix des produits non marchands.
Usage : python3 labo/fiches/V7/patch_m8_v7.py (idempotent)."""
import pathlib

P = pathlib.Path(__file__).resolve().parents[3] / "src" / "m8_modele.py"
s = P.read_text()
if "V7-03" in s:
    print("déjà appliqué")
    raise SystemExit

rep = [
    ('''        d2 = ab.d2rec * cons_nom * (1 + _niv(ex, "impots_produits", t))''',
     '''        # V7-03 (audit V7) : seule la part de D2 assise sur la consommation des ménages (TVA, accises) suit la
        # consommation ; le reste (TVA sur les APU et l'investissement des ménages, droits divers) suit le PIB nominal
        d2 = ab.d2rec * (PART_D2_CONSO * cons_nom + (1 - PART_D2_CONSO) * pib_nom) * (1 + _niv(ex, "impots_produits", t))'''),
    ('''        return self._deplacement_ws(ex, t) / self.beta_ws()''',
     '''        # V7-PA-04 (audit V7) : au-dessus du chômage structurel, l'équation de salaire réduit l'effet du chômage
        # (ASYM_SALAIRES) ; la pente effective est β × ASYM, cohérente avec la cible de la fermeture
        b_eff = self.beta_ws() * (_par(ex, "ASYM_SALAIRES") if SPEC.get("ustar_asymetrie", True) else 1.0)
        return self._deplacement_ws(ex, t) / b_eff'''),
    ('''                    pva_prod = np.array([pva[b] / H[b]["pva"][B] if b in pva else (loy if p_.startswith("CPA_L") else A["wpub"][t])''',
     '''                    wpub_t = A["wpub"][t] * (1 + _niv(ex, "salaire_public", t))      # V7-D06 : point d'indice compris
                    pva_prod = np.array([pva[b] / H[b]["pva"][B] if b in pva else (loy if p_.startswith("CPA_L") else wpub_t)'''),
    ('''                    defl_nm = s_l * A["pc"][t - 1] / A["pc"][B] + (1 - s_l) * A["wpub"][t]''',
     '''                    defl_nm = s_l * A["pc"][t - 1] / A["pc"][B] + (1 - s_l) * A["wpub"][t] * (1 + _niv(ex, "salaire_public", t))'''),
    ('''                    loy = A["pc"][t - 1] / A["pc"][B]''',
     '''                    # V7-PA-05 (variante) : loyers indexés sur les prix de l'année précédente (central) ou sur le salaire
                    # par tête de l'année précédente (SPEC["loyers"] = "salaires", loyers de marché)
                    loy = (A["w"][t - 1] / A["w"][B]) if SPEC.get("loyers", "prix_decale") == "salaires" else A["pc"][t - 1] / A["pc"][B]'''),
    ('''                    defl_nm = s_l * A["pc"][t - 1] / A["pc"][B] + ''',
     '''                    defl_nm = s_l * ((A["w"][t - 1] / A["w"][B]) if SPEC.get("loyers", "prix_decale") == "salaires" else A["pc"][t - 1] / A["pc"][B]) + '''),
    ('''ASYM_SALAIRES = 0.5 ''',
     '''PART_D2_CONSO = 0.41    # V7-03 : part de D2 assise sur la consommation des ménages (0,13 / 0,319) [H]
ASYM_SALAIRES = 0.5 '''),
]
for a, b in rep:
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
P.write_text(s)
print("appliqué")
