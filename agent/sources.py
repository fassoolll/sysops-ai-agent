"""Lecture des alertes de l'IDS depuis un fichier JSON Lines (une alerte par ligne)."""

import json
from pathlib import Path

NIVEAUX_GARDES = {"WARN", "CRITICAL"}


def lire_alertes(chemin):
    """Renvoie la liste des alertes WARN et CRITICAL du fichier."""
    alertes = []
    for ligne in Path(chemin).read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if not ligne:
            continue
        try:
            alerte = json.loads(ligne)
        except json.JSONDecodeError:
            continue  # ligne abîmée : on l'ignore
        if isinstance(alerte, dict) and alerte.get("severity") in NIVEAUX_GARDES:
            alertes.append(alerte)
    return alertes