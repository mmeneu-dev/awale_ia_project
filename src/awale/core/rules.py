"""Règles pures de l'Awalé : semis, captures en chaîne, légalité des coups.

Ce module ne connaît ni tour de jeu ni historique : il transforme un `Board`
en un autre `Board`, sans effet de bord. Cette séparation permet de tester
chaque règle isolément (voir tests/core/test_rules.py) et de la réutiliser
telle quelle dans le moteur de recherche de l'IA (phase 3), qui a besoin
d'appliquer des millions de coups sur des positions hypothétiques.
"""

from __future__ import annotations

from dataclasses import dataclass

from awale.core.board import NUM_CASES, Board, Joueur, cases_du_joueur, proprietaire_case
from awale.core.exceptions import CoupIllegalError

Coup = int
"""Un coup est entièrement décrit par l'indice de la case jouée (0-11) : la
règle de semis détermine seule où les graines atterrissent, il n'y a donc pas
de case de destination à préciser."""


@dataclass(frozen=True, slots=True)
class ResultatCoup:
    """Conséquence de l'application d'un coup : nouveau plateau et captures."""

    plateau: Board
    cases_capturees: tuple[int, ...]
    graines_capturees: int
    grand_chelem_evite: bool


class Rules:
    """Regroupe les règles du jeu sous forme de fonctions statiques et pures."""

    @staticmethod
    def coups_legaux(plateau: Board, joueur: Joueur) -> list[Coup]:
        """Liste les cases que `joueur` peut jouer, règle de famine incluse.

        Un coup n'est légal que si la case appartient au joueur et n'est pas
        vide. Si l'adversaire n'a plus aucune graine sur le plateau, la règle
        de famine restreint encore la liste : seuls les coups qui déposeraient
        au moins une graine chez l'adversaire (une fois captures appliquées)
        restent autorisés, pour éviter de le laisser sans coup possible.
        """
        candidats = [case for case in cases_du_joueur(joueur) if plateau.pits[case] > 0]
        if plateau.total_graines_de(joueur.adversaire) > 0:
            return candidats
        return [case for case in candidats if Rules._nourrit_adversaire(plateau, joueur, case)]

    @staticmethod
    def _nourrit_adversaire(plateau: Board, joueur: Joueur, case: Coup) -> bool:
        resultat = Rules.jouer_coup(plateau, joueur, case)
        return resultat.plateau.total_graines_de(joueur.adversaire) > 0

    @staticmethod
    def jouer_coup(plateau: Board, joueur: Joueur, case: Coup) -> ResultatCoup:
        """Applique le semis d'une case puis les captures en chaîne éventuelles.

        Ne vérifie pas la règle de famine (c'est le rôle de `coups_legaux`) :
        cette méthode se contente de la mécanique (case propriétaire, non vide),
        pour rester utilisable telle quelle par `coups_legaux` lui-même en
        simulation, et par le moteur de recherche de l'IA sur des coups déjà
        filtrés comme légaux.
        """
        if case not in cases_du_joueur(joueur):
            raise CoupIllegalError(f"La case {case} n'appartient pas à {joueur.name}.")
        if plateau.pits[case] == 0:
            raise CoupIllegalError(f"La case {case} est vide, aucun coup possible.")

        pits_apres_semis, derniere_case = Rules._semer(plateau.pits, case)
        pits_finaux, cases_capturees, graines_capturees, chelem_evite = Rules._appliquer_captures(
            pits_apres_semis, joueur, derniere_case
        )

        score_sud = plateau.score_sud + (graines_capturees if joueur is Joueur.SUD else 0)
        score_nord = plateau.score_nord + (graines_capturees if joueur is Joueur.NORD else 0)
        nouveau_plateau = Board(pits=pits_finaux, score_sud=score_sud, score_nord=score_nord)
        return ResultatCoup(
            plateau=nouveau_plateau,
            cases_capturees=cases_capturees,
            graines_capturees=graines_capturees,
            grand_chelem_evite=chelem_evite,
        )

    @staticmethod
    def _semer(pits: tuple[int, ...], case: Coup) -> tuple[tuple[int, ...], int]:
        """Distribue une à une les graines de `case` dans le sens antihoraire.

        Si la case contenait 12 graines ou plus, elle serait retraversée en
        cours de semis : on la saute alors pour qu'elle reste vide, conformément
        à la règle du jeu.
        """
        graines = pits[case]
        sauter_case_depart = graines >= NUM_CASES
        nouvelles_cases = list(pits)
        nouvelles_cases[case] = 0

        position = case
        derniere_case = case
        restantes = graines
        while restantes > 0:
            position = (position + 1) % NUM_CASES
            if position == case and sauter_case_depart:
                continue
            nouvelles_cases[position] += 1
            restantes -= 1
            derniere_case = position

        return tuple(nouvelles_cases), derniere_case

    @staticmethod
    def _appliquer_captures(
        pits: tuple[int, ...], joueur: Joueur, derniere_case: int
    ) -> tuple[tuple[int, ...], tuple[int, ...], int, bool]:
        """Capture en remontant depuis `derniere_case` tant que les cases
        adverses traversées contiennent 2 ou 3 graines.

        Applique aussi la règle du grand chelem : si la chaîne capturée
        représente la totalité des graines encore présentes chez l'adversaire,
        la capture est annulée (les graines restent sur le plateau) mais le
        coup reste légal.
        """
        adversaire = joueur.adversaire
        if proprietaire_case(derniere_case) is not adversaire:
            return pits, (), 0, False

        cases_capturees: list[int] = []
        position = derniere_case
        while position >= 0 and proprietaire_case(position) is adversaire and pits[position] in (2, 3):
            cases_capturees.append(position)
            position -= 1

        if not cases_capturees:
            return pits, (), 0, False

        total_camp_adverse = sum(pits[c] for c in cases_du_joueur(adversaire))
        total_capture = sum(pits[c] for c in cases_capturees)
        if total_capture == total_camp_adverse:
            return pits, (), 0, True

        pits_finaux = list(pits)
        for c in cases_capturees:
            pits_finaux[c] = 0
        return tuple(pits_finaux), tuple(cases_capturees), total_capture, False
