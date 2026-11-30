"""Restaure les données brutes absentes de data/raw à partir du registre d'intégrité (_registre.json).

Le dépôt ne versionne qu'une partie des fichiers bruts (les gros fichiers — recensement, projections Insee, IRCOM —
sont retéléchargés). Ce script relit chaque entrée du registre, télécharge le fichier s'il manque et vérifie son
empreinte SHA-256 : une révision des données publiées est signalée (et le fichier conservé sous son nouveau contenu,
comme le fait `telechargement.telecharger`).
Usage : python3 src/restaurer_donnees.py [motif ...]   (motif : sous-chaîne du nom de fichier ; défaut : tous)
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import urllib.request

RACINE = pathlib.Path(__file__).resolve().parents[1]
RAW = RACINE / "data" / "raw"


def sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def restaurer(motifs=()) -> dict:
    reg = json.loads((RAW / "_registre.json").read_text())
    bilan = {"present": 0, "telecharge": 0, "revise": [], "echec": []}
    for nom, e in sorted(reg.items()):
        if motifs and not any(m in nom for m in motifs):
            continue
        p = RAW / nom
        if p.exists():
            bilan["present"] += 1
            continue
        url = e.get("url")
        if not url:
            bilan["echec"].append((nom, "pas d'URL"))
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (modele-france)"})
            with urllib.request.urlopen(req, timeout=600) as r, open(p, "wb") as f:
                while b := r.read(1 << 20):
                    f.write(b)
            bilan["telecharge"] += 1
            if e.get("sha256") and sha256(p) != e["sha256"]:
                bilan["revise"].append(nom)
            print("ok", nom, flush=True)
        except Exception as ex:  # noqa: BLE001
            p.unlink(missing_ok=True)
            bilan["echec"].append((nom, str(ex)[:120]))
            print("ÉCHEC", nom, ex, flush=True)
    return bilan


if __name__ == "__main__":
    print(json.dumps(restaurer(sys.argv[1:]), indent=1, ensure_ascii=False))
