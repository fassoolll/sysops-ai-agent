"""Agent SysOps : lit les alertes de l'IDS, les regroupe en incidents et les fait analyser par Claude."""

import argparse

from dotenv import load_dotenv

from agent.analyste import analyser, analyser_hors_ligne
from agent.incidents import regrouper
from agent.sources import lire_alertes


def afficher(incident, analyse):
    print(f"\n=== Incident {incident.ip} ({incident.gravite}) ===")
    print(f"Type     : {analyse['type_attaque']}")
    print(f"Gravité  : {analyse['gravite']} — {analyse['justification']}")
    print(f"Résumé   : {analyse['resume']}")
    print("Actions proposées (à valider par un humain) :")
    for i, action in enumerate(analyse["actions"], start=1):
        print(f"  {i}. {action['description']}")
        if action.get("commande"):
            print(f"     $ {action['commande']}")
        print(f"     Risque : {action.get('risque', '')}")
    print(f"Vérification : {analyse['verification']}")


def main():
    load_dotenv()  # charge ANTHROPIC_API_KEY depuis le