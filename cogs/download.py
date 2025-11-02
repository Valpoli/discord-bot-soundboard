# cogs/download.py
import logging
import os
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

import yt_dlp
from pydub import AudioSegment

# Logger spécifique pour le téléchargement
logger = logging.getLogger("youtube_download")

# Désactiver les logs de yt-dlp et pydub
logging.getLogger("yt_dlp").setLevel(logging.ERROR)
logging.getLogger("pydub").setLevel(logging.ERROR)


def sanitize_youtube_url(url: str) -> str:
    """Supprime les paramètres de playlist pour ne garder que la vidéo unique."""
    logger.info("🔗 Nettoyage de l'URL YouTube...")
    parsed = urlparse(url)
    query = parse_qs(parsed.query)

    if "v" in query:
        new_query = {"v": query["v"][0]}
        sanitized_url = urlunparse(parsed._replace(query=urlencode(new_query)))
        logger.info(f"✅ URL filtrée: {sanitized_url}")
        return sanitized_url
    else:
        logger.warning("⚠️ Paramètre 'v' non trouvé, URL utilisée telle quelle")
        return url


def download_and_cut(url, start_sec, end_sec, output_name):
    """Télécharge une vidéo YouTube et découpe l'audio."""
    logger.info(f"🎬 Début du processus pour '{output_name}'")
    logger.info(f"📍 Extrait: {start_sec}s -> {end_sec}s ({end_sec - start_sec}s)")

    # CORRECTION: Ne pas mettre l'extension, yt-dlp va l'ajouter automatiquement
    temp_file_base = "temp"
    temp_file = "temp.mp3"  # Nom final après conversion
    output_file = f"{output_name}.mp3"

    try:
        # Filtrer l'URL
        url = sanitize_youtube_url(url)

        # Vérification info vidéo
        logger.info("🔍 Vérification du type de contenu YouTube...")
        ydl_opts_info = {"quiet": True, "extract_flat": True, "no_warnings": True}
        with yt_dlp.YoutubeDL(ydl_opts_info) as ydl:
            info = ydl.extract_info(url, download=False)
            if info.get("_type") in ["playlist", "multi_video"]:
                logger.error("❌ Contenu détecté comme playlist/multi-vidéo")
                raise ValueError("❌ L'URL est une playlist ou contient plusieurs vidéos.")

        logger.info(f"✅ Vidéo valide: {info.get('title', 'Titre inconnu')}")

        # Télécharger audio
        logger.info("⬇️ Téléchargement de l'audio en cours...")
        ydl_opts_download = {
            "format": "bestaudio/best",
            "outtmpl": temp_file_base,  # Sans extension !
            "quiet": True,
            "no_warnings": True,
            "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}],
        }
        with yt_dlp.YoutubeDL(ydl_opts_download) as ydl:
            ydl.download([url])

        logger.info("✅ Téléchargement terminé")

        # Vérifier que le fichier existe bien
        if not os.path.exists(temp_file):
            logger.error(f"❌ Fichier '{temp_file}' non trouvé après téléchargement")
            raise FileNotFoundError(f"Le fichier temporaire '{temp_file}' n'a pas été créé")

        # Découpe audio
        logger.info(f"✂️ Découpe de l'audio ({start_sec}s à {end_sec}s)...")
        audio = AudioSegment.from_mp3(temp_file)
        cut = audio[start_sec * 1000 : end_sec * 1000]
        cut.export(output_file, format="mp3")

        file_size = os.path.getsize(output_file) / 1024
        logger.info(f"✅ Extrait créé: {output_file} ({file_size:.1f} KB)")

        return output_file

    except Exception as e:
        logger.exception(f"❌ Erreur lors du traitement: {e}")
        raise
    finally:
        # Suppression du fichier temporaire
        if os.path.exists(temp_file):
            os.remove(temp_file)
            logger.info("🗑️ Fichier temporaire supprimé")


if __name__ == "__main__":
    # Test standalone
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    url = "https://www.youtube.com/watch?v=nMKpojhaj6c&list=RDnMKpojhaj6c&start_radio=1"
    start = 30
    end = 35
    output = "extrait_audio"

    try:
        result = download_and_cut(url, start, end, output)
        logger.info(f"✅ Fichier généré : {result}")
    except ValueError as e:
        logger.error(e)
    except Exception:
        logger.exception("❌ Erreur inattendue")
