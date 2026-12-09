from agent.analyste import analyser_hors_ligne
from agent.incidents import Incident
from agent.rapport import ecrire_rapport, generer_markdown

ALERTE = {"timestamp": "2026-12-09T10:00:00+00:00", "ip": "10.0.0.1", "device": "sas",
          "severity": "CRITICAL", "type": "BRUTE_FORCE", "message": "5 failures"}


def incident_test():
    return Incident(ip="10.0.0.1", alertes=[ALERTE])


def test_markdown_contient_les_sections():
    incident = incident_test()
    texte = generer_markdown(incident, analyser_hors_ligne(incident))
    for section in ("# Incident 10.0.0.1", "## Résumé", "## Actions proposées",
                    "## Vérification", "## Alertes brutes"):
        assert section in texte
    assert "iptables" in texte


def test_rapport_ecrit_dans_le_dossier(tmp_path):
    incident = incident_test()
    chemin = ecrire_rapport(incident, analyser_hors_ligne(incident), dossier=tmp_path)
    assert chemin.exists()
    assert chemin.name.endswith("10-0-0-1.md")