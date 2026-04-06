# Двухсервисная система LLM-консультаций
FastAPI + OpenRouter + JWT + SQLite + RabbitMQ + Celery + Redis + Aiogram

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
│   │   ├── repositories              # Репозитории (ТОЛЬКО SQL/ORM)
│   │   │   ├── __init__.py
│   │   │   └── users.py              # Доступ к таблице users
│   │   ├── schemas                   # Pydantic-схемы (вход/выход API)
│   │   │   ├── __init__.py
│   │   │   ├── auth.py               # Регистрация, логин, токены
│   │   │   └── user.py               # Публичная модель пользователя
│   │   └── usecases                  # Бизнес-логика приложения
│   │       ├── __init__.py
│   │       └── auth.py               # Регистрация, логин, профиль
│   ├── pyproject.toml                # Зависимости сервиса (uv)
│   │── pytest.ini                    # Настройки pytest
│   └── tests
│       ├── test_auth_integration.py  # Интеграционные тесты Auth Service
│       └── test_security.py          # Модульные тесты security
│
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
│   │── tests
│   │   ├── __init__.py
│   │   │── conftest.py               # Тестовая инфраструктура
│   │   ├── test_handlers.py          # Mock тесты handlers
│   │   ├── test_jwt.py               # Модульные тесты jwt
│   │   └── test_openrouter.py        # Интеграционный тест OpenRouter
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

## Запуск auth_service
```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Swagger auth_service
http://127.0.0.1:8000/docs

## Использование auth_service

- Зарегистрируйтесь (POST /auth/register)
- Получите токен (POST /auth/login)
- В Swagger нажмите Authorize и вставьте токен
- Отправьте запрос (GET /auth/me)
- Проверьте работу сервиса (GET /health)

## Запуск тестов auth_service
```bash
uv run pytest tests/ -v
```

## Скриншоты auth_service
- Регистрация пользователя
![Регистрация пользователя](images/auth_service_register.png)
- Логин и получение JWT
![Логин и получение JWT](images/auth_service_authentification.png)
- GET /auth/me до авторизации
![GET /auth/me](images/auth_service_me_without_authorization.png)
- Авторизация в Swagger
![Авторизация в Swagger](images/auth_service_authorization.png)
- GET /auth/me после авторизации
![GET /auth/me](images/auth_service_me.png)
- GET /health
![GET /health](images/auth_service_health.png)
- Интеграционные и модульные тесты auth_service
![Интеграционные и модульные тесты auth_service](images/auth_service_tests.png)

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

## Запуск RabbitMQ в Docker
```bash
docker compose up -d
```

## Запуск Redis в Docker
```bash
docker run -d --name redis -p 6379:6379 redis:7
```

## Запуск Celery Worker
```bash
celery -A app.infra.celery_app worker --loglevel=info
```

## Запуск тестов bot_service
```bash
uv run pytest tests/ -v --asyncio-mode=auto
```

## Скриншоты bot_service
- Взаимодействие с ботом
![Взаимодействие с ботом](images/chat_bot.png)
- Очередь сообщений в RabbitMQ
![Очередь сообщений в RabbitMQ](images/rabbitmq_queue.png)
- Интеграционные и модульные тесты bot_service
![Интеграционные и модульные тесты bot_service](images/bot_service_tests.png)
