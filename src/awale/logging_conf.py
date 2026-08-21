"""Configuration du logging applicatif : fichier `logs/awale.log`, niveau configurable."""

from __future__ import annotations

import logging
from pathlib import Path

NOM_LOGGER = "awale"


def configurer_logging(niveau: str = "INFO", fichier: Path | None = None) -> logging.Logger:
    """Configure et renvoie le logger `awale`.

    Un logger nommé (plutôt que le logger racine) évite d'interférer avec la
    configuration de logging d'un éventuel appelant externe (tests, notebook).
    Rappeler cette fonction remplace les gestionnaires existants plutôt que de
    les empiler, pour rester idempotent si la CLI est invoquée plusieurs fois
    dans le même processus (tests inclus).
    """
    logger = logging.getLogger(NOM_LOGGER)
    logger.setLevel(niveau)
    logger.handlers.clear()

    if fichier is not None:
        fichier.parent.mkdir(parents=True, exist_ok=True)
        gestionnaire = logging.FileHandler(fichier, encoding="utf-8")
        gestionnaire.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
        logger.addHandler(gestionnaire)

    return logger
