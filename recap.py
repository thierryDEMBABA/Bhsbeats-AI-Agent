import argparse
import os
from datetime import datetime, timezone
from pathlib import Path

# Force UTF-8 output on Windows to avoid UnicodeEncodeError with special chars
# if sys.platform == "win32":
#     sys.stdout.reconfigure(encoding="utf-8", errors="replace")
#     sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import requests
from dotenv import load_dotenv

from services.youtube_service  import YouTubeService

load_dotenv()

# ── Config ───────────────────────────────────────────────────────────────────

YOUTUBE_API_KEY        = os.environ["YOUTUBE_API_KEY"]
YOUTUBE_CHANNEL_HANDLE = os.getenv("YOUTUBE_CHANNEL_HANDLE", "@bhsbeats")
MEGA_BEATS_ROOT_PATH   = os.environ["MEGA_BEATS_ROOT_PATH"]
ONEDRIVE_BEATS_ROOT    = os.environ["ONEDRIVE_BEATS_ROOT_PATH"]
SYMFONY_API_URL        = os.environ["SYMFONY_API_URL"]
SYMFONY_API_KEY        = os.environ["SYMFONY_API_KEY"]
BEAT_TAG_PATH          = os.getenv("BEAT_TAG_PATH", "")
BEAT_TAG_INTERVAL      = int(os.getenv("BEAT_TAG_INTERVAL", "30"))
BEAT_RECAP_PARENT_PATH = os.getenv("BEAT_RECAP_PARENT_PATH")
BEAT_RECAP_YEAR        = int(datetime.now().year)

# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="BHS Beats Recap Agent")
    parser.add_argument("--year", type=int, default=BEAT_RECAP_YEAR, help="Année pour laquelle générer le récapitulatif (par défaut : année en cours)")
    args = parser.parse_args()

    recap_year = args.year
    print(f"Récapitulatif des beats pour l'année {recap_year}")

    # Créer le répertoire de sortie pour l'année spécifiée (si il existe deja, on supprime son contenu)
    recap_output_path = Path(BEAT_RECAP_PARENT_PATH) / str(recap_year)
    if recap_output_path.exists():
        for file in recap_output_path.iterdir():
            if file.is_file():
                file.unlink()
    else:
        recap_output_path.mkdir(parents=True, exist_ok=True)
    

    # Initialiser les services
    youtube_service = YouTubeService(YOUTUBE_API_KEY, YOUTUBE_CHANNEL_HANDLE)
    # mega_service = MegaService(MEGA_BEATS_ROOT_PATH)
    # onedrive_service = OneDriveService(ONEDRIVE_BEATS_ROOT)

    # Récupérer les beats publiés pendant l'année spécifiée
    beats = youtube_service.get_beats_published_in_year(recap_year)
    beats.sort(key=lambda x: x["published_at"])  # Trier par date de publication
    print(f"{len(beats)} beats trouvés pour l'année {recap_year}")

    # Télécharger les miniatures et les sauvegarder dans le répertoire de sortie
    for index, beat in enumerate(beats, start=1):
        thumbnail_url = beat["thumbnail_url"]
        beat_title = beat["title"]
        beat_id = beat["id"]

        # Télécharger la miniature
        thumbnail_response = requests.get(thumbnail_url)
        if thumbnail_response.status_code == 200:
            thumbnail_path = recap_output_path / f"{index}-{beat_id}.jpg"
            with open(thumbnail_path, "wb") as f:
                f.write(thumbnail_response.content)
            print(f"Miniature téléchargée pour le beat '{beat_title}' : {thumbnail_path}")
        else:
            print(f"Erreur lors du téléchargement de la miniature pour le beat '{beat_title}' : {thumbnail_url}")


if __name__ == "__main__":
    main()