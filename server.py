"""
Serveur web pour déploiement sur Render - Histoires Sombres & Micro-Mystères.

Ce module expose une application Flask qui :
1. Répond au health check de Render et aux pings du cron externe (`/`).
2. Déclenche le pipeline quotidien via l'endpoint protégé `/publish`.
3. Inclut un planificateur interne (APScheduler) qui publie tous les jours
   à 21h00 heure de Paris (Europe/Paris) en secours, si ENABLE_SCHEDULER=true.

Variables d'environnement :
- CRON_SECRET      : secret partagé pour protéger /publish (obligatoire en prod)
- ENABLE_SCHEDULER : "true" (défaut) pour activer la publication automatique interne
- PORT             : port d'écoute (fourni par Render)

Endpoints :
- GET  /         -> health check (200 OK)
- GET  /health   -> health check détaillé (JSON)
- POST /publish  -> lance le pipeline (protégé par CRON_SECRET)
- GET  /status   -> état du dernier run (JSON)
"""

import os
import threading
import traceback
from datetime import datetime

from flask import Flask, jsonify, request

import daily_post

app = Flask(__name__)

# État du dernier exécution du pipeline (thread-safe via GIL sur les affectations simples)
_last_run = {
    "status": "idle",          # idle | running | success | error
    "started_at": None,
    "finished_at": None,
    "error": None,
}

CRON_SECRET = os.getenv("CRON_SECRET", "")
ENABLE_SCHEDULER = os.getenv("ENABLE_SCHEDULER", "true").lower() in ("1", "true", "yes")


def _run_pipeline_async() -> None:
    """Exécute le pipeline dans un thread séparé et met à jour _last_run."""
    _last_run["status"] = "running"
    _last_run["started_at"] = datetime.utcnow().isoformat() + "Z"
    _last_run["error"] = None
    try:
        daily_post.main()
        _last_run["status"] = "success"
    except Exception as exc:
        _last_run["status"] = "error"
        _last_run["error"] = f"{exc}\n{traceback.format_exc()}"
    finally:
        _last_run["finished_at"] = datetime.utcnow().isoformat() + "Z"


def _check_secret() -> bool:
    """Vérifie le secret fourni (header Authorization: Bearer <secret> ou ?secret=<secret>)."""
    if not CRON_SECRET:
        # Pas de secret configuré : on refuse par sécurité en production.
        return False
    auth_header = request.headers.get("Authorization", "")
    if auth_header == f"Bearer {CRON_SECRET}":
        return True
    return request.args.get("secret") == CRON_SECRET


@app.route("/")
def index():
    """Health check simple - utilisé par Render et le cron externe."""
    return "OK - Histoires Sombres & Micro-Mystères", 200


@app.route("/health")
def health():
    """Health check détaillé au format JSON."""
    return jsonify(
        status="ok",
        time=datetime.utcnow().isoformat() + "Z",
        scheduler_enabled=ENABLE_SCHEDULER,
        last_run=_last_run,
    ), 200


@app.route("/publish", methods=["POST", "GET"])
def publish():
    """
    Déclenche le pipeline complet (génération + publication TikTok).

    Protection : header `Authorization: Bearer <CRON_SECRET>`
                 ou paramètre `?secret=<CRON_SECRET>`.
    """
    if not _check_secret():
        return jsonify(error="Unauthorized"), 401

    if _last_run["status"] == "running":
        return jsonify(status="already_running", last_run=_last_run), 409

    thread = threading.Thread(target=_run_pipeline_async, daemon=True)
    thread.start()
    return jsonify(status="started", started_at=_last_run["started_at"]), 202


@app.route("/status")
def status():
    """Retourne l'état du dernier run du pipeline."""
    return jsonify(last_run=_last_run), 200


# ---------------------------------------------------------------------------
# Planificateur interne (secours) : tous les jours à 21h00 Europe/Paris
# ---------------------------------------------------------------------------
if ENABLE_SCHEDULER:
    from apscheduler.schedulers.background import BackgroundScheduler

    scheduler = BackgroundScheduler(timezone="Europe/Paris")
    scheduler.add_job(_run_pipeline_async, "cron", hour=21, minute=0, id="daily_21h_paris")
    scheduler.start()


if __name__ == "__main__":
    port = int(os.getenv("PORT", 10000))
    app.run(host="0.0.0.0", port=port)