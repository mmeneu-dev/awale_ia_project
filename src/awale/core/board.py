"""Représentation immuable du plateau d'Awalé.

Le plateau est une donnée pure (dataclass gelée) : toute évolution de partie
produit un nouveau `Board` plutôt que de modifier l'existant. Cette immutabilité
garantit qu'une IA peut explorer des milliers de variantes de coups pendant sa
recherche sans jamais risquer de corrompre l'état de la partie réellement en cours.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto

NUM_CASES = 12
GRAINES_PAR_CASE_INITIALE = 4
GRAINES_TOTALES = NUM_CASES * GRAINES_PAR_CASE_INITIALE
SEUIL_VICTOIRE = 25


class Joueur(Enum):
    """Les deux camps de l'Awalé, chacun propriétaire de 6 cases contiguës."""

    SUD = auto()
    NORD = auto()

    @property
    def adversaire(self) -> "Joueur":
        """Renvoie l'autre camp, pratique pour alterner les tours et cibler les captures."""
        return Joueur.NORD if self is Joueur.SUD else Joueur.SUD


def cases_du_joueur(joueur: Joueur) -> range:
    """Indices des 6 cases appartenant à `joueur` (0-5 pour Sud, 6-11 pour Nord)."""
    return range(0, 6) if joueur is Joueur.SUD else range(6, 12)


def proprietaire_case(case: int) -> Joueur:
    """Détermine à quel camp appartient une case, à partir de son seul indice."""
    return Joueur.SUD if case < 6 else Joueur.NORD


@dataclass(frozen=True, slots=True)
class Board:
    """État instantané du plateau : graines par case et graines déjà capturées.

    Les captures ne sont jamais retirées du score : `score_sud`/`score_nord`
    ne font que croître au fil de la partie, ce qui simplifie la détection de
    victoire (seuil atteint) et la reproductibilité des tests.
    """

    pits: tuple[int, ...]
    score_sud: int = 0
    score_nord: int = 0

    @staticmethod
    def initial() -> "Board":
        """Plateau de départ standard : 4 graines dans chacune des 12 cases."""
        return Board(pits=(GRAINES_PAR_CASE_INITIALE,) * NUM_CASES)

    def total_graines_de(self, joueur: Joueur) -> int:
        """Somme des graines actuellement présentes dans les cases de `joueur`.

        Sert à la fois à la règle de famine (l'adversaire a-t-il au moins une
        graine ?) et à la détection du grand chelem (un coup viderait-il tout
        le camp adverse ?).
        """
        return sum(self.pits[case] for case in cases_du_joueur(joueur))
