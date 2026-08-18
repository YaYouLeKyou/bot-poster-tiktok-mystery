"""
Éditeur vidéo pour le projet TikTok.

Ce module assemble les images et l'audio générés en une vidéo finale
au format vertical 1080x1920 (format TikTok), avec un effet Ken Burns
(zoom progressif) appliqué à chaque image.
"""

from moviepy.editor import (
    AudioFileClip,
    ImageClip,
    concatenate_videoclips,
)

import config


class VideoEditor:
    """
    Assemble les images et l'audio en une vidéo TikTok finale.
    """

    def create_zoom_effect(self, clip: ImageClip, zoom_ratio: float = 0.04) -> ImageClip:
        """
        Applique un effet Ken Burns (zoom progressif) à un clip image.

        L'image est redimensionnée dynamiquement au fil du temps selon la
        formule : `1 + zoom_ratio * (t / duration)`.

        Args:
            clip (ImageClip): Le clip image à animer.
            zoom_ratio (float): Le ratio de zoom maximal (par défaut 0.04,
                                soit 4% de zoom sur toute la durée).

        Returns:
            ImageClip: Le clip image avec l'effet de zoom appliqué.
        """
        duration = clip.duration

        # Applique le zoom via resize avec une fonction dépendante du temps
        zoomed_clip = clip.resize(lambda t: 1 + zoom_ratio * (t / duration))

        return zoomed_clip

    def build_video(
        self,
        image_paths: list,
        audio_path: str,
        output_filename: str = config.OUTPUT_FILENAME,
    ) -> str:
        """
        Construit la vidéo finale à partir des images et de l'audio.

        Étapes :
        1. Calcule la durée exacte de l'audio.
        2. Divise la durée totale équitablement entre les images.
        3. Applique l'effet de zoom à chaque image.
        4. Recadre chaque clip au format 1080x1920.
        5. Fusionne la séquence de clips et l'audio.
        6. Exporte la vidéo finale en MP4.

        Args:
            image_paths (list): Liste des chemins des images (4 images).
            audio_path (str): Chemin du fichier audio MP3.
            output_filename (str): Nom du fichier vidéo de sortie.

        Returns:
            str: Le chemin du fichier vidéo final.

        Raises:
            Exception: Si le montage vidéo échoue.
        """
        print("[VideoEditor] Démarrage du montage vidéo...")

        try:
            # 1. Charge l'audio et récupère sa durée
            audio_clip = AudioFileClip(audio_path)
            total_duration = audio_clip.duration
            print(f"[VideoEditor] Durée audio : {total_duration:.2f} secondes")

            # 2. Calcule la durée de chaque image
            num_images = len(image_paths)
            clip_duration = total_duration / num_images
            print(f"[VideoEditor] Durée par image : {clip_duration:.2f} secondes")

            # 3. Crée les clips avec effet Ken Burns
            clips = []
            for image_path in image_paths:
                # Charge l'image en tant que clip
                clip = ImageClip(image_path).set_duration(clip_duration)

                # Applique l'effet de zoom (Ken Burns)
                clip = self.create_zoom_effect(clip)

                # Recadre au format 1080x1920 (crop centré)
                clip = clip.resize(height=config.VIDEO_HEIGHT)
                clip = clip.crop(
                    x_center=clip.w / 2,
                    y_center=clip.h / 2,
                    width=config.VIDEO_WIDTH,
                    height=config.VIDEO_HEIGHT,
                )

                clips.append(clip)

            # 4. Fusionne la séquence de clips
            video_sequence = concatenate_videoclips(clips, method="compose")

            # 5. Ajoute l'audio à la vidéo
            final_video = video_sequence.set_audio(audio_clip)

            # 6. Exporte la vidéo finale
            print(f"[VideoEditor] Export de la vidéo : {output_filename}")
            final_video.write_videofile(
                output_filename,
                codec="libx264",
                audio_codec="aac",
                fps=config.VIDEO_FPS,
            )

            # Libère les ressources
            audio_clip.close()
            final_video.close()

            print(f"[VideoEditor] Vidéo générée avec succès : {output_filename}")
            return output_filename

        except Exception as exc:
            raise RuntimeError(f"Erreur lors du montage vidéo : {exc}") from exc