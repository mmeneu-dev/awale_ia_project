"""Joueur piloté par négamax alpha-bêta, approfondi itérativement sous contrainte de temps."""

from __future__ import annotations

import time
from dataclasses import dataclass

from awale.ai.base import Player
from awale.ai.evaluation import Ponderations, evaluer
from awale.ai.search import ResultatRecherche, negamax_alpha_beta
from awale.ai.transposition import TableTransposition, TableZobrist
from awale.core.board import Board, Joueur
from awale.core.exceptions import CoupIllegalError
from awale.core.game import Game
from awale.core.rules import Coup

PROFONDEUR_MAX_PAR_DEFAUT = 8
TEMPS_MAX_PAR_DEFAUT_SECONDES = 2.0


@dataclass
class StatistiquesRecherche:
    """Bilan de la dernière réflexion de l'IA, affiché par la CLI (phase 4)."""

    profondeur_atteinte: int = 0
    noeuds_explores: int = 0
    temps_ecoule_secondes: float = 0.0


class MinimaxPlayer(Player):
    """IA de recherche : approfondissement itératif d'un négamax alpha-bêta
    avec table de transposition, jusqu'à épuisement du temps imparti ou de la
    profondeur maximale.

    L'approfondissement itératif (plutôt qu'une recherche directe à profondeur
    fixe) garantit de toujours disposer d'un coup jouable même si le temps
    imparti interrompt l'exploration en cours de route : le résultat d'une
    profondeur achevée remplace toujours celui de la précédente, jamais
    l'inverse. Limite connue : le temps n'est vérifié qu'entre deux
    profondeurs, jamais pendant l'exploration d'une profondeur elle-même, qui
    peut donc légèrement dépasser `temps_max_secondes`.
    """

    def __init__(
        self,
        nom: str = "Minimax",
        profondeur_max: int = PROFONDEUR_MAX_PAR_DEFAUT,
        temps_max_secondes: float = TEMPS_MAX_PAR_DEFAUT_SECONDES,
        ponderations: Ponderations | None = None,
    ) -> None:
        if profondeur_max < 1:
            raise ValueError("profondeur_max doit être au moins 1.")
        super().__init__(nom)
        self._profondeur_max = profondeur_max
        self._temps_max_secondes = temps_max_secondes
        self._ponderations = ponderations or Ponderations()
        self._table = TableTransposition()
        self._zobrist = TableZobrist()
        self.derniere_recherche = StatistiquesRecherche()

    def choose_move(self, game: Game) -> Coup:
        if game.est_terminee:
            raise CoupIllegalError("Aucun coup légal disponible.")

        debut = time.monotonic()
        resultat: ResultatRecherche | None = None
        profondeur_atteinte = 0
        for profondeur in range(1, self._profondeur_max + 1):
            if profondeur > 1 and time.monotonic() - debut >= self._temps_max_secondes:
                break
            resultat = negamax_alpha_beta(
                game, profondeur, self._evaluer_position, table=self._table, zobrist=self._zobrist
            )
            profondeur_atteinte = profondeur

        assert resultat is not None and resultat.meilleur_coup is not None
        self.derniere_recherche = StatistiquesRecherche(
            profondeur_atteinte=profondeur_atteinte,
            noeuds_explores=resultat.noeuds_explores,
            temps_ecoule_secondes=time.monotonic() - debut,
        )
        self._enregistrer_coup()
        return resultat.meilleur_coup

    def _evaluer_position(self, plateau: Board, joueur: Joueur) -> float:
        return evaluer(plateau, joueur, self._ponderations)
