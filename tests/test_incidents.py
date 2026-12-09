from agent.incidents import regrouper


def alerte(ip, heure, severity="WARN", type_="PORT_SCAN"):
    return {"timestamp": f"2026-12-09T{heure}+00:00", "ip": ip,
            "severity": severity, "type": type_, "device": "sas", "message": "test"}


def test_meme_ip_proche_un_seul_incident():
    incidents = regrouper([alerte("10.0.0.1", "10:00:00"), alerte("10.0.0.1", "10:02:00")])
    assert len(incidents) == 1
    assert len(incidents[0].alertes) == 2


def test_deux_ip_deux_incidents():
    incidents = regrouper([alerte("10.0.0.1", "10:00:00"), alerte("10.0.0.2", "10:00:30")])
    assert len(incidents) == 2


def test_meme_ip_trop_espacee_deux_incidents():
    incidents = regrouper([alerte("10.0.0.1", "10:00:00"), alerte("10.0.0.1", "10:30:00")])
    assert len(incidents) == 2


def test_gravite_critical_si_une_alerte_critical():
    incidents = regrouper([alerte("10.0.0.1", "10:00:00"),
                           alerte("10.0.0.1", "10:01:00", severity="CRITICAL")])
    assert incidents[0].gravite == "CRITICAL"