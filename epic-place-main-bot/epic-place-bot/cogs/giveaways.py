import discord
from discord.ext import commands, tasks
from discord import app_commands
import time
import random
import aiosqlite
from database import DB_PATH

class Giveaways(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.check_giveaways.start()

    def cog_unload(self):
        self.check_giveaways.cancel()

    @app_commands.command(name="giveaway", description="צור הגרלה חדשה")
    @app_commands.describe(
        prize="הפרס",
        duration="משך ההגרלה בדקות",
        winners="מספר זוכים"
    )
    @app_commands.default_permissions(manage_guild=True)
    async def create_giveaway(
        self,
        interaction: discord.Interaction,
        prize: str,
        duration: app_commands.Range[int, 1, 10080] = 60,
        winners: app_commands.Range[int, 1, 20] = 1
    ):
        end_time = int(time.time()) + (duration * 60)

        embed = discord.Embed(
            title="🎉 הגרלה חדשה!",
            description=f"**פרס:** {prize}\n"
                        f"**מספר זוכים:** {winners}\n"
                        f"**נגמר ב:** <t:{end_time}:R>\n\n"
                        f"לחץ על 🎉 כדי להשתתף!",
            color=discord.Color.gold()
        )
        embed.set_footer(text=f"נוצר על ידי {interaction.user.display_name}")

        await interaction.response.send_message(embed=embed)
        msg = await interaction.original_response()
        await msg.add_reaction("🎉")

        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                """INSERT INTO giveaways 
                   (message_id, channel_id, guild_id, prize, winners_count, end_time, host_id)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (msg.id, interaction.channel.id, interaction.guild.id, prize, winners, end_time, interaction.user.id)
            )
            await db.commit()

    @tasks.loop(seconds=30)
    async def check_giveaways(self):
        now = int(time.time())
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute(
                "SELECT giveaway_id, message_id, channel_id, guild_id, prize, winners_count FROM giveaways WHERE ended = 0 AND end_time <= ?",
                (now,)
            ) as cursor:
                rows = await cursor.fetchall()

            for row in rows:
                giveaway_id, message_id, channel_id, guild_id, prize, winners_count = row
                try:
                    channel = self.bot.get_channel(channel_id)
                    if not channel:
                        continue
                    message = await channel.fetch_message(message_id)
                    reaction = discord.utils.get(message.reactions, emoji="🎉")
                    if not reaction:
                        users = []
                    else:
                        users = [u async for u in reaction.users() if not u.bot]

                    if not users:
                        await channel.send(f"ההגרלה על **{prize}** הסתיימה ללא משתתפים.")
                    else:
                        winners = random.sample(users, min(winners_count, len(users)))
                        winners_mention = ", ".join(w.mention for w in winners)
                        embed = discord.Embed(
                            title="🎊 ההגרלה הסתיימה!",
                            description=f"**פרס:** {prize}\n**זוכים:** {winners_mention}",
                            color=discord.Color.green()
                        )
                        await channel.send(embed=embed)

                    await db.execute("UPDATE giveaways SET ended = 1 WHERE giveaway_id = ?", (giveaway_id,))
                    await db.commit()
                except Exception as e:
                    print(f"Giveaway error: {e}")

    @check_giveaways.before_loop
    async def before_check(self):
        await self.bot.wait_until_ready()

async def setup(bot):
    await bot.add_cog(Giveaways(bot))
