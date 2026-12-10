# C4 — transmission des taux de marché aux taux privés : proposition pour `src/m24_monetaire.py` (11 déc. 2026)

Implémentation provisoire : crochets `lcu` et `dC` de `src/m42_finance.py` (mécanisme `finance_v1`, configuration
pC4), en écart à la référence du même régime. Estimations : `labo/fiches/C4/c4_estimation.py` →
`labo/fiches/C4/resultats/c4_estimation.json`.

## 1. Ré-estimation (données ouvertes, BCE)

Données mensuelles 2003-01 à 2025-12 (275 obs.) : taux des crédits nouveaux MIR (SNF : coût composite
`MIR.M.FR.B.A2I.AM.R.A.2240.EUR.N` ; ménages, habitat : `A2C…2250` ; ménages, consommation : `A2B…2250`),
Euribor 3 mois (`FM.M.U2.EUR.RT.MM.EURIBOR3MD_.HSTA`), OAT 10 ans (`IRS.M.FR.L.L40.CI.0000.EUR.N.Z`).
Forme : Δr_t = a + b_i Δi_t + b_o Δoat_t + γ r_{t−1} + δ_i i_{t−1} + δ_o oat_{t−1}, HAC (12 retards).

| Taux | γ mensuel (t) | θ_i (LT) | θ_OAT (LT) | somme | p(homogénéité) | réponse annuelle moyenne à +1 pt Euribor, an 1 / 2 / 3 | à +1 pt OAT, an 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|
| SNF, coût composite des crédits | −0,26 (−5,4) | 0,71 | 0,09 | 0,80 | < 0,001 | 0,71 / 0,71 / 0,71 | 0,07 / 0,09 / 0,09 |
| Ménages, habitat | −0,066 (−4,2) | 0,34 | 0,51 | 0,85 | 0,02 | 0,20 / 0,28 / 0,31 | 0,15 / 0,35 / 0,44 |
| Ménages, consommation | −0,15 (−4,2) | 0,20 | 0,65 | 0,85 | 0,007 | 0,07 / 0,18 / 0,19 | 0,37 / 0,61 / 0,65 |
| M24 actuel (annuel 2004-2025) SNF | μ = 0,93 | 0,73 | 0,05 | 0,78 | — | 0,68 / 0,73 | 0,04 / 0,05 |
| M24 actuel, ménages | μ = 0,43 | 0,50 | 0,39 | 0,90 | — | 0,22 / 0,34 | 0,17 / 0,26 |

Lecture : (i) la transmission de l'Euribor au coût des crédits bancaires aux SNF (0,71) et la faible transmission de
l'OAT (0,09) sont **confirmées** sur données mensuelles : le « 0,05 » de Z2-06 n'est pas une erreur d'estimation, mais
une conséquence du champ (crédits bancaires nouveaux, majoritairement à taux variable ou courts) ; (ii) pour l'habitat,
la transmission passe surtout par l'OAT (0,51 contre 0,39 dans M24) et plus lentement (demi-vie ≈ 10 mois) ;
(iii) l'homogénéité de long terme (somme = 1) est rejetée sur 2003-2025 (marges compressées en fin de période de taux
bas) — on garde les coefficients libres [E].

## 2. Coût du financement des SNF pour l'investissement

Le coût d'usage doit refléter le coût **marginal** du financement externe, pas seulement le crédit bancaire. Encours
fin 2025-2026 : titres de dette émis par les SNF 718 Md€ (Eurostat `nasa_10_f_bs`, S11, F3, passif) ; crédits des IFM
aux SNF 1 474 Md€ (BCE `BSI.M.FR.N.A.A20.A.1.U2.2240.Z01.E`, sept. 2026) → part obligataire 0,33 [D]. Proposition :
r_SNF = 0,67 × r_crédits(MIR) + 0,33 × (OAT + écart de crédit de référence) [H : les obligations suivent l'OAT au
comptant]. Transmission de l'OAT au coût composite : 0,09 → ≈ 0,39 ; de l'Euribor : 0,71 → 0,48.

## 3. Patch proposé pour `m24_monetaire.py` (désactivé par défaut)

1. `parametres()` : ajouter, sous une option `RegimeMonetaire.transmission = "m24" | "mce_mensuelle"` (défaut
   `"m24"`), les réponses annuelles (`R_snf_i`, `R_snf_oat`, `R_men_i`, `R_men_oat`) estimées par `c4_estimation.py`
   (ou la fonction d'estimation déplacée dans M24) et la part obligataire.
2. `AppliqueurMonetaire.__call__` : en mode `"mce_mensuelle"`, écart des crédits = Σ_j R[j]·(variation de l'écart de
   i et de l'OAT l'année t − j) (convolution des échelons, identique à `m42_finance._transmis`) ; écart du coût des SNF
   = 0,67 × écart crédits + 0,33 × écart OAT.
3. Les crochets C4 `lcu`/`dC` liraient alors directement `ex.taux_prive_*` ; `PARAMS["transmission"] = False` dans
   `m42_finance` (option existante) éviterait le double traitement.
Avantage : la même transmission alimente toutes les équations (y compris un éventuel compte d'intérêts des SNF dans
M21) et la référence (aujourd'hui inchangée par C4, mode « ecart »).
