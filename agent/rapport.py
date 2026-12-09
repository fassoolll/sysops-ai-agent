"""Écrit le rapport d'un incident en Markdown dans le dossier reports/."""

from datetime import datetime
from pathlib import Path


def nom_fichier(incident):
    """Exemple : incident_20261209-1430_192-168-50-42.md"""
    horodatage = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"incident_{horodatage}_{incident.ip.replace('.', '-').replace(':', '-')}.md"


def generer_markdown(incident, analyse):
    lignes = [
        f"# Incident {incident.ip} — {analyse['type_attaque']}",
        "",
        "| Champ | Valeur |",
        "|---|---|",
        f"| IP source | `{incident.ip}` |",
        f"| Appareil(s) visé(s) | {', '.join(sorted({a.get('device', '?') for a in incident.alertes}))} |",
        f"| Période | {incident.debut} → {incident.fin} |",
        f"| Alertes | {len(incident.alertes)} ({', '.join(incident.types)}) |",
        f"| Niveau IDS | {incident.gravite} |",
        f"| Gravité (analyse) | **{analyse['gravite']}** |",
        "",
        "## Résumé",
        "",
        analyse["resume"],
        "",
        f"_Justification de la gravité : {analyse['justification']}_",
        "",
        "## Actions proposées",
        "",
        "> Aucune commande n'a été exécutée. Chaque action doit être validée par un administrateur.",
        "",
    ]
    for i, action in enumerate(analyse["actions"], start=1):
        lignes.append(f"### {i}. {action['description']}")
        lignes.append("")
        if action.get("commande"):
            lignes += ["```bash", action["commande"], "```", ""]
        if action.get("risque"):
            lignes += [f"**Risque :** {action['risque']}", ""]
    lignes += [
        "## Vérification",
        "",
        analyse["verification"],
        "",
        "## Alertes brutes de l'IDS",
        "",
        "| Horodatage | Appareil | Type | Niveau | Message |",
        "|---|---|---|---|---|",
    ]
    for a in incident.alertes:
        lignes.append(f"| {a['timestamp']} | {a.get('device', '?')} | {a['type']} | "
                      f"{a['severity']} | {a.get('message', '')} |")
    return "\n".join(lignes) + "\n"


def ecrire_rapport(incident, analyse, dossier="reports"):
    """Écrit le rapport et renvoie son chemin."""
    chemin = Path(dossier) / nom_fichier(incident)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(generer_markdown(incident, analyse), encoding="utf-8")
    return chemin