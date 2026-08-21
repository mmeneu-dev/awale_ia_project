"""Joueur de référence intermédiaire : maximise la capture immédiate."""

from __future__ import annotations

from awale.ai.base import Player
from awale.core.exceptions import CoupIllegalError
from awale.core.game import Game
from awale.core.rules import Coup, Rules


class GreedyPlayer(Player):
    """Ne fait aucune anticipation, contrairement à `MinimaxPlayer` (phase 3) :
    il compare uniquement le nombre de graines capturées par chaque coup légal
    et joue le meilleur, ce qui en fait un repère intermédiaire pertinent
    entre le hasard pur et la recherche arborescente.
    """

    def __init__(self, nom: str = "Glouton") -> None:
        super().__init__(nom)

    def choose_move(self, game: Game) -> Coup:
        coups = game.coups_legaux()
        if not coups:
            raise CoupIllegalError("Aucun coup légal disponible.")
        meilleur_coup = max(coups, key=lambda coup: self._graines_capturees(game, coup))
        self._enregistrer_coup()
        return meilleur_coup

    @staticmethod
    def _graines_capturees(game: Game, coup: Coup) -> int:
        return Rules.jouer_coup(game.plateau, game.joueur_courant, coup).graines_capturees
