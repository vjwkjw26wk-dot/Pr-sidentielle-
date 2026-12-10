"""A1 — Diagnostic de la transmission d'un choc de productivité (p8, regime_lot1 R2, effort figé)."""
import sys
from commun import *
from v402_sensibilites import prod
from l203_trace_productivite import niveau

conf = sys.argv[1] if len(sys.argv) > 1 else "p8"
b = reference(conf)["trajectoire"]
for nom, f in (("croissance", prod(0.001)), ("niveau", niveau(0.01))):
    a = variante(conf, f, nom)
    d = ecarts(a, b)
    d.to_csv(OUT / f"a1_{nom}_{conf}.csv")
    pd.set_option("display.width", 250)
    print(nom); print(d.round(2).to_string())
