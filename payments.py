"""Calcul unique de la rémunération finale (page Résultats et Bilendi)."""
import config


def compute_payment(vars):
    """Renvoie les gains en points et en euros à partir de participant.vars."""
    ra_points = int(vars.get("total_risk_aversion", 0))

    role = vars.get("tg_role")
    if role == "A":
        tg_points = int(vars["tg_endowment"]) - int(vars["tg_sent"]) + int(vars["tg_sent_back"])
    elif role == "B":
        tg_points = int(vars["tg_multiplier"]) * int(vars["tg_sent"]) - int(vars["tg_sent_back"])
    else:
        tg_points = 0

    ra_eur = round(ra_points * config.EUR_PER_POINT_RA, 2)
    tg_eur = round(tg_points * config.EUR_PER_POINT_TG, 2)

    return {
        "fee_eur": config.PARTICIPATION_FEE,
        "ra_points": ra_points,
        "ra_eur": ra_eur,
        "tg_points": tg_points,
        "tg_eur": tg_eur,
        "total_eur": round(config.PARTICIPATION_FEE + ra_eur + tg_eur, 2),
    }