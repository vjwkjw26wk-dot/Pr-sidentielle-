"""M48 — Durée légale du travail : population couverte dans la microsimulation (P0, 13 déc. 2026).

Éligibilité individuelle (personnes en emploi de la microsimulation M10, revenus 2024) :
- salarié (STAT = 10) à temps complet (TP = 1) ; les non-salariés et les temps partiels ne sont pas concernés ;
- hors forfait en jours : 15,1 % des salariés à temps complet du privé en 2024, dont 84,2 % de cadres [D, Dares 2025] :
  probabilité de forfait P(f | cadre) = 0,151 × 0,842 / s_c et P(f | non-cadre) = 0,151 × 0,158 / (1 − s_c), s_c = part
  des cadres (GS = 3) parmi les salariés à temps complet de la microsimulation [la fonction publique, sans forfait jours,
  n'est pas distinguée : approximation] ;
- hors salariés déjà durablement au-delà de 37 heures payées (contrats à 39 h avec heures supplémentaires
  structurelles) : part δ non observée dans les données (ni heures habituelles ni régime de décompte) ; δ est déduite
  de la couverture macroéconomique retenue C (part de l'emploi concernée) : δ = 1 − C / part éligible avant δ [H].
Une personne couverte voit sa durée passer de 35 à 37 heures payées : salaire +5,7 % (37/35 − 1) ; les autres : 0.
Le gain se mesure en masse salariale : la couverture « en salaires » ω = Σ salaires couverts / Σ salaires est
inférieure à la couverture en effectifs, les cadres au forfait ayant des salaires élevés."""
import glob
import numpy as np
import pandas as pd

PART_FORFAIT = 0.151          # salariés à temps complet du privé au forfait jours, 2024 [D, Dares]
PART_CADRES_FORFAIT = 0.842   # part des cadres parmi eux [D, Dares]
HAUSSE_37H = 37 / 35 - 1


def individus():
    import m10_couplage as C
    ind = pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(str(C.TMP / "prest_ind_*.pkl")))])
    return ind[ind.TACT.astype(str) == "11"].copy()


def couverture(C_cible: float = 0.5, ind=None) -> dict:
    """Probabilité de couverture individuelle et indicateurs agrégés pour une couverture en effectifs C_cible."""
    e = individus() if ind is None else ind
    w = e.poids.astype(float)
    tc = (e.STAT.astype(str) == "10") & (e.TP.astype(str) == "1")
    cad = e.GS.astype(str) == "3"
    s_c = float((w * (tc & cad)).sum() / (w * tc).sum())
    pf = np.where(cad, PART_FORFAIT * PART_CADRES_FORFAIT / s_c, PART_FORFAIT * (1 - PART_CADRES_FORFAIT) / (1 - s_c))
    p0 = tc.astype(float) * (1 - pf)
    part0 = float((w * p0).sum() / w.sum())
    delta = min(max(1 - C_cible / part0, 0.0), 1.0)
    p = p0 * (1 - delta)
    sal = e.salaires.clip(lower=0).astype(float)
    omega = float((w * p * sal).sum() / (w * sal).sum())
    return {"p": pd.Series(p, index=e.index), "men": e.men, "part_eligible_avant_delta": part0, "delta": delta,
            "couverture_effectifs": float((w * p).sum() / w.sum()), "couverture_salaires": omega,
            "part_cadres_temps_complet": s_c, "p_forfait_cadre": float(PART_FORFAIT * PART_CADRES_FORFAIT / s_c),
            "salaires_couverts_men": (p * sal).groupby(e.men).sum()}
