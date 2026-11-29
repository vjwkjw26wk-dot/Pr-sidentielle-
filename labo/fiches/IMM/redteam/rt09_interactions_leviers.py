"""IMM-RT-09 — Combinaison de leviers : doubles comptes entre conditions (prestations, AME) et flux/stock.

(a) Restriction des prestations (hors UE) + réduction d'entrées hors UE : les cohortes d'écart conservent leurs
    prestations familiales, logement et minima « à droit inchangé » ; l'économie sur les entrants évités est donc
    comptée alors que, sous la restriction, ils n'auraient rien perçu → double compte.
    Inversement, economies_prestations() est calculée sur la masse 2024 figée : les entrants de la référence
    (+150 000/an) ne sont pas ajoutés au champ de la restriction (sous-estimation croissante).
(b) Suppression de l'AME + départs « irréguliers » : chaque départ économise encore AME × 0,6 alors que l'AME est
    supprimée (double compte ; masqué en pratique par le NaN de IMM-RT-05).
Test : scénario « paquet » de labo/fiches/IMM/scenarios.py (famille −50 %, humanitaire −50 %, prestations hors UE).
"""
from commun import M

D0 = 2028
pk = M.Scenario("paquet_sans_departs", entrees={"famille": {"facteur": -0.5, "debut": D0},
                                                "humanitaire": {"facteur": -0.5, "debut": D0}},
                prestations={"familles": 1, "logement": 1, "minima": 1, "champ": "hors_ue", "debut": D0})
r = M.resultats(pk, range(2026, 2048))
for t in (2031, 2036, 2046):
    dc = -(r.famille_Meur[t] + r.logement_Meur[t] + r.minima_Meur[t])
    eco = -r.prestations_conditions_Meur[t]
    print(f"{t} : économie restriction (stock 2024) {eco:5.0f} M€ ; économie prestations des entrants évités {dc:5.0f} M€"
          f" → double compte {dc:4.0f} M€ ({100*dc/(eco+dc):.0f} % de l'économie totale de prestations)")
print("(b) AME : effets_ame() = −AME × 460 000 × 0,65 ; _ajouter_departs() retire en plus 0,6 × AME par départ —"
      " les deux ne sont pas exclusifs dans le code.")
