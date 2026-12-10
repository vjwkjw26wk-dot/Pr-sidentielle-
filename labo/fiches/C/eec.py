"""Chantier C — lecture harmonisée des fichiers détail de l'enquête Emploi (Insee, données ouvertes, 2019-2025).

Variables utilisées : ACTEU (statut BIT), STAT_CS (statut × catégorie socioprofessionnelle à 2 positions : 1xx en emploi,
2xx chômeurs selon la profession du dernier emploi), ANCEMPL4 (ancienneté dans l'entreprise : 1 = moins d'un an),
STATUTDET (24 = alternance, stage), DIP7, AGE6, NAFG038UN, EXTRIAN (pondération annuelle : somme = moyenne annuelle).
Les noms de fichiers sont ceux du registre data/raw/_registre.json.
"""
import io
import pathlib
import zipfile

import pandas as pd

RAW = pathlib.Path(__file__).resolve().parents[3] / "data" / "raw"
FICHIERS = {2019: "insee_eec2019_fd_csv.zip", 2020: "insee_eec2020_fd_csv.zip", 2021: "insee_eec2021_fd_csv.zip",
            2022: "insee_eec2022_fd_csv.zip", 2023: "insee_eec2023_fd.parquet", 2024: "insee_eec2024_fd.parquet",
            2025: "insee_eec2025_fd.parquet"}
COLS = ["ACTEU", "STAT_CS", "ANCEMPL4", "STATUTDET", "DIP7", "AGE6", "NAFG038UN", "EXTRIAN", "AGE5", "AGE3", "CSTOTR",
        "CONTRA", "TRIM", "ANCENTR4", "ANCENTR", "METRODOM", "ACTEU6"]


def lire(annee: int) -> pd.DataFrame:
    f = RAW / FICHIERS[annee]
    if f.suffix == ".parquet":
        import pyarrow.parquet as pq
        cols = [c for c in pq.ParquetFile(f).schema_arrow.names if c in COLS]
        d = pd.read_parquet(f, columns=cols)
    else:
        with zipfile.ZipFile(f) as z:
            nom = max((n for n in z.namelist() if n.lower().endswith(".csv")), key=lambda n: z.getinfo(n).file_size)
            with z.open(nom) as fh:
                brut = fh.read()
            sep = ";" if brut[:2000].count(b";") > brut[:2000].count(b",") else ","
            d = pd.read_csv(io.BytesIO(brut), sep=sep, dtype=str, usecols=lambda c: c.upper() in COLS, encoding="latin-1")
            d.columns = [c.upper() for c in d.columns]
    for c in d.columns:
        if c != "EXTRIAN":
            d[c] = d[c].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).replace({"nan": None, "None": None, "": None})
    d["EXTRIAN"] = pd.to_numeric(d["EXTRIAN"].astype(str).str.replace(",", "."), errors="coerce")
    d["annee"] = annee
    return d
