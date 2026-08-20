import discord
from discord.ext import commands
from discord import app_commands
import asyncio
import os
from dotenv import load_dotenv
import config

load_dotenv()

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True
intents.guild_messages = True

bot = commands.Bot(
    command_prefix=config.PREFIX,
    intents=intents,
    help_command=None
)

@bot.event
async def on_ready():
    print(f"✅ {bot.user} is online!")
    print(f"📦 Loaded in {len(bot.guilds)} servers")
    
    # Sync slash commands
    try:
        synced = await bot.tree.sync()
        print(f"✅ Synced {len(synced)} slash commands")
    except Exception as e:
        print(f"❌ Failed to sync commands: {e}")

    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="Epic Place | /help"
        )
    )

@bot.event
async def on_member_update(before: discord.Member, after: discord.Member):
    # Booster notification
    if before.premium_since is None and after.premium_since is not None:
        channel = discord.utils.get(after.guild.text_channels, name=config.BOOSTER_CHANNEL_NAME)
        if channel:
            embed = discord.Embed(
                title="🚀 תודה על הבוסט!",
                description=f"**{after.mention}** בסט את השרת!\nתודה רבה על התמיכה ❤️",
                color=discord.Color.purple()
            )
            embed.set_thumbnail(url=after.display_avatar.url)
            await channel.send(embed=embed)

async def load_cogs():
    cogs = [
        "cogs.xp",
        "cogs.casino",
        "cogs.games",
        "cogs.giveaways",
        "cogs.tickets",
        "cogs.utility",
        "cogs.leaderboards"
    ]
    for cog in cogs:
        try:
            await bot.load_extension(cog)
            print(f"✅ Loaded {cog}")
        except Exception as e:
            print(f"❌ Failed to load {cog}: {e}")

async def main():
    async with bot:
        await load_cogs()
        token = os.getenv("DISCORD_TOKEN")
        if not token:
            print("❌ ERROR: No DISCORD_TOKEN found in .env file!")
            return
        await bot.start(token)

if __name__ == "__main__":
    asyncio.run(main())
