"""Chantier Z1 — missions 1 et 3 : programmes et chocs simples sous les scénarios de fermeture (p13 inchangé) :
p13 (Z intégral), pZ0 (Zdev = 0), pZb05 / pZb1 (|Zdev| ≤ 0,5 / 1 % du PIB), pZr05 (ρ / 2). R2 centrale, effort de la
référence imposé. Sortie : resultats/z1_scenarios.csv (toutes les années 2027-2046)."""
import time
import pandas as pd
import z1_commun as Z

CONFS = ("p13", "pZ0", "pZb05", "pZb1", "pZr05")

if __name__ == "__main__":
    t0 = time.time()
    progs = Z.programmes()
    rows = []
    for conf in CONFS:
        r, _ = Z.executer(conf, progs)
        rows += r
        pd.DataFrame(rows).to_csv(Z.OUT / "z1_scenarios.csv", index=False)
        print(f"[{time.time() - t0:5.0f} s] {conf}", flush=True)
