"""
Module d'intégration API Grok pour le projet TikTok.

Ce module fournit une interface pour générer du contenu via l'API Grok
(compatible avec l'API Groq/OpenAI).
"""

import os
import json
from typing import Dict, List, Optional

try:
    import groq
except ImportError:
    groq = None

import config


class GrokAPI:
    """
    Client pour l'API Grok (via Groq).
    """

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None) -> None:
        """
        Initialise le client Grok.

        Args:
            api_key: Clé API (par défaut depuis config.GROK_API_KEY)
            model: Modèle à utiliser (par défaut depuis config.GROK_MODEL)
        """
        self.api_key = api_key or config.GROK_API_KEY
        self.model = model or config.GROK_MODEL

        if groq is None:
            raise RuntimeError("La bibliothèque 'groq' n'est pas installée. Exécutez: pip install groq")

        if not self.api_key:
            raise ValueError("Clé API Grok manquante. Définissez GROK_API_KEY dans .env")

        self.client = groq.Groq(api_key=self.api_key)

    def generate_story_and_prompts(self) -> Dict:
        """
        Génère une histoire sombre et 4 prompts d'images via Grok.

        Returns:
            Dict avec 'script' (str) et 'image_prompts' (List[str] de 4 éléments)
        """
        system_prompt = (
            "Tu es un scénariste expert en contenus viraux TikTok spécialisé "
            "dans les histoires sombres, faits divers et micro-mystères.\n\n"
            "Règles strictes :\n"
            "1. Génère un script audio TikTok en français de 30 à 45 secondes "
            "racontant un fait divers ou un mystère sombre captivant.\n"
            "2. Le script doit commencer par un HOOK percutant dès les 3 "
            "premières secondes (exemples : 'L'histoire vraie derrière...', "
            "'Ne va jamais dans ce lieu si...', 'Ce que personne ne sait "
            "sur...').\n"
            "3. Génère EXACTEMENT 4 prompts d'images en anglais, chacun "
            "correspondant à une étape clé de la progression du récit "
            "(introduction, développement, climax, conclusion).\n"
            "4. La sortie DOIT être un JSON strict au format suivant, sans "
            "texte additionnel :\n"
            '{"script": "ton script ici", "image_prompts": ["prompt 1", '
            '"prompt 2", "prompt 3", "prompt 4"]}'
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": (
                            "Génère une histoire sombre et captivante pour "
                            "TikTok avec son script et ses 4 prompts d'images."
                        ),
                    },
                ],
                response_format={"type": "json_object"},
                temperature=0.8,
                max_tokens=2000,
            )

            content = response.choices[0].message.content
            data = json.loads(content)

            if "script" not in data or "image_prompts" not in data:
                raise RuntimeError(
                    "La réponse de Grok ne contient pas les clés attendues "
                    "('script' et 'image_prompts')."
                )

            if not isinstance(data["image_prompts"], list) or len(data["image_prompts"]) != 4:
                raise RuntimeError(
                    "La réponse de Grok doit contenir exactement 4 prompts "
                    "d'images."
                )

            return data

        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Impossible de décoder la réponse JSON de Grok : {exc}"
            ) from exc
        except Exception as exc:
            raise RuntimeError(f"Erreur lors de l'appel à l'API Grok : {exc}") from exc

    def generate_script_only(self, prompt: str) -> str:
        """
        Génère uniquement un script sans prompts d'images.

        Args:
            prompt: Description du sujet souhaité.

        Returns:
            Script généré en français.
        """
        system_prompt = (
            "Tu es un scénariste expert TikTok pour histoires sombres. "
            "Génère un script de 30-45s en français avec hook percutant. "
            "Retourne uniquement le script, sans JSON ni commentaires."
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            temperature=0.8,
            max_tokens=1000,
        )

        return response.choices[0].message.content.strip()

    def enhance_prompts(self, prompts: List[str], style: str = "dark cinematic") -> List[str]:
        """
        Améliore une liste de prompts avec un style visuel.

        Args:
            prompts: Liste de prompts bruts.
            style: Style à appliquer.

        Returns:
            Liste de prompts enrichis.
        """
        system_prompt = (
            f"Tu es un expert en prompt engineering pour génération d'images "
            f"({style}). Améliore chaque prompt pour qu'il soit plus "
            f"détaillé, atmosphérique et cinématographique. "
            f"Retourne un JSON: {{\"prompts\": [...enriched...]}}"
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps({"prompts": prompts})},
            ],
            response_format={"type": "json_object"},
            temperature=0.5,
        )

        data = json.loads(response.choices[0].message.content)
        return data.get("prompts", prompts)


def get_grok_client() -> GrokAPI:
    """
    Factory pour obtenir une instance configurée du client Grok.

    Returns:
        Instance de GrokAPI.
    """
    return GrokAPI()


if __name__ == "__main__":
    # Test rapide
    try:
        client = get_grok_client()
        result = client.generate_story_and_prompts()
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Erreur: {e}")