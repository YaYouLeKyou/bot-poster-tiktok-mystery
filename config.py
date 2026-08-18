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

# ---------------------------------------------------------------------------
# Clé API Groq
# ---------------------------------------------------------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = "llama-3.3-70b-versatile"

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
POLLINATIONS_BASE_URL = "https://pollinations.ai/p/"
IMAGE_STYLE_SUFFIX = (
    "dark atmospheric, foggy, cinematic lighting, dramatic shadows, "
    "8k resolution, ultra-realistic, mysterious thriller tone"
)