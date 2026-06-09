import os
import sqlite3
import asyncio
from datetime import datetime
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import Message

# Load environment variables
load_dotenv()
TOKEN = os.getenv("TOKEN")
ADMIN_IDS = [int(admin_id) for admin_id in os.getenv("ADMIN_IDS", "").split(",") if admin_id]

# Initialize bot and dispatcher
bot = Bot(token=TOKEN)
dp = Dispatcher()

# Database initialization
DB_NAME = "bot_data.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscribers (
            user_id INTEGER PRIMARY KEY
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS metadata (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    # Set initial date if not exists
    cursor.execute("SELECT value FROM metadata WHERE key = 'last_mention_date'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO metadata (key, value) VALUES (?, ?)", 
                       ("last_mention_date", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def get_subscribers():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM subscribers")
    users = [row[0] for row in cursor.fetchall()]
    conn.close()
    return users

def add_subscriber(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO subscribers (user_id) VALUES (?)", (user_id,))
    conn.commit()
    conn.close()

def get_last_date():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM metadata WHERE key = 'last_mention_date'")
    row = cursor.fetchone()
    conn.close()
    return datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S") if row else datetime.now()

def update_last_date():
    new_date = datetime.now()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE metadata SET value = ? WHERE key = 'last_mention_date'", 
                   (new_date.strftime("%Y-%m-%d %H:%M:%S"),))
    conn.commit()
    conn.close()
    return new_date

@dp.message(Command("start"))
async def cmd_start(message: Message):
    add_subscriber(message.from_user.id)
    await message.answer("Вы успешно подписались на обновления упоминаний artVostok!")

@dp.message(Command("reset"))
async def cmd_reset(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    last_date = get_last_date()
    now = datetime.now()
    diff = now - last_date
    days_passed = diff.days

    # Update date in DB
    update_last_date()

    # Form the message
    # Message format: "0 дней без упоминания artVostok. предыдущее упоминание было %last_date%. чат прожил без этого \d{1,2,3} дней."
    # The requirement says: "0 days withoud artVostok mention. previous mention was %last_date%. chat was lived withoout it \d{1,2,3} days." message should be in russian
    
    last_date_str = last_date.strftime("%d.%m.%Y %H:%M")
    broadcast_msg = (
        f"0 дней без упоминания artVostok. "
        f"Предыдущее упоминание было {last_date_str}. "
        f"Чат прожил без этого {days_passed} дней."
    )

    subscribers = get_subscribers()
    for user_id in subscribers:
        try:
            await bot.send_message(user_id, broadcast_msg)
        except Exception as e:
            print(f"Failed to send message to {user_id}: {e}")

    await message.answer("Массовая рассылка завершена.")

async def main():
    init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
