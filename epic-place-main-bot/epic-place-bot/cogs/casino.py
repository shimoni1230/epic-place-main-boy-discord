import discord
from discord.ext import commands
from discord import app_commands
import random
from database import get_user, add_coins, remove_coins

class Casino(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="balance", description="בדיקת יתרת מטבעות")
    async def balance(self, interaction: discord.Interaction, member: discord.Member = None):
        member = member or interaction.user
        user = await get_user(member.id, interaction.guild.id)
        embed = discord.Embed(
            title=f"💰 יתרה של {member.display_name}",
            description=f"**{user['coins']}** 🪙",
            color=discord.Color.gold()
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="coinflip", description="הטלת מטבע - הימור")
    @app_commands.describe(amount="סכום ההימור", choice="עץ או פלי")
    @app_commands.choices(choice=[
        app_commands.Choice(name="עץ", value="heads"),
        app_commands.Choice(name="פלי", value="tails")
    ])
    async def coinflip(self, interaction: discord.Interaction, amount: int, choice: app_commands.Choice[str]):
        if amount < 10:
            await interaction.response.send_message("❌ מינימום הימור: 10 מטבעות", ephemeral=True)
            return

        user = await get_user(interaction.user.id, interaction.guild.id)
        if user["coins"] < amount:
            await interaction.response.send_message("❌ אין לך מספיק מטבעות!", ephemeral=True)
            return

        result = random.choice(["heads", "tails"])
        won = result == choice.value

        if won:
            await add_coins(interaction.user.id, interaction.guild.id, amount)
            embed = discord.Embed(
                title="🎉 ניצחת!",
                description=f"התוצאה: **{'עץ' if result == 'heads' else 'פלי'}**\nזכית ב-**{amount}** 🪙",
                color=discord.Color.green()
            )
        else:
            await remove_coins(interaction.user.id, interaction.guild.id, amount)
            embed = discord.Embed(
                title="😢 הפסדת",
                description=f"התוצאה: **{'עץ' if result == 'heads' else 'פלי'}**\nהפסדת **{amount}** 🪙",
                color=discord.Color.red()
            )

        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="slots", description="מכונת מזל")
    @app_commands.describe(amount="סכום ההימור")
    async def slots(self, interaction: discord.Interaction, amount: int):
        if amount < 20:
            await interaction.response.send_message("❌ מינימום הימור: 20 מטבעות", ephemeral=True)
            return

        user = await get_user(interaction.user.id, interaction.guild.id)
        if user["coins"] < amount:
            await interaction.response.send_message("❌ אין לך מספיק מטבעות!", ephemeral=True)
            return

        emojis = ["🍒", "🍋", "🍊", "🍇", "💎", "7️⃣"]
        result = [random.choice(emojis) for _ in range(3)]

        # Win conditions
        if result[0] == result[1] == result[2]:
            if result[0] == "💎":
                multiplier = 10
            elif result[0] == "7️⃣":
                multiplier = 7
            else:
                multiplier = 5
            win_amount = amount * multiplier
            await add_coins(interaction.user.id, interaction.guild.id, win_amount)
            color = discord.Color.green()
            title = f"🎉 JACKPOT! x{multiplier}"
            desc = f"{' | '.join(result)}\nזכית ב-**{win_amount}** 🪙"
        elif result[0] == result[1] or result[1] == result[2] or result[0] == result[2]:
            win_amount = amount * 2
            await add_coins(interaction.user.id, interaction.guild.id, win_amount)
            color = discord.Color.blue()
            title = "✨ ניצחון קטן!"
            desc = f"{' | '.join(result)}\nזכית ב-**{win_amount}** 🪙"
        else:
            await remove_coins(interaction.user.id, interaction.guild.id, amount)
            color = discord.Color.red()
            title = "😢 הפסדת"
            desc = f"{' | '.join(result)}\nהפסדת **{amount}** 🪙"

        embed = discord.Embed(title=title, description=desc, color=color)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="dice", description="משחק קוביות")
    @app_commands.describe(amount="סכום ההימור", guess="נחש מספר בין 1-6")
    async def dice(self, interaction: discord.Interaction, amount: int, guess: app_commands.Range[int, 1, 6]):
        if amount < 10:
            await interaction.response.send_message("❌ מינימום הימור: 10 מטבעות", ephemeral=True)
            return

        user = await get_user(interaction.user.id, interaction.guild.id)
        if user["coins"] < amount:
            await interaction.response.send_message("❌ אין לך מספיק מטבעות!", ephemeral=True)
            return

        roll = random.randint(1, 6)
        if roll == guess:
            win = amount * 5
            await add_coins(interaction.user.id, interaction.guild.id, win)
            embed = discord.Embed(
                title="🎲 ניצחת!",
                description=f"הקובייה נפלה על **{roll}**\nזכית ב-**{win}** 🪙",
                color=discord.Color.green()
            )
        else:
            await remove_coins(interaction.user.id, interaction.guild.id, amount)
            embed = discord.Embed(
                title="🎲 הפסדת",
                description=f"הקובייה נפלה על **{roll}** (ניחשת {guess})\nהפסדת **{amount}** 🪙",
                color=discord.Color.red()
            )

        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(Casino(bot))
