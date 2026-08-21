"""Tests de la configuration du logger applicatif."""

from pathlib import Path

from awale.logging_conf import NOM_LOGGER, configurer_logging


def test_configurer_logging_cree_le_fichier_et_le_dossier_parent(tmp_path: Path) -> None:
    fichier = tmp_path / "sous_dossier" / "awale.log"
    logger = configurer_logging("INFO", fichier)

    logger.info("message de test")

    assert fichier.exists()
    assert "message de test" in fichier.read_text(encoding="utf-8")


def test_configurer_logging_respecte_le_niveau_demande(tmp_path: Path) -> None:
    fichier = tmp_path / "awale.log"
    logger = configurer_logging("WARNING", fichier)

    logger.info("ne doit pas apparaître")
    logger.warning("doit apparaître")

    contenu = fichier.read_text(encoding="utf-8")
    assert "ne doit pas apparaître" not in contenu
    assert "doit apparaître" in contenu


def test_configurer_logging_est_idempotent(tmp_path: Path) -> None:
    fichier = tmp_path / "awale.log"
    configurer_logging("INFO", fichier)
    logger = configurer_logging("INFO", fichier)

    assert logger.name == NOM_LOGGER
    assert len(logger.handlers) == 1
