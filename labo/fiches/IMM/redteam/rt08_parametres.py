"""IMM-RT-08 — Paramètres [H] confrontés aux ordres de grandeur publiés (m29 seul).

(a) Taux d'emploi implicites à 1 et 4 ans (hors étudiants, mélange de motifs ELIPA 2 : familial 56 %, humanitaire
    20 %, économique 18 %, autres 6 %) contre ELIPA 2 : 54 % (2019) → 68 % (2022) ; hommes 73 %, femmes 37 % à 1 an.
(b) Profil de santé : moyenne pondérée par la population Insee 2024 (doit valoir 1 pour que SANTE_MOYENNE soit la
    moyenne nationale).
(c) Allocations chômage implicites dans M8 pour les chômeurs ajoutés par m29 (DEPENSE_ARE_BASE = 1,5 % du PIB 2022
    réparti sur les chômeurs de 2022) alors que la plupart des primo-arrivants n'ont pas de droits (affiliation
    préalable requise).
(d) Asile : coût porté par les seules entrées « humanitaire » (personnes protégées), alors que la dépense d'accueil
    (ADA, hébergement) concerne tous les demandeurs, dont une majorité déboutée.
(e) Rétention des cohortes (hasard de départ) : part restante à 5 et 10 ans par motif.
"""
import numpy as np
from commun import M, proportionnel

p = {k: v[1] for k, v in M.FOURCHETTES.items()}
mix = {"famille": .56, "humanitaire": .20, "travail": .18, "autres": .06}
print("(a) taux d'emploi implicite (35 ans) — ELIPA 2 : 54 % à 1 an (H 73 %, F 37 %), 68 % à 4 ans")
for d in (1, 4, 7):
    tot = H = F = wH = wF = 0.0
    for m, w in mix.items():
        pf = M.PART_FEMMES[m]
        eH, eF = M._emploi(m, "H", d, 35, p), M._emploi(m, "F", d, 35, p)
        tot += w * (pf * eF + (1 - pf) * eH); H += w * (1 - pf) * eH; wH += w * (1 - pf); F += w * pf * eF; wF += w * pf
    print(f"    d = {d} : ensemble {tot:.2f}  hommes {H/wH:.2f}  femmes {F/wF:.2f}")

import insee_projections as ip  # noqa: E402
dd = ip.charger("00_central")
pop = (dd["popF"][2024] + dd["popH"][2024]).reindex(M.AGES).fillna(0).to_numpy()
w = sum(pop[a0:a1].sum() * k for a0, a1, k in M.SANTE_PROFIL) / pop.sum()
print(f"(b) moyenne du profil de santé pondérée par la population 2024 : {w:.3f} (attendu 1) → dépense de santé "
      f"par personne surestimée de {100*(w-1):.0f} % à structure par âge donnée")

r = M.resultats(M.Scenario("p100", entrees=proportionnel(100)), range(2026, 2048))
are_par_chomeur = 0.015 * 2_640_000 / 2_300            # M€ par millier de chômeurs (PIB 2022 ≈ 2 640 Md€, ≈ 2,3 M chômeurs)
print("(c) chômeurs ajoutés et ARE implicite dans M8 (M€ 2022, hors indexation salariale) ; m29 minima pour comparaison")
for t in (2030, 2035, 2040, 2047):
    ch = r.actifs[t] - r.emplois[t]
    print(f"    {t} : {ch:6.1f} k chômeurs → ARE ≈ {ch*are_par_chomeur:6.0f} M€ ; minima m29 {r.minima_Meur[t]:5.0f} M€")
hum = M.ENTREES_2024 * M.PARTS_MOTIF["humanitaire"]
print(f"(d) entrées humanitaires de référence {hum:.1f} k/an ; asile m29 = {hum*M.ASILE_PAR_ARRIVANT*M.ASILE_DUREE/1e3:.0f} M€/an"
      f" pour ce flux ; avec un taux de protection de 40 % (OFPRA+CNDA, ordre de grandeur [H]) il faut ≈ {hum/0.4:.0f} k"
      f" demandeurs : coût d'accueil ≈ {hum/0.4*M.ASILE_PAR_ARRIVANT*M.ASILE_DUREE/1e3:.0f} M€")
print("(e) part restante (hors mortalité) après 5 et 10 ans :")
for m in M.MOTIFS:
    h0, h1 = M.HASARD_DEPART[m]
    r5 = (1 - h0) ** 5
    print(f"    {m:<12} 5 ans {r5:.2f}  10 ans {r5*(1-h1)**5:.2f}")
