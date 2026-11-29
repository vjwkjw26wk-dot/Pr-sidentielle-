"""Option du banc : marché du travail « ws » (chômage structurel endogène au coin socio-fiscal), refonte v2."""


def preparer(env, env_h):
    for e in (env, env_h):
        e.spec["marche_travail"] = "ws"
