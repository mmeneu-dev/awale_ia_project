"""Classe abstraite définissant l'interface commune à tout joueur d'Awalé.

Le moteur de jeu, la CLI et le tournoi de benchmark ne manipulent jamais un
`RandomPlayer`, un `GreedyPlayer` ou un `MinimaxPlayer` en particulier : ils
appellent uniquement `choose_move` sur un `Player`, et c'est le polymorphisme
qui déclenche le bon comportement. Ce découplage permet par exemple d'opposer
n'importe quelle paire de joueurs dans `awale watch` ou dans un tournoi sans
jamais tester leur type.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from awale.core.game import Game
from awale.core.rules import Coup


@dataclass
class StatistiquesJoueur:
    """Compteurs de partie communs à tous les joueurs.

    Les statistiques propres à la recherche (nœuds explorés, profondeur
    atteinte, temps de réflexion) appartiennent en revanche à `MinimaxPlayer`
    (phase 3) : elles n'ont de sens que pour un joueur qui explore un arbre.
    """

    nombre_coups_joues: int = 0


class Player(ABC):
    """Interface polymorphe commune à tous les joueurs d'Awalé."""

    def __init__(self, nom: str) -> None:
        self.nom = nom
        self.statistiques = StatistiquesJoueur()

    @abstractmethod
    def choose_move(self, game: Game) -> Coup:
        """Choisit un coup légal à jouer pour la position courante de `game`.

        Chaque sous-classe implémente sa propre stratégie et doit terminer
        son implémentation par un appel à `_enregistrer_coup`, pour que les
        statistiques communes soient tenues à jour à un seul endroit.
        """

    def _enregistrer_coup(self) -> None:
        """Met à jour les statistiques communes ; appelée par chaque sous-classe."""
        self.statistiques.nombre_coups_joues += 1

    def __str__(self) -> str:
        return self.nom
