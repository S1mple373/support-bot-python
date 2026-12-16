# Чат-бот поддержки (FastAPI)

Бэкенд-приложение чат-бота поддержки интернет-магазина с регистрацией, JWT-авторизацией, хранением истории в SQLite и миграциями Alembic.

## Установка и запуск

1. Создайте и активируйте виртуальное окружение:
```bash
python -m venv venv
venv\Scripts\activate
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Примените миграции базы данных:
```bash
alembic upgrade head
```

4. Запустите сервер:
```bash
uvicorn app.main:app --reload
```

Документация Swagger UI доступна по адресу: `http://127.0.0`

## Запуск тестов
```bash
pytest
```
