# Telegram parser → forwarder

Пересылает новые сообщения от бота-источника в целевой чат под твоим аккаунтом.

## Установка (локально)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # заполни значения
```

В `.env` укажи `API_ID`, `API_HASH`, `PHONE`, `SOURCE` (бот), `TARGET` (куда слать).

## Запуск (локально)

```bash
source venv/bin/activate
python main.py
```

При первом запуске Telegram пришлёт код подтверждения — введи его в консоли
(и пароль 2FA, если включён). Сессия сохранится в `session.session`.

## Деплой на сервер

На headless-сервере вводить код неудобно, поэтому авторизуйся **один раз локально**
и перенеси готовую сессию строкой:

1. Локально сгенерируй строку сессии:
   ```bash
   python gen_session.py
   ```
   Скопируй выведенную строку.
2. На сервере в `.env` пропиши все переменные + `SESSION_STRING=<строка>`.
   Тогда авторизация по коду на сервере не нужна.

### Вариант systemd

```bash
sudo cp -r . /opt/parser
cd /opt/parser && python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
sudo cp parser.service /etc/systemd/system/parser.service   # поправь пути/пользователя
sudo systemctl daemon-reload
sudo systemctl enable --now parser
journalctl -u parser -f      # логи
```

### Вариант Docker

```bash
docker build -t tg-parser .
docker run -d --restart=always --env-file .env --name tg-parser tg-parser
docker logs -f tg-parser
```

## Заметки

- Переносятся **только новые** сообщения с момента запуска.
- `MODE=copy` — отправка как новое сообщение (текст, разметка, ссылки, медиа),
  без плашки источника и **без inline-кнопок** (их может ставить только бот).
- `MODE=forward` — пересылка с плашкой «переслано от …», кнопки сохраняются.
- Источник читается через твой аккаунт — он должен быть тебе доступен.
- **Не коммить** `.env`, `*.session`, `SESSION_STRING` — это доступ к аккаунту.
