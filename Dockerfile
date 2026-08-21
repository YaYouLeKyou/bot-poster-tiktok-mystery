# Image de base Python
FROM python:3.11-slim

# ffmpeg est requis par MoviePy pour le rendu vidéo
RUN apt-get update && \
    apt-get install -y --no-install-recommends ffmpeg && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Installation des dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# Copie du code source
COPY . .

EXPOSE 10000

# Lancement du serveur web Flask via gunicorn
CMD ["gunicorn", "-w", "1", "--threads", "4", "-b", "0.0.0.0:10000", "server:app"]