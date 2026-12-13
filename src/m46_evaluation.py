"""M46 — Évaluation des mesures et des combinaisons (lot 6, 13 déc. 2026).

Pour une variante a et sa référence b (trajectoires de M8, même régime budgétaire) :
- coût budgétaire net : valeur actuelle de la dégradation du solde PRIMAIRE des APU (effets de retour macroéconomiques
  compris : recettes induites, allocations chômage, etc.), en M€ de 2025 ; les intérêts sont exclus par défaut (ils
  rémunèrent le financement, pas la mesure ; variante « interets » incluse) ;
- bénéfices sociaux (consentement à payer, CAP) : valeur actuelle de la variation du revenu disponible réel des ménages
  (direct et indirect) plus la variation des services publics individualisables évalués à leur coût (convention Insee du
  niveau de vie élargi, M43) ; les gains de PIB ne sont pas des bénéfices en soi : ils n'entrent que par les revenus des
  ménages et le solde public (ni double compte, ni confusion entre économies budgétaires, PIB et bien-être) ;
- MVPF = CAP / coût net (Hendren et Sprung-Keyser 2020) ; coût net ≤ 0 et CAP > 0 : MVPF infini (la mesure se finance
  elle-même) ; coût net ≤ 0 et CAP < 0 : mesure de recettes, on publie le coût en bien-être par euro de recette
  (−CAP / recette nette, « MVPF d'une recette ») ;
- horizons : court (2030), moyen (2036), long (2046) pour les effets ; les valeurs actuelles sont calculées de 2028 à
  l'horizon, sans valeur terminale ;
- actualisation : taux réel de 3,2 % au central (France Stratégie 2021, taux sans risque 1,2 % + prime de risque
  systémique 2 % ; à confirmer par NOTE_MVPF), variantes 2 % et 4,5 % (Quinet 2013) [L].
Effets par décile : microsimulation statique (direct) + distribution dynamique M16 (indirect) + services publics (M43),
en € par unité de consommation, additifs entre mesures.
"""
import numpy as np
import pandas as pd

CONVENTIONS = {"taux": 0.032, "taux_variantes": (0.02, 0.045), "debut": 2028, "horizons": (2030, 2036, 2046),
               "fin": 2046, "annee_prix": 2025, "interets": False, "services": "au_cout"}


def _reel(x, b, conv):
    """Série en M€ courants convertie en M€ de l'année de prix, déflatée par les prix à la consommation de la RÉFÉRENCE
    (même déflateur pour toutes les variantes : la variation de prix d'une mesure n'est pas un gain)."""
    return x * float(b.pc[conv["annee_prix"]]) / b.pc


def valeur_actuelle(s: pd.Series, taux: float, debut: int, fin: int) -> float:
    return float(sum(float(s[t]) / (1 + taux) ** (t - debut) for t in range(debut, fin + 1) if t in s.index))


def flux(a: pd.DataFrame, b: pd.DataFrame, conv=CONVENTIONS, services=None) -> pd.DataFrame:
    """Flux annuels (M€ de 2025) : coût net (positif = dégradation du solde), revenus des ménages, services publics."""
    sp_a = a.solde + (0.0 if conv["interets"] else a.interets)
    sp_b = b.solde + (0.0 if conv["interets"] else b.interets)
    cout = -_reel(sp_a - sp_b, b, conv)
    # revenu disponible réel des ménages : chaque trajectoire déflatée par SES prix (la hausse des prix est une perte)
    rdb = (a.rdb / a.pc - b.rdb / b.pc) * float(b.pc[conv["annee_prix"]])
    sv = services if services is not None else pd.Series(0.0, index=a.index)
    return pd.DataFrame({"cout_net": cout, "revenus_menages": rdb, "services_publics": sv.reindex(a.index).fillna(0.0)})


def services_publics(a, b, conv=CONVENTIONS):
    """Variation des services publics individualisables à leur coût (M€ de 2025) : M43 (volume de consommation publique,
    M€ de 2023) × part individualisable × prix 2023→2025 [A : déflateur de 1,07]."""
    import m43_niveau_vie_elargi as M43
    return pd.Series({t: M43.variation_volume(a, b, t) * M43.PART_INDIV * 1.07 for t in a.index if t >= 2023})


