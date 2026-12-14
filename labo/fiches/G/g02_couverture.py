"""Phase G — couverture des mesures annoncées (corpus m27) par les traductions du modèle."""
import sys, pathlib
RAC = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(RAC / "src"), str(RAC)]
import pandas as pd, m27_corpus as C
t = C.table()
def statut(r):
    if r.canal:
        return "traduite" if r.quantifiable == "oui" else "traduite_simplifiee"
    if r.quantifiable == "non":
        return "objectif_ou_regime" if (r.regime or (r["montant_Md€"] or 0) >= 100 or "déficit" in r.intitule or "Règle d'or" in r.intitule) else "non_modelisee"
    return "non_modelisee"
t["statut"] = t.apply(statut, axis=1)
t[["id", "candidat", "theme", "intitule", "montant_Md€", "quantifiable", "canal", "statut", "regle"]].to_csv(
    pathlib.Path(__file__).parent / "resultats/g02_couverture.csv", index=False)
print(pd.crosstab(t.candidat, t.statut, margins=True))
for s in ("non_modelisee",):
    print(t[t.statut == s][["id", "intitule", "montant_Md€"]].to_string(index=False))
