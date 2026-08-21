"""Exceptions métier du moteur de jeu.

Une hiérarchie dédiée (plutôt que des ValueError génériques) permet à l'appelant
(CLI, IA, tests) de distinguer précisément la nature de l'erreur sans inspecter
un message texte.
"""

from __future__ import annotations


class AwaleError(Exception):
    """Exception de base pour toutes les erreurs du domaine Awalé."""


class CoupIllegalError(AwaleError):
    """Levée quand un coup demandé ne respecte pas les règles du jeu.

    Couvre : case vide, case n'appartenant pas au joueur, ou coup interdit
    par la règle de famine (il existe un autre coup qui nourrirait l'adversaire).
    """


class IndexCaseInvalideError(AwaleError):
    """Levée quand un indice de case hors de l'intervalle [0, 11] est fourni."""


class PartieTermineeError(AwaleError):
    """Levée quand on tente de jouer un coup alors que la partie est terminée."""


class HistoriqueVideError(AwaleError):
    """Levée quand on tente d'annuler un coup alors qu'aucun coup n'a été joué."""


class PartieSauvegardeeInvalideError(AwaleError):
    """Levée quand un fichier de sauvegarde de partie est absent, illisible ou incomplet."""
