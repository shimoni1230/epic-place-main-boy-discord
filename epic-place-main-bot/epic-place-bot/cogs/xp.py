import discord
from discord.ext import commands
from discord import app_commands
import time
import random
import config
from database import get_user, update_user, add_xp, add_coins, init_db

class XP(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.shop_items = {
            "VIP Role (7 ימים)": 5000,
            "צבע מותאם אישית": 3000,
            "טיקט עדיפות": 2000,
            "כפל XP ליום": 4000,
            "אמוג'י מותאם": 1500
        }

    async def cog_load(self):
        await init_db()

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return

        user = await get_user(message.author.id, message.guild.id)
        now = int(time.time())

        # XP cooldown
        if now - user["last_xp"] >= config.XP_COOLDOWN:
            leveled_up, new_level = await add_xp(
                message.author.id,
                message.guild.id,
                config.XP_PER_MESSAGE
            )
            await update_user(message.author.id, message.guild.id, last_xp=now)

            if leveled_up:
                embed = discord.Embed(
                    title="🎉 עלית רמה!",
                    description=f"{message.author.mention} עלית לרמה **{new_level}**!",
                    color=discord.Color.gold()
                )
                await message.channel.send(embed=embed, delete_after=10)

        # Random drop
        if random.random() < config.DROP_CHANCE:
            coins = random.randint(config.DROP_MIN_COINS, config.DROP_MAX_COINS)
            await add_coins(message.author.id, message.guild.id, coins)
            embed = discord.Embed(
                title="🎁 דרופ!",
                description=f"{message.author.mention} מצא **{coins}** מטבעות!",
                color=discord.Color.green()
            )
            await message.channel.send(embed=embed, delete_after=15)

    @app_commands.command(name="xp", description="בדיקת XP ורמה שלך")
    async def check_xp(self, interaction: discord.Interaction, member: discord.Member = None):
        member = member or interaction.user
        user = await get_user(member.id, interaction.guild.id)

        next_level_xp = user["level"] * 100
        progress = int((user["xp"] / next_level_xp) * 20)
        bar = "█" * progress + "░" * (20 - progress)

        embed = discord.Embed(
            title=f"📊 סטטיסטיקות של {member.display_name}",
            color=discord.Color.blue()
        )
        embed.add_field(name="רמה", value=f"**{user['level']}**", inline=True)
        embed.add_field(name="XP", value=f"**{user['xp']}** / {next_level_xp}", inline=True)
        embed.add_field(name="מטבעות", value=f"**{user['coins']}** 🪙", inline=True)
        embed.add_field(name="התקדמות", value=f"`{bar}`", inline=False)
        embed.add_field(name="הודעות", value=f"{user['messages']}", inline=True)
        embed.set_thumbnail(url=member.display_avatar.url)

        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="shop", description="חנות XP / מטבעות")
    async def shop(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="🛒 חנות Epic Place",
            description="השתמש ב-`/buy <שם פריט>` כדי לקנות",
            color=discord.Color.purple()
        )
        for item, price in self.shop_items.items():
            embed.add_field(name=item, value=f"**{price}** 🪙", inline=False)

        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="buy", description="קניית פריט מהחנות")
    @app_commands.describe(item="שם הפריט שברצונך לקנות")
    async def buy(self, interaction: discord.Interaction, item: str):
        item = item.strip()
        # Find matching item (case insensitive + partial)
        matched = None
        for shop_item in self.shop_items:
            if item.lower() in shop_item.lower():
                matched = shop_item
                break

        if not matched:
            await interaction.response.send_message("❌ הפריט לא נמצא בחנות.", ephemeral=True)
            return

        price = self.shop_items[matched]
        user = await get_user(interaction.user.id, interaction.guild.id)

        if user["coins"] < price:
            await interaction.response.send_message(
                f"❌ אין לך מספיק מטבעות. חסרים לך **{price - user['coins']}** 🪙",
                ephemeral=True
            )
            return

        from database import remove_coins
        success = await remove_coins(interaction.user.id, interaction.guild.id, price)
        if success:
            await interaction.response.send_message(
                f"✅ קנית **{matched}** בהצלחה תמורת **{price}** 🪙!\n"
                f"פנה לצוות כדי לקבל את הפריט."
            )
        else:
            await interaction.response.send_message("❌ שגיאה בקנייה.", ephemeral=True)

    @app_commands.command(name="daily", description="קבלת מטבעות יומיים")
    async def daily(self, interaction: discord.Interaction):
        # Simple daily - in production you'd track last claim
        await add_coins(interaction.user.id, interaction.guild.id, config.DAILY_COINS)
        await interaction.response.send_message(
            f"🎁 קיבלת **{config.DAILY_COINS}** מטבעות יומיים!"
        )

async def setup(bot):
    await bot.add_cog(XP(bot))
