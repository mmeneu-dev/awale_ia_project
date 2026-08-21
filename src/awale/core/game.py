"""Orchestration d'une partie d'Awalé : tours, historique, fin de partie.

`Board` et `Rules` restent volontairement ignorants du déroulement d'une
partie (tour, historique, limite de coups) : c'est `Game` qui assemble ces
briques pures en une machine à états. Les méthodes `apply_move`/`undo_move`
gardent leur nom anglais (convention usuelle de la littérature des moteurs de
recherche de jeux — make/unmake move) tandis que le reste de l'API suit le
vocabulaire français du domaine.
"""

from __future__ import annotations

from collections import Counter
from enum import Enum, auto

from awale.core.board import NUM_CASES, SEUIL_VICTOIRE, Board, Joueur, cases_du_joueur
from awale.core.exceptions import (
    CoupIllegalError,
    HistoriqueVideError,
    IndexCaseInvalideError,
    PartieTermineeError,
)
from awale.core.rules import Coup, ResultatCoup, Rules

LIMITE_COUPS_PAR_DEFAUT = 200
SEUIL_REPETITION = 3
"""Nombre d'occurrences d'une même position (plateau + joueur au trait) à
partir duquel la partie est jugée cyclique et arrêtée d'office."""


class StatutPartie(Enum):
    """Cycle de vie d'une partie : en cours, ou terminée selon trois issues possibles."""

    EN_COURS = auto()
    VICTOIRE_SUD = auto()
    VICTOIRE_NORD = auto()
    EGALITE = auto()


_Signature = tuple[tuple[int, ...], Joueur]


