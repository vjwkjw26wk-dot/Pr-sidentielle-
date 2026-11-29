"""IMM-RT-06 — Levier « stock » (_ajouter_departs) : asymétries avec le levier « entrées », absence de contraintes.

Contre-hypothèses testées :
(a) Profil « ensemble » : taux d'emploi de 62 % (15-64 ans) appliqué à TOUTES les personnes parties, alors que le
    même profil compte 0,25 enfant par personne (prestations familiales) → perte d'emplois surestimée d'environ 25 %.
(b) Aucune économie d'éducation (enfants partis), santé au coefficient 0,55 (profil des 18-40 ans) alors que le stock
    d'immigrés a un âge médian proche de 47 ans ; pas de naissances évitées ni de descendants.
(c) Pas de borne par le stock : 200 000 départs/an pendant 10 ans = 2 M de personnes « irrégulières », soit plus que
    toutes les estimations du stock (AME ≈ 460 000 bénéficiaires, recours ≈ 50 %).
(d) Pas de coût administratif des éloignements (Cour des comptes 2024 : 1,8 Md€/an de coûts directs de la lutte contre
    l'immigration irrégulière ; ≈ 11 400 éloignements forcés en 2022, coût de transport ≈ 4 400 € chacun).
(e) Irréguliers : la consommation financée par des revenus non déclarés n'est pas dans le RDB de M8 → la baisse de
    demande liée aux départs est omise ; l'emploi non déclaré est pourtant partiellement inclus dans le PIB (comptes
    nationaux, économie non observée).
Comparaison par personne en moins à 10 ans : réduction des entrées (profil des entrants) vs départs (profil
« ensemble »), même nombre de personnes en moins.
"""
from commun import M, proportionnel

ans = range(2026, 2048)
red = M.resultats(M.Scenario("red10", entrees=proportionnel(-10)), ans)
n = -red.immigres[2038] - red.descendants[2038]
dep = M.resultats(M.Scenario("dep", departs={"milliers": n / 10, "debut": 2028, "duree": 10, "profil": "ensemble"}), ans)
irr = M.resultats(M.Scenario("irr", departs={"milliers": n / 10, "debut": 2028, "duree": 10, "profil": "irreguliers"}), ans)
cols = ["education_Meur", "sante_Meur", "famille_Meur", "logement_Meur", "minima_Meur", "ame_Meur"]
print(f"Personnes en moins en 2038 : réduction des entrées {-red.population[2038]:.1f} k ; départs {-dep.population[2038]:.1f} k")
print("€ économisés par personne en moins (2038) :")
for nom, r in (("entrées −", red), ("départs ensemble", dep), ("départs irréguliers", irr)):
    pop = -r.population[2038]
    d = {c: -r[c][2038] * 1e3 / pop for c in cols if c in r}
    emp = -r.emplois[2038] / pop
    print(f"  {nom:<20} " + " ".join(f"{c.split('_')[0]} {v:6.0f}" for c, v in d.items()) +
          f" | emplois déclarés perdus / personne {emp:.2f}")
print("(a) profil « ensemble » : emploi 0,62 par personne (enfants et âgés compris) ; avec 25 % de moins de 15 ans et"
      " 10 % de 65 ans et plus, ≈ 0,62 × 0,65/0,85 ≈ 0,47")
big = M.resultats(M.Scenario("big", departs={"milliers": 200, "debut": 2028, "duree": 10}), ans)
print(f"(c) 200 k départs/an × 10 ans → {-big.immigres[2040]:.0f} milliers de personnes « irrégulières » retirées"
      " (aucune borne par le stock)")
print(f"(d) coût administratif des éloignements dans m29 : 0 ; ordre de grandeur pour 50 000 éloignements forcés/an :"
      f" {50_000*4_400/1e6:.0f} M€ (transport seul) à {50_000*1.8e9/20_000/1e6:.0f} M€ (coût moyen complet)")
