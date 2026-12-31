
import os
import discord
from datetime import timedelta
from database import database
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError("Discord token is missing!")

intents = discord.Intents.default()
intents.members = True
intents.auto_moderation_execution = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    await database.connect()
    print("Neon database connected!")
    print(f"Server-Police is online as {bot.user}!")
    print("Automatic moderation timeout is enabled.")
        try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash command(s).")
    except Exception as error:
        print(f"Slash command sync failed: {error}")


@bot.event
async def on_automod_action_execution(execution):
    # Only respond when Discord posts an AutoMod alert.
    if execution.action.type != discord.AutoModActionType.send_alert_message:
        return

    try:
        guild = execution.guild

        # Find the user Discord flagged.
        member = guild.get_member(execution.user_id)

        if member is None:
            member = await guild.fetch_member(execution.user_id)

        # Do not attempt to moderate the server owner.
        if member.id == guild.owner_id:
            print("Cannot timeout the server owner.")
            return

        # Discord's maximum timeout duration is 28 days.
        timeout_until = discord.utils.utcnow() + timedelta(days=28)

        await member.timeout(
            timeout_until,
            reason="Discord AutoMod flagged an inappropriate message."
        )

        print(
            f"Timed out {member} for a Discord AutoMod alert."
        )

    except discord.Forbidden:
        print("Missing permission to timeout this member.")

    except discord.NotFound:
        print("The flagged member could not be found.")

    except discord.HTTPException as error:
        print(f"AutoMod timeout error: {error}")


@bot.tree.command(name="wipe", description="deletes a chosen number of messages")
async def delete_messages(interaction: discord.Interaction, amount: int):
    if not 1 <= amount <= 100:
        await interaction.response.send_message("You can only delete up to 100 messages at a time.", ephemeral=True)
        return
    
    await interaction.response.defer(ephemeral=True)

    try:
       
        deleted = await interaction.channel.purge(limit=amount)
      
        await interaction.followup.send(f"Successfully deleted {len(deleted)} messages.")
    except discord.Forbidden:
       
        await interaction.followup.send("I cannot delete messages here. Please make sure my bot role has 'Manage Messages' enabled!")
    except Exception as e:
        await interaction.followup.send(f"An error occurred: {e}")



bot.run(TOKEN)
