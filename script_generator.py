"""
Générateur de scripts et de prompts d'images pour TikTok.

Ce module utilise l'API Groq (modèle Llama) pour générer :
1. Un script audio TikTok en français (30-45 secondes) sur un fait divers
   ou un mystère sombre, avec un hook percutant dès les 3 premières secondes.
2. Exactement 4 prompts d'images en anglais correspondant à la progression
   du récit.

La sortie est un JSON strict au format :
    {"script": "...", "image_prompts": ["...", "...", "...", "..."]}
"""

import json

import groq

import config


class ScriptGenerator:
    """
    Génère un script TikTok et des prompts d'images via l'API Groq.
    """

    def __init__(self) -> None:
        """
        Initialise le client Groq avec la clé API chargée depuis la config.
        """
        self.client = groq.Groq(api_key=config.GROQ_API_KEY)

    def generate_story_and_prompts(self) -> dict:
        """
        Appelle l'API Groq pour générer un script et des prompts d'images.

        Returns:
            dict: Un dictionnaire contenant les clés `script` (str) et
                  `image_prompts` (list de 4 str).

        Raises:
            RuntimeError: Si la réponse de l'API n'est pas un JSON valide
                          ou ne contient pas les clés attendues.
        """
        system_prompt = (
            "Tu es un scénariste expert en contenus viraux TikTok spécialisé "
            "dans les histoires sombres, faits divers et micro-mystères.\\n\\n"
            "Règles strictes :\\n"
            "1. Génère un script audio TikTok en français de 30 à 45 secondes "
            "racontant un fait divers ou un mystère sombre captivant.\\n"
            "2. Le script doit commencer par un HOOK percutant dès les 3 "
            "premières secondes (exemples : 'L'histoire vraie derrière...', "
            "'Ne va jamais dans ce lieu si...', 'Ce que personne ne sait "
            "sur...').\\n"
            "3. Génère EXACTEMENT 4 prompts d'images en anglais, chacun "
            "correspondant à une étape clé de la progression du récit "
            "(introduction, développement, climax, conclusion).\\n"
            "4. La sortie DOIT être un JSON strict au format suivant, sans "
            "texte additionnel :\\n"
            '{"script": "ton script ici", "image_prompts": ["prompt 1", '
            '"prompt 2", "prompt 3", "prompt 4"]}'
        )

        try:
            response = self.client.chat.completions.create(
                model=config.GROQ_MODEL,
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

            # Validation de la structure du JSON
            if "script" not in data or "image_prompts" not in data:
                raise RuntimeError(
                    "La réponse de Groq ne contient pas les clés attendues "
                    "('script' et 'image_prompts')."
                )

            if not isinstance(data["image_prompts"], list) or len(data["image_prompts"]) != 4:
                raise RuntimeError(
                    "La réponse de Groq doit contenir exactement 4 prompts "
                    "d'images."
                )

            return data

        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Impossible de décoder la réponse JSON de Groq : {exc}"
            ) from exc
        except Exception as exc:
            raise RuntimeError(f"Erreur lors de l'appel à l'API Groq : {exc}") from exc