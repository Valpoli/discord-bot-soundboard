# main.py
import asyncio
import logging
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

# Configuration du logging - uniquement WARNING pour le bot Discord
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

# Réduire le bruit des bibliothèques tierces
logging.getLogger("discord").setLevel(logging.WARNING)
logging.getLogger("discord.http").setLevel(logging.WARNING)
logging.getLogger("discord.gateway").setLevel(logging.WARNING)
logging.getLogger("discord.client").setLevel(logging.WARNING)
logging.getLogger("discord.ext.commands.bot").setLevel(logging.WARNING)

# Charger .env
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID"))

intents = discord.Intents.default()
intents.guilds = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"✅ Bot connecté en tant que {bot.user}")
    try:
        # Synchroniser les slash commands sur votre serveur (instantané)
        guild = discord.Object(id=GUILD_ID)
        bot.tree.copy_global_to(guild=guild)
        synced = await bot.tree.sync(guild=guild)
        print(f"✅ {len(synced)} slash command(s) synchronisée(s)")
        print("💡 Utilisez /sound ou !sound")
    except Exception as e:
        print(f"❌ Erreur lors de la synchronisation: {e}")


# ---------------------
# Charger les cogs
# ---------------------
async def main():
    async with bot:
        await bot.load_extension("cogs.simple_commands")
        await bot.load_extension("cogs.soundboard")
        await bot.start(TOKEN)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Arrêt du bot...")
