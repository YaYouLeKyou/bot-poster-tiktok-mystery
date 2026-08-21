"""
Configuration centrale du projet TikTok "Histoires Sombres & Micro-Mystères".

Ce module charge les variables d'environnement depuis le fichier `.env`
et expose toutes les constantes de configuration utilisées par les autres
modules du projet (génération de script, d'images, de TTS et montage vidéo).
"""

import os

from dotenv import load_dotenv

# Charge les variables d'environnement depuis le fichier .env
load_dotenv()

# ----------------------------
# Clé API Groq (Grok-compatible)
# ----------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROK_API_KEY = os.getenv("GROQ_API_KEY", "")
# Modèles actuellement supportés sur Groq (vérifier console.groq.com pour les mises à jour)
# Modèles décommissionnés à éviter: llama-3.3-70b-versatile, qwen/qwen3-32b, mixtral-8x7b-32768
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GROK_MODEL = os.getenv("GROK_MODEL", "openai/gpt-oss-120b")

# ----------------------------
# Tokens TikTok
# ----------------------------
TIKTOK_CLIENT_KEY = os.getenv("TIKTOK_CLIENT_KEY", "")
TIKTOK_CLIENT_SECRET = os.getenv("TIKTOK_CLIENT_SECRET", "")
TIKTOK_REDIRECT_URI = os.getenv("TIKTOK_REDIRECT_URI", "")
TIKTOK_ACCESS_TOKEN = os.getenv("TIKTOK_ACCESS_TOKEN", "")
TIKTOK_REFRESH_TOKEN = os.getenv("TIKTOK_REFRESH_TOKEN", "")

# Paramètres publication TikTok
TIKTOK_DEFAULT_TITLE = "Histoire mystère TikTok"
TIKTOK_DEFAULT_DESCRIPTION = "#mystery #story #viral"
# Valeurs valides : PUBLIC_TO_EVERYONE, MUTUAL_FOLLOW_FRIENDS, SELF_ONLY
# Note : les apps non auditées par TikTok ne peuvent publier qu'en SELF_ONLY
TIKTOK_PRIVACY_LEVEL = "SELF_ONLY"
TIKTOK_DISABLE_DUET = False
TIKTOK_DISABLE_STITCH = True
TIKTOK_DISABLE_COMMENT = False

# ---------------------------------------------------------------------------
# Paramètres vidéo
# ---------------------------------------------------------------------------
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 24
OUTPUT_FILENAME = "tiktok_mystery.mp4"

# ---------------------------------------------------------------------------
# Voix TTS (Text-To-Speech)
# ---------------------------------------------------------------------------
TTS_VOICE = "fr-FR-HenriNeural"

# ---------------------------------------------------------------------------
# Paramètres de génération d'images
# ---------------------------------------------------------------------------
POLLINATIONS_BASE_URL = "https://image.pollinations.ai/prompt/"
IMAGE_STYLE_SUFFIX = (
    "dark atmospheric, foggy, cinematic lighting, dramatic shadows, "
    "8k resolution, ultra-realistic, mysterious thriller tone"
)
