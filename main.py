"""
Point d'entrée principal du projet TikTok "Histoires Sombres & Micro-Mystères".

Ce script orchestre le pipeline complet de génération de vidéo TikTok :
1. Génération du script et des prompts d'images via Groq.
2. Génération de l'audio MP3 via edge-tts.
3. Téléchargement des images via Pollinations.ai.
4. Montage et rendu final de la vidéo via MoviePy.

En fin d'exécution, les fichiers temporaires (images et audio) sont supprimés.
"""

import asyncio
import os
import shutil

import config
from image_generator import ImageGenerator
from script_generator import ScriptGenerator
from tts_generator import TTSGenerator
from video_editor import VideoEditor
import tiktok_poster
import grok_api

# Chemins des fichiers temporaires
TEMP_IMAGES_DIR = "temp_images"
TEMP_AUDIO_FILE = "temp_audio.mp3"


async def main() -> None:
    """
    Orchestre les 4 étapes de génération de la vidéo TikTok.

    Raises:
        RuntimeError: Si l'une des étapes du pipeline échoue.
    """
    print("=" * 60)
    print("TikTok - Histoires Sombres & Micro-Mystères")
    print("=" * 60)

    try:
        # ------------------------------------------------------------------
        # Étape 1 : Génération du script et des prompts d'images
        # ------------------------------------------------------------------
        print("\n[Étape 1/4] Génération du script et des prompts...")
        script_generator = ScriptGenerator()
        story_data = script_generator.generate_story_and_prompts()

        script = story_data["script"]
        image_prompts = story_data["image_prompts"]

        print(f"Script généré ({len(script)} caractères).")
        print(f"4 prompts d'images générés.")

        # ------------------------------------------------------------------
        # Étape 2 : Génération de l'audio MP3
        # ------------------------------------------------------------------
        print("\n[Étape 2/4] Génération de l'audio...")
        tts_generator = TTSGenerator()
        audio_path = await tts_generator.generate_audio(script, TEMP_AUDIO_FILE)

        # ------------------------------------------------------------------
        # Étape 3 : Téléchargement des images
        # ------------------------------------------------------------------
        print("\n[Étape 3/4] Téléchargement des images...")
        image_paths = ImageGenerator.download_images(image_prompts)
        print(f"{len(image_paths)} images téléchargées.")

        # ------------------------------------------------------------------
        # Étape 4 : Montage et rendu final de la vidéo
        # ------------------------------------------------------------------
        print("\n[Étape 4/4] Montage de la vidéo...")
        video_editor = VideoEditor()
        output_path = video_editor.build_video(
            image_paths=image_paths,
            audio_path=audio_path,
            output_filename=config.OUTPUT_FILENAME,
        )

        print("\n" + "=" * 60)
        print(f"✅ Vidéo générée avec succès : {output_path}")
        print("=" * 60)

        # Étape 5 : Publication sur TikTok
        print("\n[Étape 5/5] Publication sur TikTok...")
        try:
            tiktok_poster.upload_video(output_path)
        except Exception as exc:
            print(f"⚠️ Erreur lors de la publication TikTok : {exc}")
            print("La vidéo reste disponible localement.")

    except Exception as exc:
        print(f"\n❌ Erreur lors de la génération : {exc}")
        raise

    finally:
        # ------------------------------------------------------------------
        # Nettoyage des fichiers temporaires
        # ------------------------------------------------------------------
        print("\n[Nettoyage] Suppression des fichiers temporaires...")

        # Supprime le dossier des images temporaires
        if os.path.exists(TEMP_IMAGES_DIR):
            shutil.rmtree(TEMP_IMAGES_DIR)
            print(f"Dossier '{TEMP_IMAGES_DIR}' supprimé.")

        # Supprime le fichier audio temporaire
        if os.path.exists(TEMP_AUDIO_FILE):
            try:
                os.remove(TEMP_AUDIO_FILE)
                print(f"Fichier '{TEMP_AUDIO_FILE}' supprimé.")
            except PermissionError:
                print(f"⚠️ Impossible de supprimer '{TEMP_AUDIO_FILE}' "
                      "(fichier encore utilisé).")


if __name__ == "__main__":
    asyncio.run(main())