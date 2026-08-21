"""Table de transposition adressée par hachage de Zobrist.

Deux positions identiques peuvent être atteintes par des permutations de coups
différentes (transposition) : sans mémorisation, la recherche les réévaluerait
inutilement depuis zéro à chaque fois. Le hachage de Zobrist donne une clé
quasi unique pour indexer un cache de résultats de recherche déjà connus.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum, auto

from awale.core.board import GRAINES_TOTALES, NUM_CASES, Board, Joueur
from awale.core.rules import Coup

GRAINE_ZOBRIST_PAR_DEFAUT = 0xA5A5_1234_ABCD_EF01
"""Graine fixe du générateur : les nombres de Zobrist sont donc reproductibles
d'une exécution à l'autre, ce qui rend les tests déterministes."""


class TypeBorne(Enum):
    """Nature de la valeur mémorisée dans une entrée de la table.

    Indispensable pour réutiliser correctement une entrée coupée par
    l'élagage alpha-bêta, qui ne connaît généralement qu'une borne de la
    valeur réelle, pas sa valeur exacte.
    """

    EXACTE = auto()
    BORNE_INFERIEURE = auto()
    BORNE_SUPERIEURE = auto()


@dataclass(frozen=True, slots=True)
class EntreeTable:
    """Résultat de recherche mémorisé pour une position et une profondeur données."""

    profondeur: int
    valeur: float
    type_borne: TypeBorne
    meilleur_coup: Coup | None


class TableZobrist:
    """Génère et applique les nombres aléatoires servant à hacher une position.

    Un nombre par (case, nombre de graines possible dans cette case) plus un
    nombre par joueur au trait ; le hachage est le XOR des nombres
    correspondant au contenu réel du plateau.
    """

    def __init__(self, graine: int = GRAINE_ZOBRIST_PAR_DEFAUT) -> None:
        rng = random.Random(graine)
        self._table_cases = [
            [rng.getrandbits(64) for _ in range(GRAINES_TOTALES + 1)] for _ in range(NUM_CASES)
        ]
        self._table_joueur = {Joueur.SUD: rng.getrandbits(64), Joueur.NORD: rng.getrandbits(64)}

    def hacher(self, plateau: Board, joueur_au_trait: Joueur) -> int:
        """Empreinte de `plateau` avec `joueur_au_trait`, par XOR des nombres associés."""
        empreinte = self._table_joueur[joueur_au_trait]
        for case, graines in enumerate(plateau.pits):
            empreinte ^= self._table_cases[case][graines]
        return empreinte


class TableTransposition:
    """Cache position -> résultat de recherche, indexé par hachage de Zobrist.

    Compte ses propres accès (`acces_reussis`/`acces_totaux`) pour que le
    benchmark (phase 5) puisse mesurer son taux de succès sans instrumenter
    le moteur de recherche lui-même.
    """

    def __init__(self) -> None:
        self._entrees: dict[int, EntreeTable] = {}
        self.acces_reussis = 0
        self.acces_totaux = 0

    def recuperer(self, empreinte: int) -> EntreeTable | None:
        self.acces_totaux += 1
        entree = self._entrees.get(empreinte)
        if entree is not None:
            self.acces_reussis += 1
        return entree

    def enregistrer(self, empreinte: int, entree: EntreeTable) -> None:
        self._entrees[empreinte] = entree

    @property
    def taux_succes(self) -> float:
        """Proportion des appels à `recuperer` ayant trouvé une entrée existante."""
        return self.acces_reussis / self.acces_totaux if self.acces_totaux else 0.0

    def __len__(self) -> int:
        return len(self._entrees)
