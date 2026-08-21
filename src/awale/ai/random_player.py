"""Joueur de référence basse : choisit uniformément un coup légal au hasard."""

from __future__ import annotations

import random

from awale.ai.base import Player
from awale.core.exceptions import CoupIllegalError
from awale.core.game import Game
from awale.core.rules import Coup


class RandomPlayer(Player):
    """Sert de repère bas pour évaluer la force des autres joueurs.

    Accepte un générateur `random.Random` injecté afin que les benchmarks
    (phase 5) puissent fixer une graine et obtenir des résultats reproductibles.
    """

    def __init__(self, nom: str = "Aléatoire", generateur: random.Random | None = None) -> None:
        super().__init__(nom)
        self._generateur = generateur if generateur is not None else random.Random()

    def choose_move(self, game: Game) -> Coup:
        coups = game.coups_legaux()
        if not coups:
            raise CoupIllegalError("Aucun coup légal disponible.")
        coup = self._generateur.choice(coups)
        self._enregistrer_coup()
        return coup
