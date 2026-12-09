import json
from types import SimpleNamespace

from agent.analyste import analyser, analyser_hors_ligne, construire_message, lire_json
from agent.incidents import Incident

ALERTE = {"timestamp": "2026-12-09T10:00:00+00:00", "ip": "10.0.0.1", "device": "sas",
          "severity": "CRITICAL", "type": "BRUTE_FORCE", "message": "5 failures"}

ANALYSE = {"resume": "Brute force.", "type_attaque": "Brute force", "gravite": "HAUTE",
           "justification": "5 échecs.", "actions": [], "verification": "journalctl"}


class FauxClient:
    """Remplace l'API de Claude dans les tests : pas de réseau, pas de clé, pas de coût."""

    def __init__(self, texte):
        self.messages = self
        self.texte = texte
        self.appel = None

    def create(self, **kwargs):
        self.appel = kwargs
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=self.texte)])


def test_message_contient_ip_et_alertes():
    message = construire_message(Incident(ip="10.0.0.1", alertes=[ALERTE]))
    assert "10.0.0.1" in message and "BRUTE_FORCE" in message


def test_lire_json_avec_balises_markdown():
    assert lire_json("```json\n" + json.dumps(ANALYSE) + "\n```")["gravite"] == "HAUTE"


def test_analyser_utilise_le_client():
    client = FauxClient(json.dumps(ANALYSE))
    analyse = analyser(Incident(ip="10.0.0.1", alertes=[ALERTE]), client=client)
    assert analyse["type_attaque"] == "Brute force"
    assert "10.0.0.1" in client.appel["messages"][0]["content"]


def test_hors_ligne_propose_un_blocage():
    analyse = analyser_hors_ligne(Incident(ip="10.0.0.1", alertes=[ALERTE]))
    assert "10.0.0.1" in analyse["actions"][0]["commande"]