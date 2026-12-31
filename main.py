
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


# --------------------------------------------------
# GAMER HUB COMMUNITY RULES
# --------------------------------------------------

RULES_DESCRIPTION = """To ensure a safe, organized, and welcoming community for everyone, all members are required to follow these rules.

**Violations may result in a warning, mute, kick, or ban depending on severity. Staff decisions are final.**

__**1. English Only**__
All public channels are strictly English-only to ensure effective moderation and prevent miscommunications with translation tools.
↳ **Action:** *Warning & reminder to switch to English.*

__**2. No Harassment or Discrimination**__
Hate speech, bullying, racism, sexism, homophobia, and transphobia are strictly prohibited. Always respect identity and pronouns.
↳ **Action:** *Immediate Mute, Permanent Ban and/or Warn.*

__**3. Mutual Respect & Conduct**__
Keep discussions civil. Do not instigate arguments, troll, or cause drama for entertainment. Always comply with staff directions. Disrespect and hostility toward members or staff are zero-tolerance.
↳ **Action:** *Warning, Chat Restriction, and/or Mute.*

__**4. Do Not DM Staff Members**__
Do not message staff privately for support, questions, or suggestions. Use the designated public channels or open a support ticket.
↳ **Action:** *Warning & Ticket Ban.*

__**5. No Spam or Self-Promotion**__
Do not (multi-line) spam text, emotes, or links. Unauthorized promotion (server invites, social media, or other hosts) is strictly forbidden.
↳ **Action:** *Warning (Immediate Ban for advertising competitors/hosts).*

__**6. No NSFW / Obscene Content**__
Nudity, sexually explicit material, graphic violence, or disturbing media of any kind is zero-tolerance.
↳ **Action:** *Mute, Immediate Ban and/or Warning.*

__**7. Use Channels Appropriately**__
Keep discussions relevant to the channel topic. Do not flood chat with support requests, please use tickets for faster response times.
↳ **Action:** *Warning & channel redirection.*

__**8. No Malicious Activity**__
Do not share, promote, or discuss exploits, hacks, pirated tools, or any illegal/unethical behavior.
↳ **Action:** *Warning, Mute, or Ban depending on severity.*

__**9. Common Sense & Staff Cooperation**__
Use common sense. Bending rules, looking for loopholes, deliberately spamming excessive requests, or wasting staff time is prohibited. Staff reserve the right to deny assistance and close tickets if a user is uncooperative, demanding, or disruptive.
↳ **Action:** *Immediate denial of support, Ticket/Chat Ban, and/or Mute.*

__**10. Reporting Violations**__
If you witness any rule violations, please open a support ticket or notify a moderator directly rather than escalating the situation in chat."""


# --------------------------------------------------
# BOT STARTUP AND SLASH COMMAND SYNC
# --------------------------------------------------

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


# --------------------------------------------------
# AUTOMATIC MODERATION
# --------------------------------------------------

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

        print(f"Timed out {member} for a Discord AutoMod alert.")

    except discord.Forbidden:
        print("Missing permission to timeout this member.")

    except discord.NotFound:
        print("The flagged member could not be found.")

    except discord.HTTPException as error:
        print(f"AutoMod timeout error: {error}")


# --------------------------------------------------
# WIPE SLASH COMMAND
# --------------------------------------------------

@bot.tree.command(
    name="wipe",
    description="deletes a chosen number of messages"
)
async def delete_messages(interaction: discord.Interaction, amount: int):
    if not 1 <= amount <= 100:
        await interaction.response.send_message(
            "You can only delete up to 100 messages at a time.",
            ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True)

    try:
        deleted = await interaction.channel.purge(limit=amount)

        await interaction.followup.send(
            f"Successfully deleted {len(deleted)} messages."
        )

    except discord.Forbidden:
        await interaction.followup.send(
            "I cannot delete messages here. Please make sure my bot role "
            "has 'Manage Messages' enabled!"
        )

    except Exception as error:
        await interaction.followup.send(
            f"An error occurred: {error}"
        )


# --------------------------------------------------
# RULES SLASH COMMAND
# --------------------------------------------------

@bot.tree.command(
    name="rules",
    description="Posts the Gamer Hub community rules"
)
async def post_rules(interaction: discord.Interaction):

    rules_embed = discord.Embed(
        title="📜 Community Rules & Guidelines",
        description=RULES_DESCRIPTION,
        color=discord.Color.from_rgb(133, 76, 158)
    )

    rules_embed.set_footer(
        text="General Discord Guidelines • Thank you for keeping our community safe!"
    )

    try:
        await interaction.response.send_message(
            embed=rules_embed
        )

    except discord.Forbidden:
        await interaction.response.send_message(
            "I need the Embed Links permission in this channel to post the rules.",
            ephemeral=True
        )


# --------------------------------------------------
# START SERVER-POLICE
# --------------------------------------------------

bot.run(TOKEN)
