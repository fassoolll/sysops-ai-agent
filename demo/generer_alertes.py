"""Génère des alertes de démo au format de l'IDS du workshop (py/ids.py)."""

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


def alerte(moment, device, ip, severity, type_, message):
    return {
        "timestamp": moment.isoformat(),
        "device": device,
        "ip": ip,
        "severity": severity,
        "type": type_,
        "message": message,
        "resolved": False,
    }


def scenario():
    t = datetime.now(timezone.utc)
    alertes = []
    # 1. Brute force sur le capteur du sas
    for i in range(3):
        alertes.append(alerte(t + timedelta(seconds=20 * i), "sas", "192.168.50.42",
                              "CRITICAL", "BRUTE_FORCE",
                              "5 authentication failures for admin within 60s"))
    # 2. Scan de ports sur la salle serveur, puis commande suspecte
    alertes.append(alerte(t + timedelta(seconds=90), "salle-serveur", "192.168.50.66",
                          "CRITICAL", "PORT_SCAN",
                          "Probes against 12 ports from 192.168.50.66 within 30s"))
    alertes.append(alerte(t + timedelta(seconds=150), "salle-serveur", "192.168.50.66",
                          "WARN", "SUSPICIOUS_PAYLOAD",
                          "Suspicious command or payload pattern detected"))
    return alertes


if __name__ == "__main__":
    sortie = Path(sys.argv[1] if len(sys.argv) > 1 else "demo/alertes.jsonl")
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with sortie.open("w", encoding="utf-8") as f:
        for a in scenario():
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    print(f"{len(scenario())} alertes écrites dans {sortie}")