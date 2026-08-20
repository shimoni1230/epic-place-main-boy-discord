import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime, timezone, timedelta
import config

class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="h")
    async def help_staff(self, ctx: commands.Context):
        """מתייג Staff + High Staff"""
        staff = discord.utils.get(ctx.guild.roles, name=config.STAFF_ROLE_NAME)
        high_staff = discord.utils.get(ctx.guild.roles, name=config.HIGH_STAFF_ROLE_NAME)

        mentions = []
        if staff:
            mentions.append(staff.mention)
        if high_staff:
            mentions.append(high_staff.mention)

        if not mentions:
            await ctx.send("❌ לא נמצאו רולי Staff / High Staff. בדוק את config.py")
            return

        await ctx.send(f"🔔 קריאה לצוות: {' '.join(mentions)}")

    @app_commands.command(name="veteran", description="בדיקה אם המשתמש Veteran (מעל חודש בשרת)")
    @app_commands.describe(member="המשתמש לבדיקה")
    async def veteran(self, interaction: discord.Interaction, member: discord.Member = None):
        member = member or interaction.user

        if not member.joined_at:
            await interaction.response.send_message("❌ לא ניתן לבדוק את תאריך ההצטרפות.", ephemeral=True)
            return

        joined = member.joined_at
        now = datetime.now(timezone.utc)
        days_in_server = (now - joined).days

        is_veteran = days_in_server >= 30

        embed = discord.Embed(
            title="🎖️ בדיקת Veteran",
            color=discord.Color.green() if is_veteran else discord.Color.orange()
        )
        embed.add_field(name="משתמש", value=member.mention, inline=True)
        embed.add_field(name="ימים בשרת", value=f"**{days_in_server}** ימים", inline=True)
        embed.add_field(
            name="סטטוס",
            value="✅ **Veteran** (מעל חודש)" if is_veteran else "❌ עדיין לא Veteran",
            inline=False
        )
        embed.add_field(
            name="הצטרף בתאריך",
            value=f"<t:{int(joined.timestamp())}:D>",
            inline=False
        )
        embed.set_thumbnail(url=member.display_avatar.url)

        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="help", description="רשימת כל הפקודות של הבוט")
    async def help_command(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="📖 עזרה - Epic Place Main Bot",
            description="כל הפקודות זמינות כ-Slash Commands (חוץ מ-`!h`)",
            color=discord.Color.blurple()
        )

        embed.add_field(
            name="📊 XP & כלכלה",
            value="`/xp` - בדיקת XP\n"
                  "`/shop` - חנות\n"
                  "`/buy` - קניית פריט\n"
                  "`/daily` - מטבעות יומיים\n"
                  "`/balance` - יתרת מטבעות",
            inline=False
        )
        embed.add_field(
            name="🎰 קזינו",
            value="`/coinflip` - הטלת מטבע\n"
                  "`/slots` - מכונת מזל\n"
                  "`/dice` - קוביות",
            inline=False
        )
        embed.add_field(
            name="🎮 משחקים",
            value="`/guess` - נחש את המספר\n"
                  "`/guess-stop` - עצור משחק",
            inline=False
        )
        embed.add_field(
            name="🎉 הגרלות",
            value="`/giveaway` - יצירת הגרלה (סטאף)",
            inline=False
        )
        embed.add_field(
            name="🎫 טיקטים",
            value="`/ticket-panel` - פאנל טיקטים (אדמין)",
            inline=False
        )
        embed.add_field(
            name="📈 לוחות מובילים",
            value="`/leaderboard-xp` - מובילי XP\n"
                  "`/leaderboard-tickets` - מובילי טיקטים (צוות)",
            inline=False
        )
        embed.add_field(
            name="🛠️ אחר",
            value="`/veteran` - בדיקת Veteran\n"
                  "`!h` - תיוג Staff + High Staff",
            inline=False
        )

        embed.set_footer(text="Epic Place Main Bot")
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(Utility(bot))
