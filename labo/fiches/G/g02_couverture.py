"""Phase G — couverture des 66 mesures annoncées (corpus m27), classification homogène (contrôle 1, 14 déc. 2026) :
  modelisee           : canal et paramètre publiés (ou montant du candidat) appliqués sans hypothèse de composition ;
  simplifiee          : mesure entière représentée, mais par un canal ou une composition supposés [H] ;
  partielle           : une partie de la mesure seulement est représentée (le reste est omis) ;
  non_modelisee       : aucun effet dans la lecture A (canal absent, montant non publié, variante hors paquet,
                        ou objectif global — sous-classe « objectif » traitée en lecture B).
Effet potentiel des absences quantifiables : g08_omissions.py."""
import sys, pathlib
RAC = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(RAC / "src"), str(RAC)]
import pandas as pd, m27_corpus as C
MOD = "L01 L02 L04 L06 L20 L22 L24 L26 L28 L29 L30 L31 L32 L34 L35 P04 P12 H03 H12".split()
SIMP = "L03 L05 L07 L08 L09 L10 L11 L13 L14 L15 L16 L23 L27 L33 P03 P05 P06 P07 P10 P11 P13 H08 H11".split()
PART = {"L21": "montant du candidat (8 Md€) retenu ; une revalorisation générale de 10 % coûterait bien davantage",
        "P08": "pilier de capitalisation obligatoire non représenté", "H05": "capitalisation collective non représentée ; tiers de départs précoces simplifié",
        "H06": "exonération des heures supplémentaires non chiffrée (seule la durée de 37 h est représentée)"}
NON = {"L12": "montant non publié", "L25": "coût dépendant du prix de marché", "L36": "objectif de mandat, variante hors paquet 2027",
       "L37": "pas de canal d'intermédiation financière", "L38": "régulation sans canal", "P09": "mesures non détaillées (15-20 Md€) — quantifié en sensibilité (g08)",
       "P14": "barèmes non publiés", "P15": "montant non publié (curseur sans valeur)", "P16": "pas de canal (et incompatibilité européenne)",
       "H04": "masse salariale non disponible — quantifiée en sensibilité (g08)", "H07": "montant non chiffré (curseur sans valeur)",
       "H09": "pas de canal des indemnités journalières", "H10": "barèmes non publiés", "H13": "économies non chiffrées", "H14": "hors horizon budgétaire chiffrable"}
OBJ = {"L39", "P01", "P02", "H01", "H02"}
t = C.table()
def cl(i):
    if i in MOD: return "modelisee", ""
    if i in SIMP: return "simplifiee", ""
    if i in PART: return "partielle", PART[i]
    if i in OBJ: return "non_modelisee", "objectif global (lecture B)"
    return "non_modelisee", NON[i]
t[["classe", "commentaire"]] = t.id.apply(lambda i: pd.Series(cl(i)))
assert len(t) == 66 and t.classe.notna().all()
t[["id", "candidat", "theme", "intitule", "montant_Md€", "quantifiable", "canal", "classe", "commentaire", "regle"]].to_csv(
    pathlib.Path(__file__).parent / "resultats/g02_couverture.csv", index=False)
print(pd.crosstab(t.candidat, t.classe, margins=True).to_string())
