"""Regroupe les alertes d'une même IP en incidents."""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Incident:
    ip: str
    alertes: list = field(default_factory=list)

    @property
    def debut(self):
        return self.alertes[0]["timestamp"]

    @property
    def fin(self):
        return self.alertes[-1]["timestamp"]

    @property
    def gravite(self):
        niveaux = {a["severity"] for a in self.alertes}
        return "CRITICAL" if "CRITICAL" in niveaux else "WARN"

    @property
    def types(self):
        return sorted({a["type"] for a in self.alertes})


def _date(alerte):
    return datetime.fromisoformat(alerte["timestamp"].replace("Z", "+00:00"))


def regrouper(alertes, fenetre_s=300):
    """Une IP = un incident, tant que deux alertes sont espacées de moins de fenetre_s secondes."""
    incidents = []
    en_cours = {}  # ip -> incident ouvert
    for alerte in sorted(alertes, key=_date):
        ip = alerte.get("ip", "inconnue")
        incident = en_cours.get(ip)
        if incident and (_date(alerte) - _date(incident.alertes[-1])).total_seconds() <= fenetre_s:
            incident.alertes.append(alerte)
        else:
            incident = Incident(ip=ip, alertes=[alerte])
            en_cours[ip] = incident
            incidents.append(incident)
    return incidents