def mvpf(cap: float, cout: float) -> dict:
    if cout > 1e-6:
        return {"mvpf": cap / cout, "type": "dépense nette"}
    if cap >= 0:
        return {"mvpf": np.inf, "type": "autofinancée (coût net ≤ 0, CAP ≥ 0)"}
    return {"mvpf": -cap / max(-cout, 1e-6), "type": "recette nette : coût en bien-être par euro levé"}


def evaluer(a, b, conv=CONVENTIONS, deciles=None) -> dict:
    """Indicateurs d'une variante a contre la référence b. deciles : DataFrame (décile × année) des € par UC."""
    sv = services_publics(a, b, conv)
    F = flux(a, b, conv, sv)
    out = {}
    for taux_nom, taux in [("central", conv["taux"])] + [(f"{x:.3f}", x) for x in conv["taux_variantes"]]:
        for h in conv["horizons"]:
            c = valeur_actuelle(F.cout_net, taux, conv["debut"], h)
            r = valeur_actuelle(F.revenus_menages, taux, conv["debut"], h)
            s = valeur_actuelle(F.services_publics, taux, conv["debut"], h)
            m = mvpf(r + s, c)
            out[(taux_nom, h)] = {"cout_net_VA_M€": c, "cap_revenus_VA_M€": r, "cap_services_VA_M€": s,
                                  "cap_VA_M€": r + s, "mvpf": m["mvpf"], "mvpf_type": m["type"]}
    eff = {}
    for h in conv["horizons"]:
        eff[h] = {"PIB_%": 100 * np.log(a.pib[h] / b.pib[h]), "emploi_k": float(a.emploi[h] - b.emploi[h]),
                  "chomage_pt": float(a.chomage[h] - b.chomage[h]),
                  "salaire_reel_%": 100 * np.log(a.salaire[h] / a.pc[h] / (b.salaire[h] / b.pc[h])),
                  "productivite_%": 100 * np.log(a.pib[h] / a.emploi[h] / (b.pib[h] / b.emploi[h])),
                  "rdb_reel_%": 100 * np.log(a.rdb[h] / a.pc[h] / (b.rdb[h] / b.pc[h])),
                  "dette_pt": float(a.dette_pib[h] - b.dette_pib[h]),
                  "solde_primaire_pt": float(100 * ((a.solde[h] + a.interets[h]) / a.pib_nominal[h]
                                                    - (b.solde[h] + b.interets[h]) / b.pib_nominal[h])),
                  "cout_net_annuel_M€": float(F.cout_net[h]),
                  "services_M€": float(F.services_publics[h])}
    return {"va": out, "effets": eff, "flux": F}


# ------------------------------------------------------------------------------------------- frontières de Pareto
def non_domines(Y: np.ndarray, bloc: int = 200_000) -> np.ndarray:
    """Indices des points non dominés (tous les objectifs à MAXIMISER). Filtrage par blocs : chaque bloc est réduit à
    ses non-dominés, puis l'union est filtrée."""
    def filtre(idx):
        Z = Y[idx]
        ordre = np.argsort(-Z.sum(axis=1))
        garde = []
        for i in ordre:
            z = Z[i]
            if garde:
                G_ = Z[garde]
                if np.any(np.all(G_ >= z, axis=1) & np.any(G_ > z, axis=1)):
                    continue
            garde.append(i)
        return idx[np.array(garde, dtype=int)]
    cand = np.concatenate([filtre(np.arange(i, min(i + bloc, len(Y)))) for i in range(0, len(Y), bloc)])
    return filtre(cand)


def front_2d(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Front de Pareto exact de deux objectifs à maximiser (tri par x décroissant, balayage du maximum de y)."""
    ordre = np.lexsort((-y, -x))
    ys = y[ordre]
    cm = np.maximum.accumulate(ys)
    nouveau = np.concatenate([[True], ys[1:] > cm[:-1]])
    return ordre[nouveau]


def epsilon_contrainte(obj: np.ndarray, contrainte: np.ndarray, seuil: float) -> int:
    """Indice de la combinaison qui maximise obj sous contrainte ≤ seuil (−1 si aucune)."""
    ok = np.where(contrainte <= seuil)[0]
    return int(ok[np.argmax(obj[ok])]) if len(ok) else -1
