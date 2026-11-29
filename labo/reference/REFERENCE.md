# Version de référence du laboratoire

**Référence courante : v1.2** — branche `audit-v1.2` (commit `6c81551`), fusionnée dans `labo` le 29/11/2026 ;
environnements p4 « part constante » et « historique » (empreinte `f6b5511669ee`, identique à la v1.0).

- Indicateurs : `labo/reference/indicateurs_v12.json` ; rapport : `labo/banc/rapports/reference-v1.2.md`.
- Reproductibilité vérifiée le 29/11/2026 : campagne v1.2 (phase9) reproduite à l'identique ; dans le même code,
  `banc.py --version v10` reproduit à l'identique la campagne v1.0 (phase7) et le banc du gel v1.0 (0 alerte).
- Passage v1.0 → v1.2 : `labo/banc/rapports/v10_vers_v12.md` (référence et chocs inchangés ; programmes de LFI et
  d'Horizons modifiés par les corrections A-01, A-02, A-07, C-01, C-03, C-05 ; RN inchangé).
- Version antérieure conservée : v1.0 (`phase43`, commit `8a0baf4`) ; indicateurs `labo/reference/indicateurs.json`.
- Le module M29 (migrations) est optionnel : ses résultats sont identiques sous v1.0 et v1.2 (écart maximal 6e-14).
