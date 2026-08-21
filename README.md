# 🎬 Bot Poster TikTok - Histoires Sombres & Micro-Mystères

Un bot Python automatisé qui génère des vidéos TikTok complètes sur des histoires sombres, faits divers et micro-mystères. Le pipeline génère automatiquement le script, la narration audio, les images et le montage vidéo final.

## ✨ Fonctionnalités

- 🤖 **Génération de script IA** : Script TikTok en français (30-45s) avec hook percutant via l'API Groq (Llama 3.3 70B)
- 🎙️ **Synthèse vocale** : Narration audio naturelle en français via edge-tts (voix Henri)
- 🖼️ **Génération d'images** : 4 images cinématiques sombres via Pollinations.ai (modèle Flux)
- 🎬 **Montage vidéo automatique** : Vidéo verticale 1080x1920 (format TikTok) avec effet Ken Burns (zoom progressif)
- 🧹 **Nettoyage automatique** : Suppression des fichiers temporaires après génération

## 📁 Structure du projet

```
tiktok-bot-myst/
├── .env                    # Clé API Groq (non versionné)
├── .gitignore              # Fichiers exclus du dépôt
├── requirements.txt        # Dépendances Python
├── config.py               # Configuration centrale
├── script_generator.py     # Génération script + prompts via Groq
├── image_generator.py      # Téléchargement images via Pollinations.ai
├── tts_generator.py        # Synthèse vocale via edge-tts
├── video_editor.py         # Montage vidéo avec effet Ken Burns
├── main.py                 # Orchestrateur du pipeline
├── daily_post.py           # Pipeline quotidien (génération + publication)
├── server.py               # Serveur web Flask pour Render
├── Dockerfile              # Image Docker (Python + ffmpeg)
├── render.yaml             # Configuration de déploiement Render (alternative)
└── .github/workflows/daily_bot.yml  # Workflow GitHub Actions (gratuit)
```

## 🚀 Installation

### 1. Cloner le dépôt

```bash
git clone git@github.com:YaYouLeKyou/bot-poster-tiktok-mystery.git
cd bot-poster-tiktok-mystery
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 3. Configurer la clé API Groq

Créez un fichier `.env` à la racine du projet :

```env
GROQ_API_KEY=votre_cle_api_groq_ici
```

> 🔑 Obtenez une clé API gratuite sur [console.groq.com](https://console.groq.com)

## 🎯 Utilisation

```bash
python main.py
```

Le script exécute automatiquement les 4 étapes :

| Étape | Description | Durée estimée |
|-------|-------------|---------------|
| 1️⃣ | Génération du script et des prompts d'images (Groq) | ~2s |
| 2️⃣ | Génération de l'audio MP3 (edge-tts) | ~3s |
| 3️⃣ | Téléchargement des 4 images (Pollinations.ai) | ~30-60s |
| 4️⃣ | Montage et rendu de la vidéo (MoviePy) | ~30-60s |

Le fichier final `tiktok_mystery.mp4` est généré à la racine du projet.

## ⚙️ Configuration

Toutes les options sont modifiables dans `config.py` :

| Paramètre | Valeur par défaut | Description |
|-----------|-------------------|-------------|
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Modèle IA pour la génération |
| `VIDEO_WIDTH` | `1080` | Largeur de la vidéo (px) |
| `VIDEO_HEIGHT` | `1920` | Hauteur de la vidéo (px) |
| `VIDEO_FPS` | `24` | Images par seconde |
| `OUTPUT_FILENAME` | `tiktok_mystery.mp4` | Nom du fichier de sortie |
| `TTS_VOICE` | `fr-FR-HenriNeural` | Voix de synthèse vocale |
| `IMAGE_STYLE_SUFFIX` | Style sombre cinématique | Style visuel des images |

## ⏰ Automatisation quotidienne à 21h Paris — GitHub Actions (gratuit, recommandé)

La publication quotidienne utilise **GitHub Actions** : zéro coût, pas de serveur à maintenir, pas de timeout.

### 1. Ajouter les secrets GitHub

Dans le dépôt GitHub : **Settings → Secrets and variables → Actions → New repository secret**, ajoutez :

| Secret | Description |
|--------|-------------|
| `GROQ_API_KEY` | Clé API Groq |
| `TIKTOK_CLIENT_KEY` | Client key TikTok |
| `TIKTOK_CLIENT_SECRET` | Client secret TikTok |
| `TIKTOK_REDIRECT_URI` | URI de redirection OAuth TikTok |
| `TIKTOK_ACCESS_TOKEN` | Token d'accès TikTok |
| `TIKTOK_REFRESH_TOKEN` | Refresh token TikTok |

### 2. C'est tout !

Le workflow `.github/workflows/daily_bot.yml` s'exécute automatiquement :
- **Tous les jours à 21h00 heure de Paris** (crons UTC ajustés été/hiver avec garde anti-doublon lors des changements d'heure)
- Lancement manuel possible : onglet **Actions → TikTok Bot Daily → Run workflow**
- La vidéo générée est sauvegardée en **artefact** (7 jours) même si la publication échoue

> ⚠️ Sur les dépôts publics, les workflows planifiés sont désactivés après 60 jours d'inactivité du dépôt. Poussez un commit ou relancez manuellement pour réactiver.

## ☁️ Alternative : déploiement sur Render (web service)

L'application peut aussi être déployée sur [Render](https://render.com) en **Web Service** avec un **cron externe** qui ping l'endpoint de publication tous les soirs à **21h00 heure de Paris**. *(Attention : le plan gratuit de Render peut basculer en payant selon l'usage.)*

### 1. Déployer le service

1. Poussez le code sur GitHub.
2. Sur le [dashboard Render](https://dashboard.render.com) : **New → Blueprint** et sélectionnez le dépôt (le fichier `render.yaml` configure tout automatiquement).
3. Renseignez les variables d'environnement marquées `sync: false` :
   - `GROQ_API_KEY`
   - `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET`, `TIKTOK_REDIRECT_URI`, `TIKTOK_ACCESS_TOKEN`, `TIKTOK_REFRESH_TOKEN`
4. Récupérez la valeur générée de `CRON_SECRET` dans les **Environment** du service.

### Configurer le cron externe (ping quotidien)

Sur [cron-job.org](https://cron-job.org) (ou tout service de cron HTTP) :

| Paramètre | Valeur |
|-----------|--------|
| URL | `https://<votre-app>.onrender.com/publish?secret=<CRON_SECRET>` |
| Méthode | `GET` (ou `POST`) |
| Planification | Tous les jours à **21:00 Europe/Paris** |

