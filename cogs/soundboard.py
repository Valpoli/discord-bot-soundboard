# cogs/soundboard.py
import base64
import logging
import os

import discord
import requests
from cogs.download import download_and_cut
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# Logger spécifique pour le soundboard
logger = logging.getLogger("soundboard")


class Soundboard(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def upload_soundboard(self, guild_id, file_path, name):
        """Upload un fichier audio sur le Soundboard Discord"""
        logger.info(f"🔼 Début de l'upload du son '{name}' vers le Soundboard")

        size_kb = os.path.getsize(file_path) / 1024
        logger.info(f"📊 Taille du fichier: {size_kb:.1f} KB")

        if size_kb > 512:
            logger.error(f"❌ Fichier trop gros: {size_kb:.1f} KB (max 512 KB)")
            raise ValueError(f"Le fichier est trop gros ({size_kb:.1f} KB), max 512 KB")

        with open(file_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")

        json_data = {"name": name, "sound": f"data:audio/mpeg;base64,{b64}", "volume": 1}
        headers = {"Authorization": f"Bot {TOKEN}", "Content-Type": "application/json"}
        url = f"https://discord.com/api/v10/guilds/{guild_id}/soundboard-sounds"

        logger.info("🌐 Envoi de la requête à Discord API...")
        r = requests.post(url, json=json_data, headers=headers)

        if r.status_code not in [200, 201]:
            logger.error(f"❌ Erreur API Discord: {r.status_code} - {r.text}")
            raise Exception(f"Erreur upload Soundboard : {r.status_code} {r.text}")

        logger.info(f"✅ Son '{name}' uploadé avec succès ! Sound ID: {r.json().get('sound_id')}")
        return r.json()

    async def _process_sound(self, url: str, start: int, end: int, name: str):
        """Logique commune pour traiter un son (téléchargement + upload)"""
        logger.info(f"🎵 Traitement: '{name}' - {url} ({start}s -> {end}s)")

        if (end - start) > 5.2:
            logger.warning(f"⚠️ Extrait trop long: {end - start}s (max 5.2s)")
            raise ValueError("L'extrait est trop long pour Discord Soundboard (max 5.2s).")

        file_path = download_and_cut(url, start, end, name)
        return file_path

    # ===== SLASH COMMAND =====
    @app_commands.command(name="sound", description="Télécharge un extrait et l'ajoute au soundboard")
    @app_commands.describe(
        url="Lien YouTube", start="Début en secondes", end="Fin en secondes", name="Nom du son (2-32 caractères)"
    )
    async def sound_slash(self, interaction: discord.Interaction, url: str, start: int, end: int, name: str):
        await interaction.response.defer(thinking=True)

        try:
            file_path = await self._process_sound(url, start, end, name)
            upload_info = self.upload_soundboard(interaction.guild.id, file_path, name)
            os.remove(file_path)
            logger.info(f"🗑️ Fichier temporaire '{file_path}' supprimé")

            await interaction.followup.send(f"✅ Son `{name}` ajouté au Soundboard ! ID: {upload_info.get('sound_id')}")
        except Exception as e:
            logger.exception(f"❌ Erreur lors du traitement: {e}")
            await interaction.followup.send(f"❌ Une erreur est survenue : {e}")

    # ===== PREFIX COMMAND =====
    @commands.command(name="sound")
    async def sound_prefix(self, ctx, url: str, start: int, end: int, *, name: str):
        """
        Télécharge un extrait YouTube et l'ajoute au soundboard

        Usage: !sound <url> <start> <end> <name>
        Exemple: !sound https://youtube.com/watch?v=... 0 5 "Mon Son"
        """
        # Enlever les guillemets du nom si présents
        name = name.strip('"').strip("'")

        async with ctx.typing():
            try:
                file_path = await self._process_sound(url, start, end, name)
                upload_info = self.upload_soundboard(ctx.guild.id, file_path, name)
                os.remove(file_path)
                logger.info(f"🗑️ Fichier temporaire '{file_path}' supprimé")

                await ctx.send(f"✅ Son `{name}` ajouté au Soundboard ! ID: {upload_info.get('sound_id')}")
            except Exception as e:
                logger.exception(f"❌ Erreur lors du traitement: {e}")
                await ctx.send(f"❌ Une erreur est survenue : {e}")


async def setup(bot):
    await bot.add_cog(Soundboard(bot))
