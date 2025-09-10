
# Телеграм‑бот с уведомлением админу и трекингом источников (`?start=`)

Готовый минимальный бот на **Python + aiogram v3**:
- Шлёт админу уведомление при **первом запуске** пользователем
- Сохраняет пользователя в **SQLite** с меткой источника (`?start=...`)
- Простая структура, запуск в 2 команды

## 1) Подготовка
1. Установи Python 3.10+
2. Склонируй/скачай проект и перейди в папку:
   ```bash
   cd diamond_telegram_bot
   ```
3. Создай виртуальное окружение и активируй его:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```
4. Установи зависимости:
   ```bash
   pip install -r requirements.txt
   ```

## 2) Создай бота у BotFather
1. В Telegram найди **@BotFather**
2. Команды: `/start` → `/newbot` → задай имя и юзернейм (должен оканчиваться на `_bot`)
3. Скопируй **токен**

## 3) Настрой переменные окружения
1. Скопируй файл `.env.example` в `.env` и заполни:
   ```env
   BOT_TOKEN=твой_токен_бота
   ADMIN_CHAT_ID=твой_числовой_id
   ```
2. Как узнать `ADMIN_CHAT_ID`:
   - Напиши что‑нибудь любому боту (например, этому боту позже)
   - В консоли временно выведи `message.from_user.id` (у нас уже предусмотрено логирование, см. код)
   - Или используй @userinfobot и посмотри своё `id`

## 4) Запуск локально
```bash
python main.py
```
Открой Telegram и напиши своему боту `/start`.
Если всё ок — в Telegram придёт уведомление админу о новом пользователе.

## 5) Ссылки с источником (`?start=`)
- YouTube: `https://t.me/YourBot?start=youtube`
- Instagram: `https://t.me/YourBot?start=insta`
- Сайт: `https://t.me/YourBot?start=site`

При первом старте пользователь запишется в БД и админу придёт уведомление с источником.

## 6) Деплой (быстро на Railway)
1. Установи Railway CLI и залогинься: https://railway.app
2. Создай новый проект и сервис из GitHub или локальной папки
3. В **Variables** добавь `BOT_TOKEN`, `ADMIN_CHAT_ID`
4. Команда запуска уже указана в `Procfile`: `python main.py`

### Альтернатива: Render
- Создай Web Service, укажи репозиторий, Python окружение
- В переменные окружения добавь `BOT_TOKEN`, `ADMIN_CHAT_ID`
- Start Command: `python main.py`

## 7) Структура
```
diamond_telegram_bot/
├─ main.py            # код бота
├─ db.py              # работа с SQLite
├─ requirements.txt   # зависимости
├─ Procfile           # команда запуска для хостингов
├─ .env.example       # образец переменных окружения
└─ README.md
```

## 8) Частые вопросы
**Q:** Бот спамит уведомлениями при каждом /start?  
**A:** Нет. Мы проверяем в БД, новый ли пользователь. Сообщение админу — только один раз.

**Q:** Можно отправлять уведомления в группу?  
**A:** Да. Добавь бота в приватную группу, возьми её `chat_id` (отрицательное число) и подставь в `ADMIN_CHAT_ID`.

**Q:** Как посмотреть БД?  
**A:** Используй любой просмотрщик SQLite или команду:
```bash
python -c "import sqlite3; import pandas as pd; conn=sqlite3.connect('users.db'); print(pd.read_sql_query('SELECT * FROM users', conn))"
```

Удачи! Если захочешь — добавим кнопки, меню, Google Sheets или деплой в Docker.
