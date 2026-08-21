"""Vérifie que le squelette du projet est correctement installé et importable."""

import awale


def test_package_version_defined() -> None:
    """Le package doit exposer un numéro de version, signe d'un packaging fonctionnel."""
    assert awale.__version__ == "0.1.0"
