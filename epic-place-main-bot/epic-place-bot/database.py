import aiosqlite
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "bot.db")

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # Users table (XP + Coins)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                guild_id INTEGER,
                xp INTEGER DEFAULT 0,
                level INTEGER DEFAULT 1,
                coins INTEGER DEFAULT 1000,
                last_xp INTEGER DEFAULT 0,
                messages INTEGER DEFAULT 0,
                UNIQUE(user_id, guild_id)
            )
        """)

        # Tickets
        await db.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
                channel_id INTEGER,
                user_id INTEGER,
                guild_id INTEGER,
                category TEXT,
                claimed_by INTEGER DEFAULT NULL,
                status TEXT DEFAULT 'open',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Staff ticket stats
        await db.execute("""
            CREATE TABLE IF NOT EXISTS staff_tickets (
                user_id INTEGER,
                guild_id INTEGER,
                claimed INTEGER DEFAULT 0,
                closed INTEGER DEFAULT 0,
                PRIMARY KEY (user_id, guild_id)
            )
        """)

        # Giveaways
        await db.execute("""
            CREATE TABLE IF NOT EXISTS giveaways (
                giveaway_id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id INTEGER,
                channel_id INTEGER,
                guild_id INTEGER,
                prize TEXT,
                winners_count INTEGER DEFAULT 1,
                end_time INTEGER,
                host_id INTEGER,
                ended INTEGER DEFAULT 0
            )
        """)

        # Inventory / Shop items owned
        await db.execute("""
            CREATE TABLE IF NOT EXISTS inventory (
                user_id INTEGER,
                guild_id INTEGER,
                item_name TEXT,
                quantity INTEGER DEFAULT 1,
                PRIMARY KEY (user_id, guild_id, item_name)
            )
        """)

        await db.commit()

async def get_user(user_id: int, guild_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT xp, level, coins, last_xp, messages FROM users WHERE user_id = ? AND guild_id = ?",
            (user_id, guild_id)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                return {
                    "xp": row[0],
                    "level": row[1],
                    "coins": row[2],
                    "last_xp": row[3],
                    "messages": row[4]
                }
            # Create new user
            await db.execute(
                "INSERT INTO users (user_id, guild_id, coins) VALUES (?, ?, ?)",
                (user_id, guild_id, 1000)
            )
            await db.commit()
            return {"xp": 0, "level": 1, "coins": 1000, "last_xp": 0, "messages": 0}

async def update_user(user_id: int, guild_id: int, **kwargs):
    if not kwargs:
        return
    sets = ", ".join(f"{k} = ?" for k in kwargs.keys())
    values = list(kwargs.values()) + [user_id, guild_id]
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            f"UPDATE users SET {sets} WHERE user_id = ? AND guild_id = ?",
            values
        )
        await db.commit()

async def add_xp(user_id: int, guild_id: int, amount: int):
    user = await get_user(user_id, guild_id)
    new_xp = user["xp"] + amount
    new_level = user["level"]
    leveled_up = False

    # Level up check
    while new_xp >= new_level * 100:
        new_xp -= new_level * 100
        new_level += 1
        leveled_up = True

    await update_user(
        user_id, guild_id,
        xp=new_xp,
        level=new_level,
        messages=user["messages"] + 1
    )
    return leveled_up, new_level

async def add_coins(user_id: int, guild_id: int, amount: int):
    user = await get_user(user_id, guild_id)
    await update_user(user_id, guild_id, coins=user["coins"] + amount)

async def remove_coins(user_id: int, guild_id: int, amount: int) -> bool:
    user = await get_user(user_id, guild_id)
    if user["coins"] < amount:
        return False
    await update_user(user_id, guild_id, coins=user["coins"] - amount)
    return True
