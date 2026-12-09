"""Agent SysOps : lit les alertes de l'IDS, les regroupe en incidents, les fait analyser par Claude et écrit un rapport."""

import argparse

from dotenv import load_dotenv

from agent.analyste import analyser, analyser_hors_ligne
from agent.incidents import regrouper
from agent.rapport import ecrire_rapport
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
    load_dotenv()  # charge ANTHROPIC_API_KEY depuis le fichier .env
    parser = argparse.ArgumentParser(description="Agent SysOps IA")
    parser.add_argument("--fichier", default="demo/alertes.jsonl", help="fichier d'alertes JSONL")
    parser.add_argument("--hors-ligne", action="store_true", help="analyse sans appeler Claude")
    parser.add_argument("--rapports", default="reports", help="dossier des rapports Markdown")
    args = parser.parse_args()

    alertes = lire_alertes(args.fichier)
    incidents = regrouper(alertes)
    print(f"{len(alertes)} alertes -> {len(incidents)} incident(s)")

    for incident in incidents:
        analyse = analyser_hors_ligne(incident) if args.hors_ligne else analyser(incident)
        afficher(incident, analyse)
        chemin = ecrire_rapport(incident, analyse, args.rapports)
        print(f"Rapport : {chemin}")


if __name__ == "__main__":
    main()