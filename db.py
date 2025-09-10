import aiosqlite

DB_PATH = "users.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # таблица пользователей (источник старта)
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                source TEXT,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        # анкета — ФИО и возраст, которые присылает пользователь одним сообщением
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS profiles (
                user_id INTEGER PRIMARY KEY,
                first_name TEXT,
                last_name  TEXT,
                age        INTEGER,
                filled_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        await db.commit()

async def is_new_user(user_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,))
        row = await cur.fetchone()
        return row is None

async def add_user(user_id: int, username: str, full_name: str, source: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username, full_name, source) VALUES (?, ?, ?, ?)",
            (user_id, username or "", full_name or "", source or "")
        )
        await db.commit()

async def save_profile(user_id: int, first_name: str, last_name: str, age: int):
    async with aiosqlite.connect(DB_PATH) as db:
        # upsert по user_id: обновит запись, если она уже была
        await db.execute(
            """
            INSERT INTO profiles (user_id, first_name, last_name, age)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                first_name=excluded.first_name,
                last_name =excluded.last_name,
                age       =excluded.age,
                filled_at =CURRENT_TIMESTAMP
            """,
            (user_id, first_name, last_name, age)
        )
        await db.commit()

async def get_profile(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT first_name, last_name, age FROM profiles WHERE user_id = ?",
            (user_id,)
        )
        return await cur.fetchone()
