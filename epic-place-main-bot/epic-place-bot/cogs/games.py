import discord
from discord.ext import commands
from discord import app_commands
import random
from database import add_coins

class Games(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.active_games = {}  # channel_id: {number, host, attempts}

    @app_commands.command(name="guess", description="התחל משחק נחש את המספר")
    @app_commands.describe(max_number="המספר המקסימלי (ברירת מחדל 100)")
    async def start_guess(self, interaction: discord.Interaction, max_number: app_commands.Range[int, 10, 1000] = 100):
        channel_id = interaction.channel.id

        if channel_id in self.active_games:
            await interaction.response.send_message("❌ כבר יש משחק פעיל בערוץ הזה!", ephemeral=True)
            return

        number = random.randint(1, max_number)
        self.active_games[channel_id] = {
            "number": number,
            "host": interaction.user.id,
            "attempts": 0,
            "max": max_number
        }

        embed = discord.Embed(
            title="🔢 נחש את המספר!",
            description=f"אני חושב על מספר בין **1** ל-**{max_number}**\n"
                        f"כתבו את הניחוש שלכם בצ'אט!\n"
                        f"מי שמנחש נכון מקבל **200** מטבעות 🪙",
            color=discord.Color.blue()
        )
        embed.set_footer(text=f"התחיל על ידי {interaction.user.display_name}")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="guess-stop", description="עצור את משחק נחש את המספר")
    async def stop_guess(self, interaction: discord.Interaction):
        channel_id = interaction.channel.id
        if channel_id not in self.active_games:
            await interaction.response.send_message("❌ אין משחק פעיל בערוץ הזה.", ephemeral=True)
            return

        game = self.active_games[channel_id]
        if interaction.user.id != game["host"] and not interaction.user.guild_permissions.manage_messages:
            await interaction.response.send_message("❌ רק מי שהתחיל את המשחק או מודרטור יכול לעצור אותו.", ephemeral=True)
            return

        number = game["number"]
        del self.active_games[channel_id]
        await interaction.response.send_message(f"🛑 המשחק נעצר. המספר היה **{number}**")

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return

        channel_id = message.channel.id
        if channel_id not in self.active_games:
            return

        try:
            guess = int(message.content.strip())
        except ValueError:
            return

        game = self.active_games[channel_id]
        game["attempts"] += 1
        number = game["number"]

        if guess == number:
            del self.active_games[channel_id]
            await add_coins(message.author.id, message.guild.id, 200)
            embed = discord.Embed(
                title="🎉 ניחשת נכון!",
                description=f"{message.author.mention} ניחש את המספר **{number}**!\n"
                            f"מספר ניסיונות: **{game['attempts']}**\n"
                            f"קיבלת **200** מטבעות 🪙",
                color=discord.Color.green()
            )
            await message.channel.send(embed=embed)
        elif guess < number:
            await message.add_reaction("⬆️")
        else:
            await message.add_reaction("⬇️")

async def setup(bot):
    await bot.add_cog(Games(bot))
