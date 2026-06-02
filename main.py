"""
Пересылка новых сообщений от бота-источника в целевой чат.

Работает под твоим аккаунтом (user-session через Telethon).
Переносятся только новые сообщения, начиная с момента запуска.
"""

import os
import re
import sys

from dotenv import load_dotenv
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.tl.functions.messages import (
    ImportChatInviteRequest,
    CheckChatInviteRequest,
)
from telethon.errors import UserAlreadyParticipantError

load_dotenv()


def require(name: str) -> str:
    val = os.getenv(name)
    if not val:
        sys.exit(f"[!] В .env не задан {name}")
    return val


API_ID = int(require("API_ID"))
API_HASH = require("API_HASH")
PHONE = require("PHONE")
SOURCE = require("SOURCE")
TARGET = require("TARGET")
MODE = os.getenv("MODE", "copy").strip().lower()
SESSION_STRING = os.getenv("SESSION_STRING", "").strip()

INVITE_RE = re.compile(r"(?:t\.me/\+|t\.me/joinchat/|^\+)([\w-]+)/?$")


async def resolve_entity(client, value: str):
    """Разбираем @username, числовой id или инвайт-ссылку на приватный чат."""
    value = value.strip()

    m = INVITE_RE.search(value)
    if m:
        invite_hash = m.group(1)
        try:
            updates = await client(ImportChatInviteRequest(invite_hash))
            return updates.chats[0]
        except UserAlreadyParticipantError:
            # Уже в чате — просто получаем entity по ссылке-приглашению.
            invite = await client(CheckChatInviteRequest(invite_hash))
            return invite.chat

    if value.lstrip("-").isdigit():
        return await client.get_entity(int(value))
    return await client.get_entity(value)


async def setup(client):
    src_entity = await resolve_entity(client, SOURCE)
    dst_entity = await resolve_entity(client, TARGET)

    src_name = getattr(src_entity, "username", None) or getattr(src_entity, "title", SOURCE)
    dst_name = getattr(dst_entity, "username", None) or getattr(dst_entity, "title", TARGET)
    print(f"[*] Источник: {src_name}")
    print(f"[*] Цель:     {dst_name}")
    print(f"[*] Режим:    {MODE}")

    @client.on(events.NewMessage(chats=src_entity))
    async def handler(event):
        msg = event.message
        try:
            if MODE == "forward":
                await client.forward_messages(dst_entity, msg)
            else:
                # copy: отправляем текст и медиа как новое сообщение
                await client.send_message(
                    dst_entity,
                    message=msg.message or "",
                    file=msg.media,
                    formatting_entities=msg.entities,
                    link_preview=False,
                )
            print(f"[+] Переслано сообщение id={msg.id}")
        except Exception as e:
            print(f"[!] Ошибка при пересылке id={msg.id}: {e}")

    print("[*] Жду новые сообщения... (Ctrl+C для выхода)")


def main():
    # На сервере удобнее StringSession из переменной окружения (без файла session).
    # Локально, если SESSION_STRING пуст, используется файл session.session.
    session = StringSession(SESSION_STRING) if SESSION_STRING else "session"
    # Клиент создаётся и крутится в ОДНОМ event loop -> нет ошибки "different loop".
    client = TelegramClient(session, API_ID, API_HASH)
    # start() вне работающего loop отрабатывает синхронно на client.loop
    # (запросит код подтверждения при первом запуске).
    client.start(phone=PHONE)
    client.loop.run_until_complete(setup(client))
    client.run_until_disconnected()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[*] Остановлено.")
