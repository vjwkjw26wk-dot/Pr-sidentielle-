# Branches Git, versions et provenance (mise à jour du 13 décembre 2026)

| Branche | Rôle | Point de départ | État |
|---|---|---|---|
| `main` | **branche par défaut : identique à `lot0`** (tout le travail, M1 à M47) ; avancée le 13 décembre 2026, elle était figée au 23/11 (v0.8, M16) | — | suit `lot0` |
| `labo` | v1.2 publiée (configuration p4) | — | figé, reproductible |
| `refonte-v2` | refonte v2 (p5, M30, M31) | `labo` | figé |
| `moteur-dynamique` | moteur macro-micro dynamique, rapport v3.0 | `refonte-v2` | dernier commit `cf2b18b` (30 novembre) |
| `v40-reconstruction` | **point de restauration v4.0** reconstruite | `cf2b18b` | commit `1427459` |
| `lot0` | travail courant (lots 0 à 7) | `v40-reconstruction` | branche de développement ; toutes les autres branches en sont des ancêtres |

## Provenance de la v4.0

Les commits `6093b15`, `c276473` et `f338c43` de la session du 1er décembre n'ont jamais été poussés. Le commit `1427459`
rejoue à l'identique les modifications de code de cette session, extraites de sa transcription (scripts de remplacement
avec assertions, fichiers écrits en entier). Reconstruits ensuite sur `lot0` : la règle d'or D (d'après le chapitre 7 du
rapport v4.0) et `labo/reference/indicateurs_v40.json`. Contrôle : le tableau du doc 38 est reproduit (SUIVI.md).

## Configurations

| Nom | Contenu | Usage |
|---|---|---|
| p4 | v1.2 | témoin historique |
| p5 | refonte v2 + corrections V7 (v4.0) | référence v4.0 reproductible |
| p5x, p5abs, p5_beta044 | variantes obligatoires v2 | robustesse |
| p6 | p5 + trajectoire de référence des taux « lot1 » | lot 1 |
| p7 | p6 + dépenses d'éducation et de santé liées à l'âge | lot 1 |
| p8 | p7 + cible salariale en prix à la consommation (W4) | **configuration de travail** (avec `regime_lot1("R2")`) |

## Environnement

Python 3.13, dépendances figées dans `requirements-lock.txt` (pandas 2.3.3 : les fichiers des campagnes antérieures ont
été écrits avec pandas 2.3 ; résultats identiques au bit près avec 2.2.3 ; pandas 3 : +40 % de temps). Données :
`python3 src/restaurer_donnees.py` puis contrôle des empreintes du registre.

## Documentation de synthèse (`doc/`)

Les documents numérotés 00 à 41 sont tous dans `doc/` (les n° 29-32, 38-41, `VERSION_COURANTE.md` et
`sources_calibration_v2.md` ont été ajoutés le 13 décembre 2026 depuis le projet Claude « Présidentielle »).
Index des modules : `doc/CARTOGRAPHIE_MODELE.md`. Suivi courant : `SUIVI.md`.
