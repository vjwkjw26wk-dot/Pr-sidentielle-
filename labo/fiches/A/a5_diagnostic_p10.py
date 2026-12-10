"""Chantier A, suite (10 déc. soir) — pourquoi le choc de productivité laisse du chômage après 19 ans (p10, R2 centrale).
Décompose la demande (C, I, X, M, G) et la boucle prix-salaires-compétitivité."""
import commun as K, m23_regimes as G
K.regime = lambda: G.regime_central("R2", "centrale")
def niveau(mod, ex):
    import pandas as pd
    ex.productivite = pd.Series({t: (0.01 if t == 2027 else 0.0) for t in range(2023, 2048)})
a = K.variante("p10", niveau, "prod_niveau")
b = K.reference("p10")["trajectoire"]
e = K.ecarts(a, b)
cols = [c for c in ["annee","pib","pib_potentiel","c","fbcf","x","m","emploi","emploi_structurel","chomage","salaire","pc","px","rdb","taux_marge","ecart_production","dette_pib","taux_epargne"] if c in e.columns]
print(e[cols].round(2).to_string(index=False))
print([c for c in a.columns if "u_star" in c or "ustar" in c or "structurel" in c or "nairu" in c][:10])