> 💡 Le service embarque aussi un **planificateur interne** (APScheduler) qui déclenche la publication à 21h00 Europe/Paris en secours. Désactivez-le avec `ENABLE_SCHEDULER=false` si vous préférez ne dépendre que du cron externe.

### Endpoints disponibles

| Endpoint | Description |
|----------|-------------|
| `GET /` | Health check (utilisé par Render et le cron) |
| `GET /health` | Health check détaillé (JSON) |
| `GET/POST /publish` | Déclenche le pipeline (protégé par `CRON_SECRET`) |
| `GET /status` | État du dernier run du pipeline |

### Exécution manuelle

```bash
curl -X POST "https://<votre-app>.onrender.com/publish" \
     -H "Authorization: Bearer <CRON_SECRET>"
```

## 🛠️ Dépendances

| Bibliothèque | Rôle |
|--------------|------|
| `groq` | API Groq pour la génération de script IA |
| `edge-tts` | Synthèse vocale (Text-To-Speech) |
| `moviepy` | Montage et rendu vidéo |
| `requests` | Téléchargement des images |
| `python-dotenv` | Chargement des variables d'environnement |
| `pillow` | Traitement d'images |
| `flask` | Serveur web (health check + endpoint de publication) |
| `apscheduler` | Planificateur interne (21h00 Europe/Paris) |

## 📝 Exemple de sortie

Le script génère un JSON structuré contenant :

```json
{
  "script": "L'histoire vraie derrière cette maison abandonnée...",
  "image_prompts": [
    "abandoned house in fog at night",
    "mysterious figure near the window",
    "police investigation scene",
    "dark forest at dawn"
  ]
}
```

## 🔒 Sécurité

- Le fichier `.env` contenant votre clé API est **exclu** du dépôt via `.gitignore`
- Les fichiers temporaires (`temp_images/`, `temp_audio.mp3`) sont automatiquement supprimés
- Les vidéos générées (`*.mp4`) ne sont pas versionnées

## � Licence

Ce projet est sous licence MIT. Utilisation libre pour vos créations TikTok.

---

⭐ **N'oubliez pas de laisser une étoile si ce projet vous est utile !**