"""
Module de publication TikTok pour le projet "Histoires Sombres & Micro-Mystères".

Ce module gère l'authentification OAuth 2.0 et l'upload de vidéos
vers l'API TikTok Content Posting API.
"""

import os
import time
import requests
from typing import Optional

import config


class TikTokPoster:
    """
    Gère la publication de vidéos sur TikTok via l'API officielle.
    """

    def __init__(self) -> None:
        """
        Initialise le poster avec les credentials depuis config.
        """
        self.client_key = config.TIKTOK_CLIENT_KEY
        self.client_secret = config.TIKTOK_CLIENT_SECRET
        self.redirect_uri = config.TIKTOK_REDIRECT_URI
        self.access_token = config.TIKTOK_ACCESS_TOKEN
        self.refresh_token = config.TIKTOK_REFRESH_TOKEN
        self.base_url = "https://open.tiktokapis.com/v2"

    def _refresh_access_token(self) -> str:
        """
        Rafraîchit le token d'accès en utilisant le refresh token.

        Returns:
            str: Nouveau access token.

        Raises:
            RuntimeError: Si le rafraîchissement échoue.
        """
        url = f"{self.base_url}/oauth/token/"
        data = {
            "client_key": self.client_key,
            "client_secret": self.client_secret,
            "grant_type": "refresh_token",
            "refresh_token": self.refresh_token,
        }
        headers = {"Content-Type": "application/x-www-form-urlencoded"}

        response = requests.post(url, data=data, headers=headers, timeout=30)
        response.raise_for_status()

        token_data = response.json()
        new_access_token = token_data.get("access_token")
        new_refresh_token = token_data.get("refresh_token")

        if not new_access_token:
            raise RuntimeError("Impossible d'obtenir le nouveau access token")

        # Mise à jour en mémoire (pour persistance, il faudrait mettre à jour .env)
        self.access_token = new_access_token
        if new_refresh_token:
            self.refresh_token = new_refresh_token

        print("[TikTokPoster] Token d'accès rafraîchi avec succès")
        return new_access_token

    def _make_authenticated_request(
        self, method: str, endpoint: str, **kwargs
    ) -> requests.Response:
        """
        Effectue une requête authentifiée avec gestion du refresh token.

        Args:
            method: Méthode HTTP (GET, POST, etc.)
            endpoint: Endpoint API (ex: /video/create/)
            **kwargs: Arguments supplémentaires pour requests.request()

        Returns:
            requests.Response: Réponse de l'API.

        Raises:
            RuntimeError: Si l'authentification échoue définitivement.
        """
        headers = kwargs.pop("headers", {})
        headers["Authorization"] = f"Bearer {self.access_token}"
        headers["Content-Type"] = headers.get("Content-Type", "application/json")

        url = f"{self.base_url}{endpoint}"
        response = requests.request(method, url, headers=headers, timeout=60, **kwargs)

        if response.status_code == 401:
            # Token expiré, on tente de le rafraîchir
            print("[TikTokPoster] Token expiré, rafraîchissement...")
            self._refresh_access_token()
            headers["Authorization"] = f"Bearer {self.access_token}"
            response = requests.request(method, url, headers=headers, timeout=60, **kwargs)

        return response

    def create_video_upload(self, video_path: str, title: str = "") -> str:
        """
        Crée une session d'upload et upload la vidéo.

        Args:
            video_path: Chemin vers le fichier vidéo.
            title: Titre/caption de la vidéo.

        Returns:
            str: ID de la vidéo créée.

        Raises:
            RuntimeError: Si l'upload échoue.
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Fichier vidéo introuvable : {video_path}")

        file_size = os.path.getsize(video_path)
        print(f"[TikTokPoster] Upload de {video_path} ({file_size / 1024 / 1024:.2f} MB)")

        # Étape 1: Initialiser l'upload (obtenir l'URL d'upload)
        # Endpoint officiel : POST /v2/post/publish/video/init/
        import json as _json
        _payload = {
                "post_info": {
                    "title": title or config.TIKTOK_DEFAULT_TITLE,
                    "privacy_level": config.TIKTOK_PRIVACY_LEVEL,
                    "disable_duet": config.TIKTOK_DISABLE_DUET,
                    "disable_stitch": config.TIKTOK_DISABLE_STITCH,
                    "disable_comment": not config.TIKTOK_DISABLE_COMMENT,
                },
                "source_info": {
                    "source": "FILE_UPLOAD",
                    "video_size": file_size,
                    "chunk_size": file_size,  # Upload en une seule fois pour fichiers < 100MB
                    "total_chunk_count": 1,
                },
        }
        print(f"[TikTokPoster] Payload init : {_json.dumps(_payload)}")
        init_response = self._make_authenticated_request(
            "POST",
            "/post/publish/video/init/",
            json={
                "post_info": {
                    "title": title or config.TIKTOK_DEFAULT_TITLE,
                    "privacy_level": config.TIKTOK_PRIVACY_LEVEL,
                    "disable_duet": config.TIKTOK_DISABLE_DUET,
                    "disable_stitch": config.TIKTOK_DISABLE_STITCH,
                    "disable_comment": not config.TIKTOK_DISABLE_COMMENT,
                },
                "source_info": {
                    "source": "FILE_UPLOAD",
                    "video_size": file_size,
                    "chunk_size": file_size,  # Upload en une seule fois pour fichiers < 100MB
                    "total_chunk_count": 1,
                },
            },
        )

        if init_response.status_code != 200:
            raise RuntimeError(f"Erreur init upload: {init_response.text}")

        init_data = init_response.json().get("data", {})
        upload_url = init_data.get("upload_url")
        video_id = init_data.get("publish_id")

        if not upload_url or not video_id:
            raise RuntimeError(
                f"Réponse d'init upload invalide : {init_response.text}"
            )

        print(f"[TikTokPoster] Upload URL obtenu, video_id: {video_id}")

        # Étape 2: Upload du fichier vidéo
        with open(video_path, "rb") as f:
            video_data = f.read()

        upload_headers = {"Content-Range": f"bytes 0-{file_size - 1}/{file_size}"}
        upload_response = requests.put(
            upload_url, data=video_data, headers=upload_headers, timeout=300
        )

        if upload_response.status_code not in (200, 201, 204):
            raise RuntimeError(f"Erreur upload vidéo: {upload_response.text}")

        print("[TikTokPoster] Vidéo uploadée avec succès")

        # Étape 3: La publication est déclenchée automatiquement par TikTok
        # après l'upload des octets (le publish_id sert de suivi).
        print(f"[TikTokPoster] ✅ Vidéo envoyée pour publication ! ID: {video_id}")

        return video_id

    def get_user_info(self) -> dict:
        """
        Récupère les informations de l'utilisateur connecté.

        Returns:
            dict: Infos utilisateur.
        """
        response = self._make_authenticated_request("GET", "/user/info/")
        response.raise_for_status()
        return response.json()


def upload_video(video_path: str, title: str = "") -> str:
    """
    Fonction principale pour uploader une vidéo sur TikTok.

    Args:
        video_path: Chemin vers le fichier vidéo MP4.
        title: Titre optionnel pour la vidéo.

    Returns:
        str: ID de la vidéo publiée.

    Raises:
        RuntimeError: Si la publication échoue.
    """
    poster = TikTokPoster()
    return poster.create_video_upload(video_path, title)


if __name__ == "__main__":
    # Test rapide : python tiktok_poster.py <video_path> [titre]
    import sys
    if len(sys.argv) > 1:
        title = sys.argv[2] if len(sys.argv) > 2 else ""
        upload_video(sys.argv[1], title)
    else:
        print("Usage: python tiktok_poster.py <video_path> [titre]")
