"""Chantier C — tensions observées par domaine de métier (2019-2026) et confrontation aux déséquilibres de M37.

Indicateurs observés (données ouvertes) :
1. Enquête Emploi (Insee, fichiers détail 2019-2025) [D] : par domaine d (catégorie socioprofessionnelle à 2 positions)
   - u_d = chômeurs dont le dernier emploi relevait de d / (chômeurs + actifs occupés de d) ;
   - h_d = salariés arrivés dans leur entreprise depuis moins d'un an / actifs occupés de d (intensité d'embauche) ;
   - tension_d = ln(h_d / u_d) (embauches rapportées au chômage du métier ; analogue de l'indicateur « offres /
     demandes » de la Dares), centrée chaque année.
2. Enquête Besoins en main-d'œuvre (France Travail, 2025 et 2026) [D] : part des projets de recrutement jugés
   difficiles par métier BMO (FAP), ventilée en domaines PCS par une correspondance établie sur les intitulés [A]
   (`BMO_DOMAINE`, à remplacer par la table officielle FAP-PCS de la Dares si elle devient accessible).
Confrontation : corrélations de rang (Spearman) entre les tensions observées et le déséquilibre potentiel de M37
(postes à pourvoir − jeunes débutants − nouveaux immigrés, en % de l'emploi, 2023-2027), domaines salariés.
Sorties : resultats/c2_tensions.csv, c2_tensions.md, c2_validation.json.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(pathlib.Path(__file__).parent)]
import eec  # noqa: E402
import m37_metiers as C  # noqa: E402

OUT = pathlib.Path(__file__).parent / "resultats"
NON_SALARIES = ["10", "21", "22", "23", "31", "44"]


def _bmo_domaine(code: str) -> str | None:
    c = code
    regles = [
        (("A0X40", "A0X41", "A0X42", "A0X43", "A1X40", "A1X41", "A1X42", "A3X40", "A3X41"), "69"), (("A2X70", "A3X90"), "48"),
        (("A2X90",), "38"), (("B0X30", "B1X30", "B2X37"), "68"), (("B5X40",), "65"), (("B6X70", "B6X71", "B6X72", "B6X73"), "47"),
        (("B6X74",), "48"), (("B7X90", "B7X91", "B7X92"), "38"), (("C0X30",), "62"), (("C2X70",), "47"),
        (("D0X30", "D2X30"), "67"), (("D6X70",), "47"), (("D6X80",), "48"), (("E1X21", "E2X20", "E3X20", "E4X32"), "67"),
        (("E5X70",), "47"), (("E5X80",), "48"), (("G0A43", "G0B40", "G0B41"), "63"), (("H0X90", "H0X91", "H0X92"), "47"),
        (("H1X90", "H1X91", "H1X92", "H1X93"), "38"), (("J0X30", "J0X33"), "67"), (("J0X31", "J0X32", "J0X34", "J3X44"), "65"),
        (("J1X80",), "48"), (("J2X40", "J4X62", "J4X63", "J5X40", "J5X60"), "54"), (("J3X40", "J3X41", "J3X42", "J3X43"), "64"),
        (("J4X60",), "56"), (("J5X80", "J5X81"), "46"), (("J6X90", "J6X92"), "37"), (("J6X91",), "38"), (("K0X30",), "63"),
        (("K0X32",), "68"), (("L0X60", "L1X60", "L2X60", "L2X61"), "54"), (("L3X80", "L4X80", "L4X81", "L4X82"), "46"),
        (("L5X90", "L5X91", "L5X92", "L5X93", "L6X00", "L6X90", "P3X90"), "37"), (("M1X80", "M1X81", "N0X70"), "47"),
        (("M2X90", "M2X91", "M2X92", "M2X93", "N1X90", "N1X91"), "38"), (("QAX01", "QAX02", "QAX03", "QEX01", "QCX02", "QDX02"), "37"),
        (("QBX01", "QCX01", "QDX01"), "46"), (("R0X60", "R0X61", "R1X60", "R1X61", "R1X62", "R1X67", "R1X68"), "55"),
        (("R2X80", "R2X83", "R3X80", "R3X82", "R3X83", "R3X84", "R4X91"), "46"), (("R4X90", "R4X92", "R4X93", "S3X90"), "37"),
        (("S0X40", "S0X41", "S0X42", "S1X40"), "63"), (("S1X80",), "48"), (("S1X20", "S2X60", "S2X61"), "56"),
        (("S2X80", "S2X81"), "46"), (("T0X60", "T1X60", "T2A60", "T2B60", "T3X60", "T6X61"), "56"), (("T3X61",), "53"),
        (("T4X60", "T4X62"), "68"), (("T4X61", "V0X60", "V4X84"), "52"), (("U0X80",), "46"), (("U0X90",), "37"),
        (("U0X81", "U0X91", "U0X92", "U1X80", "U1X81", "U1X82", "U1X91", "U1X92", "U1X93"), "35"),
        (("V1X80", "V3X70", "V3X71", "V3X80", "V3X90", "V4X80", "V4X83", "V4X85", "V5X81"), "43"),
        (("V2X90", "V2X91", "V2X92", "V2X93", "W0X90", "W0X91", "W0X92"), "34"), (("V5X82", "V5X84", "W0X80", "W1X80"), "42"),
    ]
    for codes, d in regles:
        if c in codes:
            return d
    if c[0] in "BDEFGHC" and c[1] in "012345":
        return "62" if c[0] in "CDEFH" else "63"
    return None


def bmo(annee: int) -> pd.DataFrame:
    f = R / "data" / "raw" / f"francetravail_bmo_{annee}.xlsx"
    x = pd.ExcelFile(f)
    d = pd.read_excel(x, [s for s in x.sheet_names if "open" in s.lower() or "BMO" in s][-1])
    code = [c for c in d.columns if "Code" in c and "tier" in c][0]
    for c in ("met", "xmet", "smet"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    a = d.groupby(code)[["met", "xmet", "smet"]].sum()
    a["domaine"] = [_bmo_domaine(str(c)) for c in a.index]
    non = a[a.domaine.isna()]
    g = a.dropna(subset=["domaine"]).groupby("domaine")[["met", "xmet", "smet"]].sum()
    g["part_difficile"] = g.xmet / g.met
    g.attrs["non_classes"] = list(non.index)
    g.attrs["total"] = float(a.met.sum())
    return g


def eec_tensions(annees=range(2019, 2026)) -> pd.DataFrame:
    rows = []
    for a in annees:
        try:
            d = eec.lire(a)
        except Exception as e:  # noqa: BLE001
            print("EEC", a, "indisponible :", e)
            continue
        w = d.EXTRIAN
        sc = d.STAT_CS.fillna("")
        emp = d[(d.ACTEU == "1") & sc.str.startswith("1")]
        cho = d[(d.ACTEU == "2") & sc.str.startswith("2")]
        E = emp.groupby(emp.STAT_CS.str[1:]).EXTRIAN.sum()
        U = cho.groupby(cho.STAT_CS.str[1:]).EXTRIAN.sum()
        anc = emp.ANCEMPL4 if "ANCEMPL4" in emp else None
        H = emp[anc == "1"].groupby(emp.STAT_CS.str[1:]).EXTRIAN.sum() if anc is not None else pd.Series(dtype=float)
        alt = emp[emp.STATUTDET == "24"].EXTRIAN.sum() if "STATUTDET" in emp else np.nan
        t = pd.DataFrame({"emploi": E, "chomeurs": U, "embauches": H}).fillna(0.0)
        t["annee"] = a
        t["alternance_total"] = alt
        rows.append(t)
    df = pd.concat(rows)
    df.index.name = "domaine"
    df = df.reset_index()
    df = df[df.domaine.isin(list(C.DOMAINES))]
    df["u"] = df.chomeurs / (df.chomeurs + df.emploi)
    df["h"] = df.embauches / df.emploi
    df["tension"] = np.log(df.h.clip(lower=1e-4) / df.u.clip(lower=1e-4))
    df["tension_c"] = df.tension - df.groupby("annee").tension.transform(lambda s: np.average(s, weights=df.loc[s.index, "emploi"]))
    return df


def spearman(a: pd.Series, b: pd.Series) -> tuple[float, int]:
    x = pd.concat([a, b], axis=1).dropna()
    if len(x) < 5:
        return float("nan"), len(x)
    r = x.rank()
    return float(np.corrcoef(r.iloc[:, 0], r.iloc[:, 1])[0, 1]), len(x)


def main():
    OUT.mkdir(exist_ok=True)
    T = eec_tensions()
    T.to_csv(OUT / "c2_tensions_eec.csv", index=False)
    moy = T[T.annee.between(2022, 2025)].groupby("domaine")[["emploi", "chomeurs", "embauches", "u", "h", "tension_c"]].mean()
    B = {a: bmo(a) for a in (2025, 2026)}
    p = C.projeter()
    s = C.synthese(p, 2023, 2027)
    tab = moy.join(s[["desequilibre_pct", "taux_departs_pct", "intitule"]], how="outer")
    for a, b in B.items():
        tab[f"bmo{a}_difficile"] = b.part_difficile
        tab[f"bmo{a}_projets_k"] = b.met / 1e3
    tab["bmo_intensite_pct"] = 100 * tab["bmo2026_projets_k"] / s.emploi
    tab.to_csv(OUT / "c2_tensions.csv")
    sal = tab.drop(index=[d for d in NON_SALARIES if d in tab.index])
    val = {}
    for nom, col in (("eec_tension", "tension_c"), ("eec_chomage_metier", "u"), ("bmo2025_difficile", "bmo2025_difficile"),
                     ("bmo2026_difficile", "bmo2026_difficile")):
        r, n = spearman(sal.desequilibre_pct, sal[col])
        val[f"spearman_desequilibre_{nom}"] = {"rho": r, "n": n}
    for nom, col in (("bmo2026_difficile", "bmo2026_difficile"), ("eec_chomage_metier", "u")):
        r, n = spearman(sal.tension_c, sal[col])
        val[f"spearman_eec_tension_{nom}"] = {"rho": r, "n": n}
    r, n = spearman(sal.taux_departs_pct, sal.bmo2026_difficile)
    val["spearman_taux_departs_bmo2026"] = {"rho": r, "n": n}
    val["bmo_non_classes"] = {a: b.attrs["non_classes"] for a, b in B.items()}
    val["bmo_projets_total"] = {a: b.attrs["total"] for a, b in B.items()}
    val["bmo_part_difficile_totale"] = {a: float(b.xmet.sum() / b.met.sum()) for a, b in B.items()}
    alt = T.groupby("annee").alternance_total.first()
    val["eec_alternance_stage_emploi"] = {int(k): float(v) for k, v in alt.items()}
    (OUT / "c2_validation.json").write_text(json.dumps(val, indent=1, ensure_ascii=False))
    cols = ["intitule", "desequilibre_pct", "taux_departs_pct", "tension_c", "u", "bmo2026_difficile", "bmo_intensite_pct"]
    L = ["# C2 — Tensions observées et déséquilibres potentiels par domaine de métier", "",
         "Déséquilibre potentiel M37 (moyenne 2023-2027, % de l'emploi) ; tension enquête Emploi (ln(embauches de moins d'un an / chômage du métier), centrée, moyenne 2022-2025) ; taux de chômage du métier ; part des projets de recrutement jugés difficiles (BMO 2026) ; intensité des projets (BMO 2026, % de l'emploi).", "",
         tab.sort_values("desequilibre_pct", ascending=False)[cols].round(3).to_markdown(), "",
         "Corrélations de rang (domaines salariés) :", ""]
    for k, v in val.items():
        if isinstance(v, dict) and "rho" in v:
            L.append(f"- {k} : {v['rho']:.2f} (n = {v['n']})")
    (OUT / "c2_tensions.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
