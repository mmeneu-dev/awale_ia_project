"""Joueur humain : saisie clavier validée contre les coups légaux."""

from __future__ import annotations

from awale.ai.base import Player
from awale.core.game import Game
from awale.core.rules import Coup


class HumanPlayer(Player):
    """Relaie une saisie clavier vers le moteur de jeu, en la validant ici.

    La validation a lieu côté joueur plutôt que dans `Game.apply_move` : une
    saisie invalide (texte, case hors jeu) doit simplement redemander une
    entrée, pas lever une exception qui interromprait la partie.
    """

    def choose_move(self, game: Game) -> Coup:
        coups_legaux = game.coups_legaux()
        while True:
            saisie = input(f"{self.nom}, choisissez une case parmi {coups_legaux} : ")
            coup = self._parser_saisie(saisie, coups_legaux)
            if coup is not None:
                self._enregistrer_coup()
                return coup
            print("Coup invalide, réessayez.")

    @staticmethod
    def _parser_saisie(saisie: str, coups_legaux: list[Coup]) -> Coup | None:
        try:
            coup = int(saisie.strip())
        except ValueError:
            return None
        return coup if coup in coups_legaux else None
