"""L4 — Services publics individualisables par décile de niveau de vie (niveau de vie élargi).

Lit les fichiers Insee téléchargés par src/telechargement.py (data/raw/, registre d'empreintes) et produit
labo/fiches/L4/services_publics_deciles.csv. Aucune simulation du modèle.

Sources :
- 2023 : Insee Analyses n° 118 (2025), tableau complémentaire « Comptes nationaux distribués détaillés par vingtième de
  niveau de vie usuel en 2023 » (Md€ par fonction) ; figures 2a (€/UC par dixième) et 2b (Md€ par dixième).
- 2018 : Insee Références RPM 2021, dossier « Réduction des inégalités… », figures 2 (parts par dixième), 3 (€/UC) et 4
  (enseignement par filière).
"""
from __future__ import annotations

import csv
import pathlib
import statistics

import openpyxl

RACINE = pathlib.Path(__file__).resolve().parents[3]
RAW = RACINE / "data" / "raw"
SORTIE = pathlib.Path(__file__).resolve().parent / "services_publics_deciles.csv"
F2023 = RAW / "insee_IA118_cnd_2023_deciles.xlsx"
F2018 = RAW / "insee_RPM2021_D2_redistribution_elargie_2018.xlsx"
S2023 = ("Insee Analyses n°118 (2025), xlsx IA118 « Tableau complémentaire » (Md€ par vingtième) et Figures 2a/2b ; "
         "https://www.insee.fr/fr/statistiques/fichier/8974371/IA118.xlsx")
S2018 = ("Insee Références RPM 2021, dossier Accardo et al., xlsx RPM2021_D2 Figures 2, 3 et 4 ; "
         "https://www.insee.fr/fr/statistiques/fichier/5371275/RPM2021_D2.xlsx")


def lignes(ws):
    out = {}
    for row in ws.iter_rows(values_only=True):
        if row and isinstance(row[0], str):
            out.setdefault(" ".join(row[0].replace("\xa0", " ").split()), [c for c in row[1:]])
    return out


def nombres(v, n):
    return [float(x) for x in v[:n]]


def cnd_2023():
    wb = openpyxl.load_workbook(F2023, data_only=True, read_only=True)
    a = lignes(wb["Figure 2a"])          # €/UC par dixième (D1..D10, Ensemble)
    b = lignes(wb["Figure 2b"])          # Md€ par dixième
    v = lignes(wb["Tableau complémentaire"])   # Md€ : Ensemble, V1..V20
    # UC par dixième (millions) : rapport Md€ / (€/UC) sur les grandes lignes (arrondis de publication lissés par médiane)
    cles = ["Revenu primaire élargi (avant transferts publics) D=A+B+C", "Prélèvements (i)",
            "Prestations sociales monétaires (ii)", "Transferts non monétaires (iii)",
            "Niveau de vie élargi (après transferts publics) E=D+i+ii+iii",
            "Transferts sociaux en nature (individualisables)", "Revenus salariaux super-bruts"]
    uc = []
    for d in range(10):
        uc.append(statistics.median(float(b[k][d]) * 1e3 / float(a[k][d]) for k in cles))   # millions d'UC
    fonctions = {
        "sante": "Santé",
        "enseignement": "Enseignement2",
        "action_sociale": "Action sociale (dépendance, handicap, petite enfance, etc.)",
        "culture_loisirs": "Culture et loisirs",
        "logement_aides_cheque_energie": "Aides au logement et chèque énergie",
        "frais_fonctionnement_secu": "Frais de fonctionnement de la Sécurité sociale",
        "total_individualisable": "Transferts sociaux en nature (individualisables)",
        "depenses_collectives": "Dépenses collectives (administration générale, défense, police, justice, etc.)",
    }
    res = []
    for f, lib in fonctions.items():
        x = nombres(v[lib], 21)
        tot, vg = x[0], x[1:]
        dec = [vg[2 * i] + vg[2 * i + 1] for i in range(10)]
        for d in range(10):
            res.append((f, d + 1, round(dec[d] * 1e3 / uc[d]), round(dec[d] / tot, 4), 2023, S2023))
        res.append((f, "ensemble", round(tot * 1e3 / sum(uc)), 1.0, 2023, S2023 + f" ; masse {tot} Md€"))
    return res, uc


