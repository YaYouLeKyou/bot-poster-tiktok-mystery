"""
Publication quotidienne automatique - Histoires Sombres & Micro-Mystères.

Ce script est conçu pour être exécuté par le Planificateur de tâches Windows
tous les jours à 21h00. Il :
1. Génère une nouvelle histoire (script + audio + images + montage vidéo).
2. Tente la publication sur TikTok.
3. Journalise tout dans logs/daily_YYYY-MM-DD.log.

La vidéo reste toujours disponible localement, même si la publication échoue.
"""

import asyncio
import os
import sys
import traceback
from datetime import datetime

# Assure que les imports fonctionnent peu importe le répertoire d'exécution
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import config
from image_generator import ImageGenerator
from script_generator import ScriptGenerator
from tts_generator import TTSGenerator
from video_editor import VideoEditor
import tiktok_poster

TEMP_IMAGES_DIR = "temp_images"
TEMP_AUDIO_FILE = "temp_audio.mp3"
LOGS_DIR = "logs"


def log(message: str) -> None:
    """Affiche et journalise un message horodaté."""
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}"
    print(line)
    os.makedirs(LOGS_DIR, exist_ok=True)
    log_file = os.path.join(LOGS_DIR, f"daily_{datetime.now().strftime('%Y-%m-%d')}.log")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(line + chr(10))


async def run_pipeline() -> str:
    """Exécute le pipeline complet et retourne le chemin de la vidéo."""
    log("=== Démarrage du pipeline quotidien ===")

    # Étape 1 : Script + prompts
    log("[1/4] Génération du script et des prompts...")
    story_data = ScriptGenerator().generate_story_and_prompts()
    script = story_data["script"]
    image_prompts = story_data["image_prompts"]
    log(f"Script généré ({len(script)} caractères), {len(image_prompts)} prompts.")

    # Étape 2 : Audio
    log("[2/4] Génération de l'audio...")
    audio_path = await TTSGenerator().generate_audio(script, TEMP_AUDIO_FILE)

    # Étape 3 : Images
    log("[3/4] Téléchargement des images...")
    image_paths = ImageGenerator.download_images(image_prompts)

    # Étape 4 : Montage
    log("[4/4] Montage de la vidéo...")
    output_path = VideoEditor().build_video(
        image_paths=image_paths,
        audio_path=audio_path,
        output_filename=config.OUTPUT_FILENAME,
    )
    log(f"Vidéo générée : {output_path}")
    return output_path


def cleanup() -> None:
    """Supprime les fichiers temporaires."""
    import shutil
    if os.path.exists(TEMP_IMAGES_DIR):
        shutil.rmtree(TEMP_IMAGES_DIR, ignore_errors=True)
    if os.path.exists(TEMP_AUDIO_FILE):
        try:
            os.remove(TEMP_AUDIO_FILE)
        except PermissionError:
            pass


def main() -> None:
    video_path = None
    try:
        video_path = asyncio.run(run_pipeline())
    except Exception as exc:
        log(f"❌ ERREUR pipeline : {exc}")
        log(traceback.format_exc())
    finally:
        cleanup()

    if video_path and os.path.exists(video_path):
        # Publication TikTok (non bloquante en cas d'échec)
        try:
            log("Publication sur TikTok...")
            publish_id = tiktok_poster.upload_video(video_path)
            log(f"✅ Publiée avec succès ! ID: {publish_id}")
        except Exception as exc:
            log(f"⚠️ Échec de la publication TikTok : {exc}")
            log(f"La vidéo reste disponible localement : {video_path}")
    else:
        log("Aucune vidéo générée, publication annulée.")

    log("=== Fin du pipeline quotidien ===")


if __name__ == "__main__":
    main()