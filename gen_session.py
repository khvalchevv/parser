"""
Одноразовая генерация StringSession для запуска на сервере.

Запусти ЛОКАЛЬНО:  python gen_session.py
Введи код из Telegram (и пароль 2FA, если есть).
Скопируй полученную строку в переменную SESSION_STRING на сервере (.env).
"""

import os
import sys

from dotenv import load_dotenv
from telethon.sync import TelegramClient
from telethon.sessions import StringSession

load_dotenv()

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
PHONE = os.environ["PHONE"]

with TelegramClient(StringSession(), API_ID, API_HASH) as client:
    client.start(phone=PHONE)
    print("\n=== SESSION_STRING (скопируй целиком в .env на сервере) ===\n")
    print(client.session.save())
    print("\n===========================================================\n")
    print("Не публикуй эту строку — это полный доступ к аккаунту.", file=sys.stderr)