def cnd_2018():
    wb = openpyxl.load_workbook(F2018, data_only=True, read_only=True)
    f2 = lignes(wb["Figure 2"])
    f3 = lignes(wb["Figure 3"])
    f4 = lignes(wb["Figure 4"])
    tot_ten, parts_ten = float(f2["Transferts en nature2"][0]), nombres(f2["Transferts en nature2"][2:], 10)
    eur_ten = nombres(f3["Transferts en nature individualisables"][1:], 10)
    uc = [tot_ten * p / 100 * 1e3 / e for p, e in zip(parts_ten, eur_ten)]   # millions d'UC par dixième
    res = []
    def ajoute(f, tot, parts, note=""):
        for d in range(10):
            res.append((f, d + 1, round(tot * parts[d] / 100 * 1e3 / uc[d]), round(parts[d] / 100, 4), 2018, S2018 + note))
        res.append((f, "ensemble", round(tot * 1e3 / sum(uc)), 1.0, 2018, S2018 + f"{note} ; masse {tot} Md€"))
    for f, lib in (("sante", "dont : santé"), ("enseignement", "enseignement"),
                   ("action_sociale_et_logement", "action sociale et logement"),
                   ("total_individualisable", "Transferts en nature2"), ("depenses_collectives", "Dépenses collectives")):
        ajoute(f, float(f2[lib][0]), nombres(f2[lib][2:], 10))
    for f, lib in (("enseignement_primaire_secondaire", "Primaire et secondaire"),
                   ("enseignement_maternelle_elementaire", "Maternelle et élémentaire"), ("enseignement_college", "Collège"),
                   ("enseignement_lycee_gt", "Lycée général et technologique"),
                   ("enseignement_lycee_pro", "Lycée professionnel"),
                   ("enseignement_superieur", "Supérieur (STS, CPGE et université)")):
        ajoute(f, float(f4[lib][0]), nombres(f4[lib][1:], 10), " (Figure 4)")
    # variante de répartition des dépenses collectives (Figure 3, €/UC directement publiés)
    for f, lib in (("depenses_collectives_variante_revenu", "Dépenses collectives avec autre hypothèse (dépense national en fonction du revenu disponible)"),
                   ("depenses_collectives_variante_proportionnelle", "Dépenses collectives avec variante dépenses nationales proportionnelles1")):
        e = nombres(f3[lib][1:], 10)
        m = [x * u / 1e3 for x, u in zip(e, uc)]
        for d in range(10):
            res.append((f, d + 1, round(e[d]), round(m[d] / sum(m), 4), 2018, S2018 + " (Figure 3, variante)"))
    return res, uc


if __name__ == "__main__":
    r23, uc23 = cnd_2023()
    r18, uc18 = cnd_2018()
    with SORTIE.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["fonction", "decile", "montant_euros_par_uc", "part_de_la_masse", "annee", "source"])
        w.writerows(r23 + r18)
    print("UC 2023 (M) :", [round(u, 3) for u in uc23], round(sum(uc23), 2))
    print("UC 2018 (M) :", [round(u, 3) for u in uc18], round(sum(uc18), 2))
    for f in ("sante", "enseignement", "action_sociale", "culture_loisirs", "logement_aides_cheque_energie",
              "frais_fonctionnement_secu", "total_individualisable", "depenses_collectives"):
        print(f, [x[2] for x in r23 if x[0] == f])
    print("contrôle 2023 total individualisable publié Fig. 2a : 13400 15200 12300 12200 10100 10100 9700 8100 8600 7900")
    for f in ("enseignement_primaire_secondaire", "enseignement_superieur", "sante", "total_individualisable"):
        print("2018", f, [x[2] for x in r18 if x[0] == f])
