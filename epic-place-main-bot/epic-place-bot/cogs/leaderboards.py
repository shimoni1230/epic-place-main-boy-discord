import discord
from discord.ext import commands
from discord import app_commands
import aiosqlite
from database import DB_PATH

class Leaderboards(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="leaderboard-xp", description="מובילי XP בשרת")
    async def xp_leaderboard(self, interaction: discord.Interaction):
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute(
                """SELECT user_id, level, xp, messages 
                   FROM users 
                   WHERE guild_id = ? 
                   ORDER BY level DESC, xp DESC 
                   LIMIT 10""",
                (interaction.guild.id,)
            ) as cursor:
                rows = await cursor.fetchall()

        if not rows:
            await interaction.response.send_message("אין עדיין נתונים.")
            return

        description = ""
        medals = ["🥇", "🥈", "🥉"] + ["▫️"] * 7

        for i, (user_id, level, xp, messages) in enumerate(rows):
            member = interaction.guild.get_member(user_id)
            name = member.display_name if member else f"User {user_id}"
            description += f"{medals[i]} **{name}** - רמה {level} | {xp} XP | {messages} הודעות\n"

        embed = discord.Embed(
            title="🏆 מובילי XP - Epic Place",
            description=description,
            color=discord.Color.gold()
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="leaderboard-tickets", description="מובילי טיקטים בצוות")
    async def tickets_leaderboard(self, interaction: discord.Interaction):
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute(
                """SELECT user_id, claimed, closed 
                   FROM staff_tickets 
                   WHERE guild_id = ? 
                   ORDER BY claimed DESC 
                   LIMIT 10""",
                (interaction.guild.id,)
            ) as cursor:
                rows = await cursor.fetchall()

        if not rows:
            await interaction.response.send_message("אין עדיין נתוני טיקטים של צוות.")
            return

        description = ""
        medals = ["🥇", "🥈", "🥉"] + ["▫️"] * 7

        for i, (user_id, claimed, closed) in enumerate(rows):
            member = interaction.guild.get_member(user_id)
            name = member.display_name if member else f"User {user_id}"
            description += f"{medals[i]} **{name}** - לקח {claimed} | סגר {closed}\n"

        embed = discord.Embed(
            title="🎫 מובילי טיקטים - צוות",
            description=description,
            color=discord.Color.blue()
        )
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(Leaderboards(bot))
