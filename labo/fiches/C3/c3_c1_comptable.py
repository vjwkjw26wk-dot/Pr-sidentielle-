"""C3 — `labo/fiches/C/c1_comptable.py pC1 pC3` avec le correctif local de la clé du cache (c3_reference : pC1 et pC3
ont chacun leur référence calibrée ; sans lui, pC3 serait simulée avec les termes de calage de p13, voir
labo/propositions/C3_crochets.md, P1). Sorties : labo/fiches/C/resultats/c1_pC1_pC3.{md,csv}."""
import sys, runpy, pathlib
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "labo/fiches/C3"), str(R / "labo/fiches/C")]
import c3_reference  # noqa: F401,E402
sys.argv = ["c1_comptable.py", "pC1", "pC3"]
runpy.run_path(str(R / "labo/fiches/C/c1_comptable.py"), run_name="__main__")
