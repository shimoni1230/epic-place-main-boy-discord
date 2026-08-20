import discord
from discord.ext import commands
from discord import app_commands
from datetime import timedelta
import aiosqlite
from database import DB_PATH
import config

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.select(
        placeholder="בחר סוג טיקט...",
        custom_id="ticket_select",
        options=[
            discord.SelectOption(label="זכייה", value="win", emoji="🏆", description="תביעת זכייה / פרס"),
            discord.SelectOption(label="שאלה / עזרה", value="help", emoji="❓", description="שאלה כללית או עזרה"),
            discord.SelectOption(label="דווח על צוות", value="report", emoji="🚨", description="דיווח על חבר צוות"),
            discord.SelectOption(label="פנייה להנהלה", value="management", emoji="👑", description="פנייה להנהלה בלבד"),
        ]
    )
    async def select_callback(self, interaction: discord.Interaction, select: discord.ui.Select):
        category_type = select.values[0]
        await create_ticket(interaction, category_type)


class TicketControls(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="קח טיקט", style=discord.ButtonStyle.green, custom_id="claim_ticket", emoji="✋")
    async def claim(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Check if staff
        staff_role = discord.utils.get(interaction.guild.roles, name=config.STAFF_ROLE_NAME)
        high_staff = discord.utils.get(interaction.guild.roles, name=config.HIGH_STAFF_ROLE_NAME)
        managers = discord.utils.get(interaction.guild.roles, name=config.MANAGERS_ROLE_NAME)

        is_staff = False
        if staff_role and staff_role in interaction.user.roles:
            is_staff = True
        if high_staff and high_staff in interaction.user.roles:
            is_staff = True
        if managers and managers in interaction.user.roles:
            is_staff = True

        if not is_staff:
            await interaction.response.send_message("❌ רק צוות יכול לקחת טיקטים.", ephemeral=True)
            return

        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute(
                "SELECT claimed_by, user_id FROM tickets WHERE channel_id = ?",
                (interaction.channel.id,)
            ) as cursor:
                row = await cursor.fetchone()

            if not row:
                await interaction.response.send_message("❌ טיקט לא נמצא במסד הנתונים.", ephemeral=True)
                return

            claimed_by, opener_id = row
            if claimed_by:
                claimer = interaction.guild.get_member(claimed_by)
                await interaction.response.send_message(
                    f"❌ הטיקט כבר נלקח על ידי {claimer.mention if claimer else 'מישהו'}.",
                    ephemeral=True
                )
                return

            await db.execute(
                "UPDATE tickets SET claimed_by = ? WHERE channel_id = ?",
                (interaction.user.id, interaction.channel.id)
            )
            # Update staff stats
            await db.execute("""
                INSERT INTO staff_tickets (user_id, guild_id, claimed)
                VALUES (?, ?, 1)
                ON CONFLICT(user_id, guild_id) DO UPDATE SET claimed = claimed + 1
            """, (interaction.user.id, interaction.guild.id))
            await db.commit()

        await interaction.channel.send(f"✋ {interaction.user.mention} לקח את הטיקט.")
        await interaction.response.send_message("✅ לקחת את הטיקט בהצלחה!", ephemeral=True)

    @discord.ui.button(label="סגור טיקט", style=discord.ButtonStyle.red, custom_id="close_ticket", emoji="🔒")
    async def close(self, interaction: discord.Interaction, button: discord.ui.Button):
        staff_role = discord.utils.get(interaction.guild.roles, name=config.STAFF_ROLE_NAME)
        high_staff = discord.utils.get(interaction.guild.roles, name=config.HIGH_STAFF_ROLE_NAME)
        managers = discord.utils.get(interaction.guild.roles, name=config.MANAGERS_ROLE_NAME)

        is_staff = any([
            staff_role and staff_role in interaction.user.roles,
            high_staff and high_staff in interaction.user.roles,
            managers and managers in interaction.user.roles,
            interaction.user.guild_permissions.administrator
        ])

        # Also allow the opener to close
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute(
                "SELECT user_id, claimed_by FROM tickets WHERE channel_id = ?",
                (interaction.channel.id,)
            ) as cursor:
                row = await cursor.fetchone()

            if not row:
                await interaction.response.send_message("❌ טיקט לא נמצא.", ephemeral=True)
                return

            opener_id, claimed_by = row
            if not is_staff and interaction.user.id != opener_id:
                await interaction.response.send_message("❌ אין לך הרשאה לסגור את הטיקט.", ephemeral=True)
                return

            await db.execute(
                "UPDATE tickets SET status = 'closed' WHERE channel_id = ?",
                (interaction.channel.id,)
            )
            if claimed_by:
                await db.execute("""
                    INSERT INTO staff_tickets (user_id, guild_id, closed)
                    VALUES (?, ?, 1)
                    ON CONFLICT(user_id, guild_id) DO UPDATE SET closed = closed + 1
                """, (claimed_by, interaction.guild.id))
            await db.commit()

        await interaction.response.send_message("🔒 הטיקט ייסגר בעוד 5 שניות...")
        await discord.utils.sleep_until(discord.utils.utcnow() + timedelta(seconds=5))
        try:
            await interaction.channel.delete(reason=f"Ticket closed by {interaction.user}")
        except:
            pass


async def create_ticket(interaction: discord.Interaction, category_type: str):
    guild = interaction.guild
    user = interaction.user

    # Check if user already has open ticket
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT channel_id FROM tickets WHERE user_id = ? AND guild_id = ? AND status = 'open'",
            (user.id, guild.id)
        ) as cursor:
            existing = await cursor.fetchone()
            if existing:
                channel = guild.get_channel(existing[0])
                if channel:
                    await interaction.response.send_message(
                        f"❌ כבר יש לך טיקט פתוח: {channel.mention}",
                        ephemeral=True
                    )
                    return

    category_names = {
        "win": "זכייה",
        "help": "שאלה-עזרה",
        "report": "דיווח-צוות",
        "management": "הנהלה"
    }
    cat_name = category_names.get(category_type, "טיקט")

    # Find or create tickets category
    category = discord.utils.get(guild.categories, name=config.TICKET_CATEGORY_NAME)
    if not category:
        category = await guild.create_category(config.TICKET_CATEGORY_NAME)

    # Permissions
    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        user: discord.PermissionOverwrite(view_channel=True, send_messages=True, attach_files=True, embed_links=True),
        guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True)
    }

    # Add staff roles
    staff_role = discord.utils.get(guild.roles, name=config.STAFF_ROLE_NAME)
    high_staff = discord.utils.get(guild.roles, name=config.HIGH_STAFF_ROLE_NAME)
    managers = discord.utils.get(guild.roles, name=config.MANAGERS_ROLE_NAME)

    if category_type == "management":
        # Only Managers can see
        if managers:
            overwrites[managers] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
    else:
        # Staff + High Staff + Managers
        if staff_role:
            overwrites[staff_role] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
        if high_staff:
            overwrites[high_staff] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
        if managers:
            overwrites[managers] = discord.PermissionOverwrite(view_channel=True, send_messages=True)

    channel_name = f"ticket-{cat_name}-{user.name}"[:100]
    channel = await guild.create_text_channel(
        name=channel_name,
        category=category,
        overwrites=overwrites,
        topic=f"טיקט של {user} | סוג: {cat_name}"
    )

    # Save to DB
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO tickets (channel_id, user_id, guild_id, category) VALUES (?, ?, ?, ?)",
            (channel.id, user.id, guild.id, category_type)
        )
        await db.commit()

    embed = discord.Embed(
        title=f"🎫 טיקט חדש - {cat_name}",
        description=f"שלום {user.mention}!\nצוות יגיע אליך בהקדם.\n\n"
                    f"**סוג:** {cat_name}\n"
                    f"לחץ על הכפתורים למטה לניהול הטיקט.",
        color=discord.Color.blue()
    )
    embed.set_footer(text=f"ID: {user.id}")

    await channel.send(content=f"{user.mention}", embed=embed, view=TicketControls())

    # Ping relevant staff
    if category_type == "management" and managers:
        await channel.send(f"{managers.mention} - פנייה חדשה להנהלה")
    elif staff_role:
        await channel.send(f"{staff_role.mention} - טיקט חדש")

    await interaction.response.send_message(
        f"✅ הטיקט שלך נוצר: {channel.mention}",
        ephemeral=True
    )


class Tickets(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_load(self):
        self.bot.add_view(TicketView())
        self.bot.add_view(TicketControls())

    @app_commands.command(name="ticket-panel", description="שלח את פאנל פתיחת הטיקטים")
    @app_commands.default_permissions(administrator=True)
    async def ticket_panel(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="🎫 מערכת טיקטים - Epic Place",
            description="בחר את סוג הטיקט מהתפריט למטה:\n\n"
                        "🏆 **זכייה** - תביעת פרס / זכייה\n"
                        "❓ **שאלה / עזרה** - שאלות כלליות\n"
                        "🚨 **דווח על צוות** - דיווח על חבר צוות\n"
                        "👑 **פנייה להנהלה** - רק הנהלה רואה",
            color=discord.Color.blurple()
        )
        embed.set_footer(text="Epic Place Main Bot")
        await interaction.response.send_message(embed=embed, view=TicketView())

async def setup(bot):
    await bot.add_cog(Tickets(bot))
