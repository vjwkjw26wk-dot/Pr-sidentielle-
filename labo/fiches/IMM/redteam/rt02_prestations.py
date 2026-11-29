"""IMM-RT-02 — economies_prestations : délai non borné, champ « étrangers », double application du délai de 5 ans.

(a) part *= PART_RECENTS_5ANS × délai / 5 sans plafond : au-delà de 20 ans, l'économie dépasse celle d'une
    exclusion totale (délai None). Test : économie(délai) ≤ économie(None) pour tout délai.
(b) champ « etrangers » = PART_HORS_UE / 0,85 : inclut les ressortissants UE, pourtant protégés intégralement par le
    droit de l'Union (règlement 883/2004, art. 4 ; directive 2004/38) ; part_protegee reste 0,35.
(c) Cohortes d'écart : MINIMA_PAR_ADULTE = 520 × 0,73 « condition de cinq ans » ET indicatrice d ≥ 5 dans
    _indicateurs → la condition est appliquée deux fois ; en outre les ménages immigrés récents sont surreprésentés
    parmi les bénéficiaires du RSA/prime d'activité (taux d'emploi plus faible), alors que le logement est majoré
    ×2,2 : traitement asymétrique.
(d) Sensibilité de l'économie « priorité nationale » à la part protégée (seule contrainte juridique modélisée).
"""
from commun import M

base = {"familles": 1, "logement": 1, "minima": 1, "debut": 2028}
e_none = M.economies_prestations(M.Scenario("p", prestations={**base, "delai": None}), 2030)["economie_Meur"]
print("(a) délai (ans) → économie (M€) ; exclusion totale :", round(e_none))
for d in (5, 10, 20, 25, 30, 40):
    e = M.economies_prestations(M.Scenario("p", prestations={**base, "delai": d}), 2030)["economie_Meur"]
    print(f"    {d:>2} → {e:>7.0f}  {'> exclusion totale : ERREUR' if e > e_none + 1e-6 else ''}")
e_etr = M.economies_prestations(M.Scenario("p", prestations={**base, "champ": "etrangers"}), 2030)["economie_Meur"]
print(f"(b) champ étrangers : {e_etr:.0f} M€, dont part UE (juridiquement inatteignable) : {e_etr - e_none:.0f} M€")
print(f"(c) minima par adulte hors UE après 5 ans : {M.MINIMA_PAR_ADULTE} € (= moyenne nationale 520 € × 0,73) ; "
      f"logement {M.LOGEMENT_PAR_PERSONNE} € (= 235 € × 2,2)")
print("    → la réduction de 27 % pour la condition de 5 ans s'ajoute à l'indicatrice d ≥ 5 (double application)")
print("(d) part protégée → économie statique (M€)")
for pp in (0.0, 0.35, 0.6, 0.8, 0.95):
    e = M.economies_prestations(M.Scenario("p", prestations={**base, "part_protegee": pp}), 2030)["economie_Meur"]
    print(f"    {pp:.2f} → {e:.0f}")
