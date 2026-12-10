"""L1-08 (10 déc. 2026, choix de Jean : option 2) — spécification cohérente de la prime souveraine centrale.
La pente au-delà de 90 % retenue (1 pb/pt) vient des doubles moindres carrés (dette instrumentée par t−3) sur tout le
panel ; le terme de solde du modèle (−4 pb/pt) vient de l'OLS hors crise (S3). Pour éviter un mélange de spécifications
(double compte ou omission entre le canal du solde et celui de la dette), on ré-estime la même 2SLS hors crise
(2010-2013 exclus) et on compare les coefficients de solde."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import l105_robustesse_prime as L  # noqa: E402

p = L.panel()
out = {"tout": L.iv(p), "hors_crise": L.iv(p[~p.annee.between(2010, 2013)].reset_index(drop=True))}
for k, v in out.items():
    print(k, {c: (round(100 * v["coef"][c], 2), round(100 * v["se"][c], 2)) for c in v["coef"]}, "F", round(v["F_premier_etage_sup"]))
pathlib.Path(__file__).with_name("resultats").joinpath("l108_prime_2sls.json").write_text(json.dumps(out, indent=1))
