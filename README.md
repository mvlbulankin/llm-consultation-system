# llm-consultation-system - FastAPI + OpenRouter + JWT + SQLite + RabbitMQ + Celery + Redis + Aiogram

Двухсервисная система LLM-консультаций.

## Структура

```
├── LICENSE
├── README.md                         # Описание проекта и запуск
├── auth_service
│   ├── app
│   │   ├── __init__.py
│   │   ├── api
│   │   │   ├── __init__.py
│   │   │   ├── deps.py               # Dependency Injection
│   │   │   ├── router.py             # Сборка роутеров
│   │   │   └── routes_auth.py        # Эндпоинты Auth Service
│   │   ├── core                      # Общие компоненты и инфраструктура
│   │   │   ├── __init__.py
│   │   │   ├── config.py             # Конфигурация приложения (env → Settings)
│   │   │   ├── exceptions.py         # Доменные исключения
│   │   │   └── security.py           # JWT, хеширование паролей
│   │   ├── db                        # Слой работы с БД
│   │   │   ├── __init__.py
│   │   │   ├── base.py               # DeclarativeBase
│   │   │   ├── models.py             # ORM-модели
│   │   │   └── session.py            # Async engine и sessionmaker
│   │   ├── main.py                   # Точка входа FastAPI
│   │   ├── repositories.py           # Репозитории (ТОЛЬКО SQL/ORM)
│   │   │   ├── __init__.py
│   │   │   └── users.py              # Доступ к таблице users
│   │   ├── schemas                   # Pydantic-схемы (вход/выход API)
│   │   │   ├── __init__.py
│   │   │   ├── auth.py               # Регистрация, логин, токены
│   │   │   └── user.py               # Публичная модель пользователя
│   │   └── usecases.py               # Бизнес-логика приложения
│   │       ├── __init__.py
│   │       └── auth.py               # Регистрация, логин, профиль
│   ├── pyproject.toml                # Зависимости сервиса (uv)
│   └── pytest.ini                    # Настройки pytest
├── bot_service
│   ├── app
│   │   ├── __init__.py
│   │   ├── bot
│   │   │   ├── __init__.py
│   │   │   ├── dispatcher.py         # Создание Bot и Dispatcher
│   │   │   └── handlers.py           # Логика общения с пользователем
│   │   ├── core
│   │   │   ├── __init__.py
│   │   │   ├── config.py             # Настройки Bot Service
│   │   │   └── jwt.py                # Проверка токена
│   │   ├── infra
│   │   │   ├── __init__.py
│   │   │   ├── celery_app.py         # Точка создания объекта Celery
│   │   │   └── redis.py              # Точка получения Redis клиента
│   │   ├── main.py                   # Точка входа FastAPI
│   │   ├── services
│   │   │   ├── __init__.py
│   │   │   └── openrouter_client.py  # Обращение к OpenRouter
│   │   └── tasks
│   │       ├── __init__.py
│   │       └── llm_tasks.py          # Описание Celery задачи
│   ├── pyproject.toml                # Зависимости сервиса (uv)
│   ├── pytest.ini.                   # Настройки pytest
│   └── tests
│       ├── __init__.py
│       └── conftest.py               # Тестовая инфраструктура
└── images                            # Скриншоты работы сервисов
```

## Установка auth_service
```bash
cd auth_service
uv venv
uv pip install -r <(uv pip compile pyproject.toml)
cp .env.example .env
# Измените на свой JWT_SECRET в .env
```

## Установка bot_service
```bash
cd bot_service
uv venv
uv pip install -r <(uv pip compile pyproject.toml)
cp .env.example .env
# Измените на свой JWT_SECRET в .env
# Вставьте свой OPENROUTER_API_KEY в .env
# Вставьте свой TELEGRAM_BOT_TOKEN в .env
```

## Запуск
```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Swagger
http://127.0.0.1:8000/docs

## Использование

- Зарегистрируйтесь (POST /auth/register)
- Получите токен (POST /auth/login)
- В Swagger нажмите Authorize и вставьте токен
- Отправьте запрос (POST /chat)
- Проверьте историю (GET /chat/history)
- Удалите историю при необходимости (DELETE /chat/history)
- Проверьте работу сервиса (GET /health)

## Скриншоты
- Регистрация пользователя
![Регистрация пользователя](images/register.png)
- Логин и получение JWT
![Логин и получение JWT](images/login.png)
- Авторизация в Swagger
![Авторизация в Swagger](images/authorization.png)
- POST /chat
![POST /chat](images/post_chat.png)
- GET /chat/history
![GET /chat/history](images/get_chat.png)
- DELETE /chat/history
![DELETE /chat/history](images/del_chat.png)
- GET /health
![GET /health](images/health.png)
