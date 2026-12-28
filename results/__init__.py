"""
Application oTree pour la synthèse finale des gains.
Calcule et affiche le montant total accumulé par le participant à travers
toutes les applications de la session (Show Up Fee, Risk Aversion, Trust Game).
"""
from otree.api import *
import config


class C(BaseConstants):
    """Paramètres financiers globaux pour le calcul des gains finaux."""
    NAME_IN_URL = "results"
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1

    # SHOW_UP_FEE = cu(config.SHOW_UP_FEE)
    # CONVERSION_RATE = config.CONVERSION_RATE


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    """Stocke le bilan financier final du participant."""
    gain_total = models.CurrencyField()
    gain_euros = models.FloatField()


# PAGES


class Results(Page):
    """Page finale récapitulant l'ensemble des gains de la session expérimentale."""

    def vars_for_template(player: Player):
        """Récupère les résultats de participant.vars et calcule la rémunération finale."""
        from payments import compute_payment

        def eur(x):
            return f"{x:.2f}".replace(".", ",") + " €"

        vars = player.participant.vars
        pay = compute_payment(vars)
        player.gain_euros = pay["total_eur"]

        context = {
            "chosen_decision": vars["chosen_decision"],
            "invested": vars["invested"],
            "ball_color": vars["ball_color"],
            "initial_amount": int(vars["initial_amount"]),
            "profit_risk_aversion": int(vars["profit_risk_aversion"]),
            "tg_role": vars.get("tg_role"),
            "rate_ra": str(config.EUR_PER_POINT_RA).replace(".", ","),
            "rate_tg": str(config.EUR_PER_POINT_TG).replace(".", ","),
            "fee_txt": eur(pay["fee_eur"]),
            "ra_txt": eur(pay["ra_eur"]),
            "tg_txt": eur(pay["tg_eur"]),
            "total_txt": eur(pay["total_eur"]),
        } | pay

        if vars.get("tg_role"):
            context |= {
                "tg_endowment": int(vars["tg_endowment"]),
                "tg_sent": int(vars["tg_sent"]),
                "tg_multiplier": int(vars["tg_multiplier"]),
                "tg_sent_back": int(vars["tg_sent_back"]),
            }
        return context

    def before_next_page(player: Player, timeout_happened):
        if config.BILENDI_ENABLED:
            from bilendi.services import complete_participant
            complete_participant(player.participant)


class BilendiCompletion(Page):
    """Page de confirmation pour les participants Bilendi — affiche le statut final."""
    template_name = "results/BilendiCompletion.html"

    @staticmethod
    def is_displayed(player: Player):
        return config.BILENDI_ENABLED and bool(
            player.participant.vars.get("bilendi_id")
        )

    def vars_for_template(player: Player):
        from bilendi.services import compute_total_gain
        gain = compute_total_gain(player.participant)
        return {
            "bilendi_id": player.participant.vars.get("bilendi_id", ""),
            "total_gain": gain,
        }


if config.BILENDI_ENABLED:
    page_sequence = [Results, BilendiCompletion]
else:
    page_sequence = [Results]
