"""Agent SysOps : lit les alertes de l'IDS et les regroupe en incidents."""

import argparse

from agent.incidents import regrouper
from agent.sources import lire_alertes


def main():
    parser = argparse.ArgumentParser(description="Agent SysOps IA")
    parser.add_argument("--fichier", default="demo/alertes.jsonl", help="fichier d'alertes JSONL")
    args = parser.parse_args()

    alertes = lire_alertes(args.fichier)
    incidents = regrouper(alertes)
    print(f"{len(alertes)} alertes -> {len(incidents)} incident(s)")
    for inc in incidents:
        print(f"- {inc.ip} | {inc.gravite} | {', '.join(inc.types)} | {len(inc.alertes)} alerte(s)")


if __name__ == "__main__":
    main()