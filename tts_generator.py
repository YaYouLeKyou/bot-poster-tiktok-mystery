"""
Générateur de synthèse vocale (Text-To-Speech) pour le projet TikTok.

Ce module utilise la bibliothèque `edge-tts` pour convertir un texte
en fichier audio MP3 avec une voix française masculine (Henri).
"""

import edge_tts

import config


class TTSGenerator:
    """
    Génère des fichiers audio MP3 à partir de texte via edge-tts.
    """

    async def generate_audio(self, text: str, output_path: str = "temp_audio.mp3") -> str:
        """
        Convertit le texte fourni en fichier audio MP3.

        Args:
            text (str): Le texte à convertir en audio.
            output_path (str): Le chemin du fichier audio de sortie.
                               Par défaut : "temp_audio.mp3".

        Returns:
            str: Le chemin du fichier audio généré.

        Raises:
            Exception: Si la génération audio échoue.
        """
        print("[TTSGenerator] Génération de l'audio...")

        try:
            # Crée la communication edge-tts avec la voix configurée
            communicate = edge_tts.Communicate(text, config.TTS_VOICE)

            # Sauvegarde l'audio dans le fichier de sortie
            await communicate.save(output_path)

            print(f"[TTSGenerator] Audio généré : {output_path}")
            return output_path

        except Exception as exc:
            raise RuntimeError(f"Erreur lors de la génération audio : {exc}") from exc