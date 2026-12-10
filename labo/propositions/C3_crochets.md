# C3 — Propositions au directeur (crochets et cache), chantier commerce extérieur (11 déc. 2026)

Aucune de ces modifications n'a été faite : `src/m8_modele.py`, `src/m8_reference.py` et `src/m23_regimes.py` ne sont pas
dans le périmètre de C3. Elles sont désactivées par défaut ou sans effet sur p4-p13 (à vérifier avec
`labo/reference/non_regression.py comparer v40_lot0 p5`).

## P1 (bloquant pour toute configuration pC*) — la clé du cache de la référence ignore les mécanismes

`m8_reference.compte_reference` construit la clé avec
`spec_cle = {k: v for k, v in M8.SPEC.items() if k not in M8.SPEC_DEFAUTS_V2}` : une clé de `SPEC_DEFAUTS_V2` est exclue
**quelle que soit sa valeur**. Or `mecanismes`, `interets_detenteurs` et `phi_borne_haute` sont dans `SPEC_DEFAUTS_V2`.
Conséquence constatée : p13, pC1, pC2, pC3, pC4 et pC5 ont le **même** fichier de cache
(`outputs/compte_reference_2022_2047_1630515c.pkl`) ; la référence pC3 est simulée avec les termes de calage de p13, et
les années observées 2023-2025 ne sont plus reproduites (pC3, 2025 : M/PIB 0,313 au lieu de 0,340, croissance des
exportations −1,0 % au lieu de +2,3 %, PIB +1,5 % au lieu de +0,8 %). La même remarque vaut pour pC1 (référence de C1
calculée avec le calage de p13 ; effet faible car les intérêts versés n'agissent qu'en écart à 2023).
De plus, l'empreinte d'invalidation (`emp`) ne lit que `m8_reference.py` et `m8_modele.py` : une modification de
`m40_commerce.py` (ou m41, m42) ne déclenche pas de recalibration.

Correctif proposé (sans effet sur p4-p13 : les trois clés y ont leur valeur par défaut, la clé est inchangée) :
```python
# m8_reference.compte_reference
spec_cle = {k: v for k, v in M8.SPEC.items()
            if k not in M8.SPEC_DEFAUTS_V2 or (k in M8.CLES_CALAGE and v != M8.SPEC_DEFAUTS_V2[k])}
...
src = pathlib.Path(__file__).read_bytes() + (RACINE / "src" / "m8_modele.py").read_bytes()
for m_ in M8.SPEC.get("mecanismes", ()):
    src += (RACINE / "src" / f"{MODULES_MECANISMES[m_]}.py").read_bytes()   # m40_commerce, m41_travail, m42_finance
emp = hashlib.sha1(src + spec_txt.encode()).hexdigest()[:12]
# m8_modele : CLES_CALAGE = ("mecanismes", "interets_detenteurs", "phi_borne_haute")
```
En attendant, `labo/fiches/C3/c3_reference.py` applique ce correctif **dans son seul processus** (sous-classe de dict
pour `SPEC_DEFAUTS_V2` dont le test d'appartenance exclut ces trois clés ; les valeurs par défaut restent rétablies par
`configurer_*`) : pC1 et pC3 y ont chacun leur calibration (`compte_reference_2022_2047_e15212ab.pkl`,
`…_aba84ff3.pkl`).

## P2 — crochet sur les parts importées par produit (`_leontief`)

Le facteur commun φ multiplie linéairement les parts importées des produits concurrents, écrêtées à 1
(`np.clip(part_imp * φ, 0, 1)`). Avec commerce_v1, φ reste ≤ 1,3 en 2046 (contre 3,2 en pC1) et le nombre de produits
saturés diminue, mais l'écrêtage reste possible pour les produits déjà très importés (parts > 0,77). Forme proposée,
qui ne sature jamais et garde la même pente en φ = 1 pour les petites parts : transformation sur les rapports de
chances, s' = s φ / (1 − s + s φ). Crochet proposé, appelé seulement si `SPEC["mecanismes"]` est non vide :
```python
# Modele._leontief, après le calcul de phi_p :
if SPEC["mecanismes"]:
    pim = _crochet("parts_importees_ci", pim, locals())
...
    sh = _crochet("parts_importees", sh, locals()) if SPEC["mecanismes"] else sh
```
`m40_commerce` fournirait alors `parts_importees(sh, ctx)` = forme logistique (paramètre : aucun ; même φ = 1 ⇒ parts du
TES). Non implémenté faute de crochet.

## P3 — tendance des parts de marché et calage de la référence

Au-delà de 2025, `m8_reference.caler` ajuste chaque année `calage["x"]` (+1,6 × écart de croissance du PIB) en même
temps que l'investissement : les exportations de référence servent de variable d'ajustement de la croissance du FMI et
de la productivité de long terme, ce qui contredit la décision de Jean (« le commerce extérieur ne sert pas de variable
d'ajustement »). Avec commerce_v1, ce terme se cumule dans une équation à correction d'erreur (rappel vers la part de
marché d'équilibre) : il faut un calage croissant pour maintenir l'écart. Proposition (C5) : ne caler que
l'investissement (ou la PGF) au-delà de 2031 et laisser les exportations à leur équation ; à évaluer sur le solde
extérieur de référence (−8,6 à −10 % du PIB en 2046, dont l'essentiel vient des revenus versés au reste du monde).
