"""Fixtures partagées pour les tests de la hiérarchie de joueurs."""

from __future__ import annotations

import random

import pytest

from awale.core.game import Game

NOMBRE_POSITIONS_TEST = 500


def _generer_positions_aleatoires(nombre: int, graine: int) -> list[Game]:
    """Simule des parties aléatoires de longueur variable pour obtenir des
    positions réalistes et non terminées.

    Jouer de vraies parties (plutôt que tirer des plateaux au hasard) garantit
    que chaque position respecte les règles du jeu (conservation des graines,
    famine, etc.), ce qui est indispensable pour un test de non-régression sur
    la légalité des coups choisis par chaque joueur.
    """
    rng = random.Random(graine)
    positions: list[Game] = []
    while len(positions) < nombre:
        partie = Game()
        for _ in range(rng.randint(0, 40)):
            if partie.est_terminee:
                break
            partie.apply_move(rng.choice(partie.coups_legaux()))
        if not partie.est_terminee:
            positions.append(partie)
    return positions


@pytest.fixture(scope="module")
def positions_aleatoires() -> list[Game]:
    """500 positions de jeu non terminées, générées de façon reproductible."""
    return _generer_positions_aleatoires(NOMBRE_POSITIONS_TEST, graine=42)
