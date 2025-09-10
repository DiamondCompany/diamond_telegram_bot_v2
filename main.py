import os
import asyncio
import re
import html
from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest

async def safe_send(bot, chat_id, text, **kwargs):
    try:
        return await bot.send_message(chat_id, text, **kwargs)
    except (TelegramForbiddenError, TelegramBadRequest):
        return None

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.filters import CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from dotenv import load_dotenv

from db import init_db, add_user, save_profile

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")

if not BOT_TOKEN:
    raise RuntimeError("Не задан BOT_TOKEN в .env")
if not ADMIN_CHAT_ID:
    raise RuntimeError("Не задан ADMIN_CHAT_ID в .env")

ADMIN_CHAT_ID = int(ADMIN_CHAT_ID)

# Одно состояние: ждём одно сообщение с ФИО и возрастом
class Profile(StatesGroup):
    waiting = State()

def build_profile_link_html(user) -> str:
    """
    Возвращает HTML-строку со ссылкой на профиль.
    - если есть username: <a href="https://t.me/username">@username</a>
    - если нет username: <a href="tg://user?id=ID">профиль</a>
    """
    if user.username:
        uname = user.username
        return f'<a href="https://t.me/{html.escape(uname)}">@{html.escape(uname)}</a>'
    else:
        return f'<a href="tg://user?id={user.id}">профиль</a>'

async def notify_admin(bot: Bot, message: Message, source: str):
    user = message.from_user
    full_name = user.full_name or "Без имени"
    profile_link = build_profile_link_html(user)
    source_text = source or "без метки"

    text = (
        "Новый пользователь 🚀\n"
        f"ID: <code>{user.id}</code>\n"
        f"Имя: {html.escape(full_name)}\n"
        f"Профиль: {profile_link}\n"
        f"Источник: {html.escape(source_text)}"
    )
    await bot.send_message(chat_id=ADMIN_CHAT_ID, text=text, parse_mode="HTML")

async def start_handler(message: Message, bot: Bot, state: FSMContext):
    # аргумент после /start (источник ?start=...)
    parts = (message.text or "").split(maxsplit=1)
    source = parts[1] if len(parts) > 1 else ""

    user = message.from_user

    # сохраняем юзера и уведомляем админа КАЖДЫЙ РАЗ
    await add_user(user.id, user.username, user.full_name, source)
    await notify_admin(bot, message, source)

    # отправляем приветственный текст + ждём одно сообщение (ФИО и возраст)
    await message.answer(
        "Вас приветствует Diamond Company ✨\n"
        "Оставьте своё ФИО и возраст, после чего с вами свяжется наш HR-менеджер.\n\n"
        "Успехов!"
    )
    await state.set_state(Profile.waiting)

async def help_handler(message: Message):
    await message.answer(
        "Доступные команды:\n"
        "/start — начать\n"
        "/help — помощь"
    )

# Принимаем одно сообщение: «ФИО и возраст»
async def receive_profile(message: Message, state: FSMContext, bot: Bot):
    text = (message.text or "").strip()

    # Ищем возраст (последнее число в сообщении)
    m = re.findall(r"\d{1,3}", text)
    if not m:
        await message.answer("Пожалуйста, укажите ФИО и возраст в одном сообщении. Пример: Иванов Иван 23")
        return
    age = int(m[-1])
    if not (1 <= age <= 120):
        await message.answer("Возраст должен быть от 1 до 120. Пример: Иванов Иван 23")
        return

    # Убираем возраст из текста, остаётся ФИО
    name_part = text.replace(m[-1], "").strip()
    parts = name_part.split()
    first_name = parts[0] if len(parts) >= 1 else ""
    last_name  = " ".join(parts[1:]) if len(parts) >= 2 else ""

    if len(first_name) < 2:
        await message.answer("Не распознано имя. Пример: Иванов Иван 23")
        return

    # Сохраняем в БД
    await save_profile(message.from_user.id, first_name, last_name, age)

    # Подтверждение пользователю
    nice_name = f"{first_name} {last_name}".strip()
    await message.answer(f"Спасибо! ✅\nЗаписал: {nice_name}, {age} лет.\nНаш HR свяжется с вами.")

    # Уведомление админу о заявке (с кликабельной ссылкой)
    user = message.from_user
    profile_link = build_profile_link_html(user)
    admin_text = (
        "Новая заявка 📝\n"
        f"ID: <code>{user.id}</code>\n"
        f"Профиль: {profile_link}\n"
        f"ФИО: {html.escape(nice_name)}\n"
        f"Возраст: {age}"
    )
    await bot.send_message(ADMIN_CHAT_ID, admin_text, parse_mode="HTML")

    # очищаем состояние (готовы к новому /start)
    await state.clear()

async def main():
    await init_db()
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # регистрация обработчиков
    dp.message.register(start_handler, CommandStart())
    dp.message.register(help_handler, F.text == "/help")
    dp.message.register(receive_profile, Profile.waiting)

    print("Бот запущен. Нажми Ctrl+C для остановки.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
