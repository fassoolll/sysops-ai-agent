"""Analyse d'un incident par Claude : résumé, gravité et remédiation proposée."""

import json
import os

MODELE = os.getenv("CLAUDE_MODELE", "claude-sonnet-5-5")

PROMPT_SYSTEME = """Tu es un analyste SOC (centre de sécurité) pour un réseau IoT de Raspberry Pi.
On te donne un incident : des alertes d'un IDS venant d'une même adresse IP.

Ta mission : analyser l'incident et PROPOSER une remédiation. Tu n'exécutes jamais rien :
un administrateur humain validera chaque commande.

Réponds UNIQUEMENT avec un objet JSON valide, sans texte autour, de cette forme :
{
  "resume": "2 phrases maximum sur ce qui s'est passé",
  "type_attaque": "nom court de l'attaque",
  "gravite": "FAIBLE | MOYENNE | HAUTE | CRITIQUE",
  "justification": "pourquoi cette gravité, en 1 phrase",
  "actions": [
    {"description": "ce que fait l'action", "commande": "commande Linux exacte ou vide", "risque": "effet de bord possible"}
  ],
  "verification": "comment vérifier que la remédiation a marché"
}

Règles :
- Réponds en français.
- 3 actions maximum, de la plus urgente à la moins urgente.
- Commandes pour Debian / Raspberry Pi OS (iptables, ufw, journalctl, ss...).
- Ne propose jamais de commande destructrice (rm, suppression de données, arrêt de tout le réseau).
- Si les alertes ne suffisent pas pour conclure, dis-le dans "justification"."""


def construire_message(incident):
    """Texte envoyé à Claude : l'incident et ses alertes brutes."""
    return (
        f"Incident venant de l'IP {incident.ip}\n"
        f"Période : {incident.debut} -> {incident.fin}\n"
        f"Nombre d'alertes : {len(incident.alertes)}\n\n"
        "Alertes de l'IDS (JSON) :\n"
        + json.dumps(incident.alertes, ensure_ascii=False, indent=2)
    )


def lire_json(texte):
    """Extrait l'objet JSON de la réponse, même si Claude l'a entouré de ```json."""
    debut, fin = texte.find("{"), texte.rfind("}")
    if debut == -1 or fin == -1:
        raise ValueError(f"Pas de JSON dans la réponse : {texte[:200]}")
    return json.loads(texte[debut:fin + 1])


def analyser(incident, client=None):
    """Envoie l'incident à Claude et renvoie son analyse (un dictionnaire)."""
    if client is None:
        import anthropic  # importé ici : le mode hors ligne n'en a pas besoin
        client = anthropic.Anthropic()  # lit la clé dans ANTHROPIC_API_KEY
    reponse = client.messages.create(
        model=MODELE,
        max_tokens=1500,
        system=PROMPT_SYSTEME,
        messages=[{"role": "user", "content": construire_message(incident)}],
    )
    texte = "".join(bloc.text for bloc in reponse.content if bloc.type == "text")
    return lire_json(texte)


def analyser_hors_ligne(incident):
    """Analyse simple sans IA, pour tester sans clé API (CI, démo)."""
    return {
        "resume": f"{len(incident.alertes)} alerte(s) {', '.join(incident.types)} depuis {incident.ip}.",
        "type_attaque": " + ".join(incident.types),
        "gravite": "HAUTE" if incident.gravite == "CRITICAL" else "MOYENNE",
        "justification": "Mode hors ligne : gravité déduite du niveau des alertes, sans analyse IA.",
        "actions": [{"description": f"Bloquer temporairement {incident.ip}",
                     "commande": f"sudo iptables -I INPUT -s {incident.ip} -j DROP",
                     "risque": "Bloque aussi un appareil légitime si l'IP est partagée"}],
        "verification": f"sudo iptables -L INPUT -n | grep {incident.ip}",
    }