class Game:
    """Machine à états d'une partie : applique des coups, gère l'historique.

    L'historique est une pile de plateaux successifs plutôt qu'un unique état
    mutable : `undo_move` redevient ainsi un simple dépilement en O(1), sans
    recalcul, ce qui est déterminant pour un algorithme de recherche qui
    applique et annule des millions de coups par seconde (phase 3).
    """

    def __init__(
        self,
        limite_coups: int = LIMITE_COUPS_PAR_DEFAUT,
        plateau_initial: Board | None = None,
        joueur_initial: Joueur = Joueur.SUD,
    ) -> None:
        self._plateaux: list[Board] = [plateau_initial or Board.initial()]
        self._joueurs_ayant_joue: list[Joueur] = []
        self._joueur_courant = joueur_initial
        self._limite_coups = limite_coups
        self._compteur_positions: Counter[_Signature] = Counter()
        self._scores_finaux: tuple[int, int] | None = None
        self._statut = StatutPartie.EN_COURS
        self._compteur_positions[self._signature_actuelle()] += 1
        self._mettre_a_jour_statut()

    @property
    def plateau(self) -> Board:
        """Plateau courant (sommet de la pile d'historique)."""
        return self._plateaux[-1]

    @property
    def joueur_courant(self) -> Joueur:
        return self._joueur_courant

    @property
    def statut(self) -> StatutPartie:
        return self._statut

    @property
    def est_terminee(self) -> bool:
        return self._statut is not StatutPartie.EN_COURS

    @property
    def gagnant(self) -> Joueur | None:
        """Camp vainqueur, ou None si partie en cours ou nulle."""
        if self._statut is StatutPartie.VICTOIRE_SUD:
            return Joueur.SUD
        if self._statut is StatutPartie.VICTOIRE_NORD:
            return Joueur.NORD
        return None

    @property
    def scores(self) -> tuple[int, int]:
        """Scores (sud, nord), y compris l'attribution des graines restantes
        si la partie s'est terminée par famine, limite de coups ou répétition."""
        if self._scores_finaux is not None:
            return self._scores_finaux
        return (self.plateau.score_sud, self.plateau.score_nord)

    @property
    def nombre_coups_joues(self) -> int:
        return len(self._joueurs_ayant_joue)

    @property
    def limite_coups(self) -> int:
        return self._limite_coups

    def coups_legaux(self) -> list[Coup]:
        """Coups jouables par le joueur au trait, règle de famine incluse."""
        return Rules.coups_legaux(self.plateau, self._joueur_courant)

    def apply_move(self, case: Coup) -> ResultatCoup:
        """Joue `case` pour le joueur au trait et fait avancer la partie.

        Lève `PartieTermineeError` si la partie est déjà finie, ou
        `CoupIllegalError`/`IndexCaseInvalideError` si le coup n'est pas
        autorisé, afin qu'un appelant (CLI ou IA) ne puisse jamais faire
        progresser une partie dans un état incohérent.
        """
        if self.est_terminee:
            raise PartieTermineeError("La partie est terminée, aucun coup n'est plus possible.")
        if not (0 <= case < NUM_CASES):
            raise IndexCaseInvalideError(f"Case {case} hors de l'intervalle [0, {NUM_CASES - 1}].")
        if case not in self.coups_legaux():
            raise CoupIllegalError(f"Le coup {case} n'est pas légal pour {self._joueur_courant.name}.")

        resultat = Rules.jouer_coup(self.plateau, self._joueur_courant, case)
        self._plateaux.append(resultat.plateau)
        self._joueurs_ayant_joue.append(self._joueur_courant)
        self._joueur_courant = self._joueur_courant.adversaire
        self._compteur_positions[self._signature_actuelle()] += 1
        self._mettre_a_jour_statut()
        return resultat

    def undo_move(self) -> None:
        """Annule le dernier coup joué, restaurant exactement l'état précédent."""
        if not self._joueurs_ayant_joue:
            raise HistoriqueVideError("Aucun coup à annuler.")

        self._compteur_positions[self._signature_actuelle()] -= 1
        self._plateaux.pop()
        self._joueur_courant = self._joueurs_ayant_joue.pop()
        self._scores_finaux = None
        self._mettre_a_jour_statut()

    def _signature_actuelle(self) -> _Signature:
        return (self.plateau.pits, self._joueur_courant)

    def _mettre_a_jour_statut(self) -> None:
        plateau = self.plateau
        if plateau.score_sud >= SEUIL_VICTOIRE:
            self._statut = StatutPartie.VICTOIRE_SUD
        elif plateau.score_nord >= SEUIL_VICTOIRE:
            self._statut = StatutPartie.VICTOIRE_NORD
        elif plateau.score_sud == 24 and plateau.score_nord == 24:
            self._statut = StatutPartie.EGALITE
        elif not Rules.coups_legaux(plateau, self._joueur_courant):
            self._terminer_par_attribution()
        elif self.nombre_coups_joues >= self._limite_coups or self._position_repetee():
            self._terminer_par_attribution()
        else:
            self._statut = StatutPartie.EN_COURS

    def _position_repetee(self) -> bool:
        return self._compteur_positions[self._signature_actuelle()] >= SEUIL_REPETITION

    def _terminer_par_attribution(self) -> None:
        """Attribue à chaque camp les graines restant sur le plateau.

        Couvre à la fois la règle de famine (l'adversaire ne peut plus être
        nourri : le joueur en possession des graines restantes les capture)
        et les fins de partie forcées (limite de coups, position cyclique) :
        dans les deux cas, les graines encore en jeu reviennent à leur camp.
        """
        plateau = self.plateau
        score_sud = plateau.score_sud + sum(plateau.pits[c] for c in cases_du_joueur(Joueur.SUD))
        score_nord = plateau.score_nord + sum(plateau.pits[c] for c in cases_du_joueur(Joueur.NORD))
        self._scores_finaux = (score_sud, score_nord)
        if score_sud > score_nord:
            self._statut = StatutPartie.VICTOIRE_SUD
        elif score_nord > score_sud:
            self._statut = StatutPartie.VICTOIRE_NORD
        else:
            self._statut = StatutPartie.EGALITE
