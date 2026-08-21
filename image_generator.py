"""
Générateur d'images pour le projet TikTok.

Ce module télécharge des images générées par l'API Pollinations.ai
à partir de prompts textuels. Chaque prompt est enrichi d'un style
visuel sombre et cinématographique avant d'être encodé dans l'URL.
"""

import os
import urllib.parse

import requests

import config


class ImageGenerator:
    """
    Génère et télécharge des images via l'API Pollinations.ai.
    """

    @staticmethod
    def download_images(prompts: list) -> list:
        """
        Télécharge les images correspondant aux prompts fournis.

        Pour chaque prompt :
        1. Ajoute le suffixe de style visuel sombre.
        2. Encode le prompt complet dans l'URL.
        3. Effectue une requête GET vers Pollinations.ai.
        4. Sauvegarde l'image dans `temp_images/image_{i}.jpg`.

        Args:
            prompts (list): Liste de 4 prompts textuels en anglais.

        Returns:
            list: Liste des chemins des fichiers image téléchargés.

        Raises:
            RuntimeError: Si le téléchargement d'une image échoue.
        """
        # Crée le dossier temporaire s'il n'existe pas
        os.makedirs("temp_images", exist_ok=True)

        image_paths = []

        for index, prompt in enumerate(prompts):
            # Enrichit le prompt avec le style visuel sombre
            full_prompt = f"{prompt}, {config.IMAGE_STYLE_SUFFIX}"

            # Encode le prompt pour l'URL
            encoded_prompt = urllib.parse.quote(full_prompt)

            # Construit l'URL de l'API Pollinations
            url = (
                f"{config.POLLINATIONS_BASE_URL}{encoded_prompt}"
                f"?width={config.VIDEO_WIDTH}"
                f"&height={config.VIDEO_HEIGHT}"
                f"&model=flux"
            )

            print(f"[ImageGenerator] Téléchargement de l'image {index + 1}/4...")

            try:
                response = requests.get(url, timeout=120)
                response.raise_for_status()

                # Vérifie que la réponse est bien une image (et non une page HTML)
                content_type = response.headers.get("content-type", "")
                if not content_type.startswith("image/"):
                    raise RuntimeError(
                        f"Pollinations a renvoyé '{content_type}' au lieu d'une "
                        f"image pour le prompt : {prompt}"
                    )

                # Chemin de sauvegarde de l'image
                image_path = os.path.join("temp_images", f"image_{index}.jpg")

                with open(image_path, "wb") as file:
                    file.write(response.content)

                image_paths.append(image_path)
                print(f"[ImageGenerator] Image sauvegardée : {image_path}")

            except requests.RequestException as exc:
                raise RuntimeError(
                    f"Erreur lors du téléchargement de l'image {index + 1} "
                    f"({prompt}) : {exc}"
                ) from exc

        return image_paths