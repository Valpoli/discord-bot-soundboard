# cogs/simple_commands.py
import random

import discord
from discord import app_commands
from discord.ext import commands


class SimpleCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="test", description="Commande de test pour voir si le bot répond")
    async def test(self, interaction: discord.Interaction):
        await interaction.response.send_message("✅ Le bot fonctionne correctement !")

    @commands.command(name="test")
    async def test_prefix(self, ctx):
        await ctx.send("✅ Le bot fonctionne correctement !")

    @commands.command(name="myggs")
    async def punchline(self, ctx):
        punchlines = ["💥 Boom! Ça envoie!", "😂 Trop fort!", "🔥 C'est chaud!"]
        await ctx.send(random.choice(punchlines))


async def setup(bot):
    await bot.add_cog(SimpleCommands(bot))
