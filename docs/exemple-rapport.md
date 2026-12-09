# Incident 192.168.50.42 — Brute force d'authentification (compte admin)

| Champ | Valeur |
|---|---|
| IP source | `192.168.50.42` |
| Appareil(s) visé(s) | sas |
| Période | 2026-12-09T15:22:21.302533+00:00 → 2026-12-09T15:23:01.302533+00:00 |
| Alertes | 3 (BRUTE_FORCE) |
| Niveau IDS | CRITICAL |
| Gravité (analyse) | **HAUTE** |

## Résumé

L'IP 192.168.50.42 a généré 3 alertes de brute force en 40 secondes contre le compte « admin » sur l'équipement « sas », avec 5 échecs d'authentification par minute à chaque alerte. La répétition à intervalles réguliers (~20 s) suggère une tentative automatisée de devinette de mot de passe.

_Justification de la gravité : Les alertes IDS sont CRITICAL et répétées sur un compte privilégié, mais les logs ne montrent aucune authentification réussie ni le service ciblé (SSH, web, etc.), donc une compromission n'est pas confirmée ; la source est de plus une IP interne, ce qui peut indiquer une machine déjà compromise ou un script mal configuré._

## Actions proposées

> Aucune commande n'a été exécutée. Chaque action doit être validée par un administrateur.

### 1. Bloquer temporairement tout le trafic entrant depuis l'IP source 192.168.50.42 sur l'équipement concerné pour stopper la tentative de brute force.

```bash
sudo iptables -I INPUT 1 -s 192.168.50.42 -j DROP
```

**Risque :** Si cette IP appartient à un équipement ou un administrateur légitime (script de supervision mal configuré), il perdra l'accès à l'équipement. La règle n'est pas persistante après redémarrage.

### 2. Vérifier dans les logs d'authentification si l'une des tentatives depuis cette IP a réussi (connexion acceptée pour admin) et identifier le service ciblé.

```bash
sudo journalctl -u ssh --since '2026-12-09 15:00' | grep -E '192.168.50.42|Accepted|Failed' | tail -n 50
```

**Risque :** Aucun (lecture seule). Si le service ciblé n'est pas SSH, adapter le nom de l'unité (ex. le service web ou l'application d'authentification).

### 3. Identifier la machine source (connexions actives et entrée ARP) afin de l'isoler et de l'inspecter si elle est compromise.

```bash
ss -tnp | grep 192.168.50.42; ip neigh show | grep 192.168.50.42
```

**Risque :** Aucun (lecture seule). Les connexions peuvent déjà avoir disparu après le blocage de l'action 1.

## Vérification

Vérifier que la règle est active avec « sudo iptables -L INPUT -n -v --line-numbers » (compteur de paquets bloqués en hausse pour 192.168.50.42), que l'IDS ne génère plus de nouvelles alertes BRUTE_FORCE depuis cette IP, et que les logs d'authentification ne montrent aucun « Accepted » pour admin depuis cette source. Si une connexion réussie est trouvée, changer le mot de passe du compte admin et traiter l'équipement comme compromis.

## Alertes brutes de l'IDS

| Horodatage | Appareil | Type | Niveau | Message |
|---|---|---|---|---|
| 2026-12-09T15:22:21.302533+00:00 | sas | BRUTE_FORCE | CRITICAL | 5 authentication failures for admin within 60s |
| 2026-12-09T15:22:41.302533+00:00 | sas | BRUTE_FORCE | CRITICAL | 5 authentication failures for admin within 60s |
| 2026-12-09T15:23:01.302533+00:00 | sas | BRUTE_FORCE | CRITICAL | 5 authentication failures for admin within 60s |
