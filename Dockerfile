FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .

# Конфиг передаётся через переменные окружения (см. .env.example),
# в т.ч. SESSION_STRING — чтобы не нужна была интерактивная авторизация.
CMD ["python", "main.py"]
