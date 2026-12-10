# Consignes communes aux chantiers parallèles (10 décembre 2026)

Dépôt : `/home/claude/pr-sidentielle-`, branche `lot0`. Lire d'abord : `SUIVI.md`, `doc/BRANCHES_ET_VERSIONS.md`,
`labo/registre_lacunes.yaml` (entrées L0-* à L3-*), `src/m23_regimes.py` (configurations p4 à p8, `regime_lot1`).

## Configuration de travail
- `G.Environnement.charger("p8", "part_constante")` + `G.regime_lot1("R2")` (dette coûteuse, cible salariale en prix à
  la consommation, vieillissement dans la référence). p5 = référence v4.0 reproductible (ne pas la modifier).
- Le calage d'un environnement non mis en cache prend environ 4 minutes (2 cœurs partagés par tous les chantiers :
  lancer les calculs longs avec `nice`, éviter plus d'un calage simultané par chantier).
- Les calculs en arrière-plan n'avancent que pendant qu'une commande est en cours : utiliser des commandes
  d'attente (`sleep 300; tail …`) pour suivre un calcul long.

## Règles de coexistence (plusieurs chantiers travaillent en même temps dans le même dossier)
1. **Pas de commit, pas de push, pas de changement de branche, pas de `git stash`/`checkout`/`reset`.** Le directeur
   technique intègre et commite.
2. **Propriété des fichiers** : ne modifier que les fichiers attribués à son chantier (liste dans la mission). Tout
   autre besoin de modification → écrire un patch proposé dans `labo/propositions/<chantier>_<objet>.md`.
3. Toute modification d'un module partagé du cœur (`src/m8_*.py`, `src/m23_regimes.py`, `src/m17_dette.py`…) doit être
   **désactivée par défaut** (option, drapeau, nouvelle configuration) : la trajectoire des configurations existantes
   (p4 à p8) ne doit pas changer d'un bit. Vérifier avec
   `python3 labo/reference/non_regression.py comparer v40_lot0 p5` (écart relatif < 1e-9) et
   `python3 -m pytest -q tests/test_lot0.py tests/test_non_regression_programmes.py -p no:cacheprovider`.
   Écrire un module partagé en une seule opération (script Python de remplacement), pour ne pas laisser un fichier à
   moitié modifié pendant qu'un autre chantier l'importe.
4. Registre des lacunes : ne pas éditer `labo/registre_lacunes.yaml` ; écrire ses entrées au même format dans
   `labo/propositions/registre_<chantier>.yaml`. Ne pas éditer `SUIVI.md`.
5. Résultats dans `labo/fiches/<chantier>/` (scripts, `resultats/*.md|csv|json`), tests dans
   `tests/test_<chantier>_*.py`.

## Exigences scientifiques
- Chaque nombre ou paramètre étiqueté : [D] donnée observée, [E] estimé (méthode, période, erreur), [L] calibré sur la
  littérature (référence précise), [H] hypothèse de modélisation, [A] approximation faute de données, [NV] non validé.
- Aucun coefficient arbitraire pour corriger une incohérence : identifier le mécanisme et le corriger à sa source.
  Ne jamais caler un paramètre pour obtenir un résultat de programme ou une projection externe.
- Données ouvertes uniquement (pas de CASD, pas de convention). Téléchargements via `src/telechargement.py`
  (`telecharger(url, nom)` : registre et empreintes). Le réseau de l'atelier accepte Eurostat, Insee, data.gouv, OCDE,
  Dropbox (EU KLEMS) ; vérifier les autres sources.
- Livrable de chaque chantier : un rapport `labo/fiches/<chantier>/RAPPORT.md` avec sources, équations, hypothèses,
  méthode de calibration et incertitudes, tests de sensibilité, limites, interactions avec les autres modules, et la
  liste exacte des fichiers créés ou modifiés.
- Tests à plusieurs niveaux selon le cas : unitaires (nouvelles équations), intégration (module ↔ cœur), cohérence
  macro (identités, signes), non-régression, sensibilité, réponse à des chocs simples documentés.
