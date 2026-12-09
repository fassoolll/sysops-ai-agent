# SysOps AI Agent

[![Tests](https://github.com/fassoolll/sysops-ai-agent/actions/workflows/tests.yml/badge.svg)](https://github.com/fassoolll/sysops-ai-agent/actions/workflows/tests.yml)
[![Revue de code par Claude](https://github.com/fassoolll/sysops-ai-agent/actions/workflows/claude-review.yml/badge.svg)](https://github.com/fassoolll/sysops-ai-agent/actions/workflows/claude-review.yml)

Agent IA qui analyse les alertes d'un IDS (système de détection d'intrusion), les regroupe en incidents et **propose** une remédiation, validée ensuite par un administrateur.

Il s'appuie sur le format d'alertes de l'IDS Python développé pendant le workshop B3 EPSI « Cyberspace IoT Security Center » (Raspberry Pi, MQTT, Docker).

## Fonctionnement

```
Alertes IDS (JSON Lines)
        │
        ▼
1. Lecture       agent/sources.py     garde les alertes WARN et CRITICAL
        │
        ▼
2. Corrélation   agent/incidents.py   une IP + alertes rapprochées = un incident
        │
        ▼
3. Analyse       agent/analyste.py    Claude, rôle d'analyste SOC, réponse JSON
        │
        ▼
4. Rapport       agent/rapport.py     rapport Markdown dans reports/
```

![Analyse d'un brute force par l'agent, lancé avec docker compose up](docs/demo-terminal.png)

Pour chaque incident, Claude donne le type d'attaque, une gravité justifiée, un résumé, jusqu'à 3 actions (commande Linux + risque) et la façon de vérifier la remédiation.

**Exemple de rapport réel :** [docs/exemple-rapport.md](docs/exemple-rapport.md) (brute force sur un capteur IoT).

## Sécurité

| Principe | Mise en œuvre |
|---|---|
| L'humain décide | L'agent propose les commandes, il n'exécute jamais rien |
| Garde-fous dans le prompt | Aucune commande destructrice, gravité justifiée, doute signalé |
| Secret protégé | Clé API dans `.env` (ignoré par Git), exclue de l'image Docker (`.dockerignore`), injectée au lancement |
| Moindre privilège | Le conteneur tourne avec un utilisateur non root |
| Sortie contrôlée | Réponse JSON validée par le programme, pas de texte libre |
| Données envoyées | IP et alertes partent vers l'API Anthropic : à valider avec la sécurité avant un usage en production |

## Lancer le projet

### Avec Docker

```bash
cp .env.example .env        # puis mettre sa clé API dans .env
docker compose up
```

Les rapports apparaissent dans `reports/`.

### Sans Docker

```bash
pip install -r requirements.txt
python demo/generer_alertes.py      # 5 alertes de démo : brute force + scan de ports
python -m agent.main                # analyse par Claude
python -m agent.main --hors-ligne   # analyse simple, sans clé API
```

## Tests et CI/CD

```bash
pytest -v
```

10 tests, sans appel réseau : l'API de Claude est remplacée par un faux client (mock).

GitHub Actions lance à chaque pull request :
- **Tests** : pytest, puis construction de l'image Docker et exécution de l'agent en mode hors ligne dans le conteneur ;
- **Revue de code par Claude** : relecture automatique de la PR (bugs, sécurité, lisibilité).

## Stack

Python 3.13 · API Claude (Anthropic) · Docker / Docker Compose · pytest · GitHub Actions

## Auteur

**Fazuldine Moustoifa**, étudiant en Bachelor 3 SysOps à l'EPSI Bordeaux
Portfolio : https://fassoolll.github.io