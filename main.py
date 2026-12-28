import os
import discord

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError("Discord token is missing!")

intents = discord.Intents.default()

bot = discord.Client(intents=intents)


@bot.event
async def on_ready():
    print(f"Server-Police is online as {bot.user}!")


bot.run(TOKEN)
