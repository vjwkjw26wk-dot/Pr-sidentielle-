"""Lot 4 (L4-01) — microsimulation statique du programme Philippe, conventions identiques à celles de Mélenchon et Le Pen
(simulateur/executer.construire : ménages de la microsimulation de base M10/OpenFisca, revenus 2024, déciles de niveau de
vie de la base, variation du revenu disponible par unité de consommation, comportements exclus).

Mesures de Philippe touchant directement le revenu disponible des ménages :
- H08 baisse de 30 % des effectifs du RSA : RSA retiré à 30 % des allocataires, réparti au prorata du RSA perçu
  (espérance par ménage ; même convention que la restriction des prestations de Le Pen P03, V7-T03) ; la reprise d'emploi
  d'un tiers des sortants (salaire, prime d'activité) est un effet de comportement, compté dans les effets indirects (M16).
Les autres mesures (âge de départ, 37 heures, emploi public, cotisations employeurs contre impôts de production,
investissement public) n'ont pas d'effet statique sur le revenu disponible : elles passent par les salaires, l'emploi
et les pensions (effets indirects, M16), comme les mesures équivalentes des deux autres programmes."""
import sys, pathlib, json
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import pandas as pd
import m10_couplage as C
from simulateur import executer as X
BAISSE = 0.30
base = C.evaluer("base", None)
rsa_micro = C.total_prestation(base, "rsa", 1 - BAISSE)
D = C.distribution(base, base, extra=C.extra_prestation("rsa", 1 - BAISSE))
out = {"distribution": D.reset_index().to_dict(orient="records"), "inegalites": D.attrs.get("inegalites"),
       "rsa_retire_microsimulation_M€": rsa_micro,
       "rsa_retire_macro_brut_M€": -BAISSE * X.RSA_MASSE_M,
       "convention": "prorata du RSA perçu, population et déciles de la base M10 (revenus 2024)"}
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
json.dump(out, open(OUT / "l404_philippe_statique.json", "w"), default=float, indent=1)
print("RSA retiré micro", round(rsa_micro), "M€ ; macro brut", -BAISSE * X.RSA_MASSE_M)
print(D[["variation_euros_par_uc", "variation_pct", "part_perdants"]].round(2).to_string())
print(D.attrs.get("inegalites"))
