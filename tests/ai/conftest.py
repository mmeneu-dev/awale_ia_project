"""Fixtures partagées pour les tests de la hiérarchie de joueurs."""

from __future__ import annotations

import random

import pytest

from awale.benchmark.tournament import position_aleatoire_non_terminee
from awale.core.game import Game

NOMBRE_POSITIONS_TEST = 500


@pytest.fixture(scope="module")
def positions_aleatoires() -> list[Game]:
    """500 positions de jeu non terminées, générées de façon reproductible.

    Réutilise `position_aleatoire_non_terminee` (module benchmark) plutôt que
    de dupliquer la même logique de partie aléatoire ici.
    """
    rng = random.Random(42)
    return [position_aleatoire_non_terminee(rng) for _ in range(NOMBRE_POSITIONS_TEST)]
