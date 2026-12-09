# Image de l'agent SysOps IA
FROM python:3.13-slim

# Fuseau horaire de Paris (horodatage des rapports)
RUN apt-get update && apt-get install -y --no-install-recommends tzdata \
    && rm -rf /var/lib/apt/lists/*
ENV TZ=Europe/Paris

WORKDIR /app

# Dépendances d'abord : Docker garde cette couche en cache tant que requirements.txt ne change pas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agent/ agent/
COPY demo/ demo/

# Utilisateur sans droits root (moindre privilège)
RUN useradd --create-home --uid 1001 agent && mkdir -p reports && chown -R agent:agent /app
USER agent

ENV PYTHONUNBUFFERED=1

# Par défaut : génère les alertes de démo puis lance l'analyse
CMD ["sh", "-c", "python demo/generer_alertes.py && python -m agent.main"]