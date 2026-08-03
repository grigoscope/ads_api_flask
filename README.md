# Ads API на aiohttp

REST API для сайта объявлений.

Проект переписан с Flask на aiohttp. Все обработчики и работа с базой данных выполняются асинхронно.

## Возможности

- регистрация пользователей;
- авторизация по JWT;
- создание объявлений;
- получение списка объявлений;
- получение объявления по ID;
- редактирование объявления;
- удаление объявления;
- проверка владельца объявления;
- запуск через Docker.

## Система прав

Получать объявления может любой пользователь.

Создавать объявления может только авторизованный пользователь.

Редактировать и удалять объявление может только его владелец.

## Используемые технологии

- Python;
- aiohttp;
- asyncio;
- SQLAlchemy;
- aiosqlite;
- SQLite;
- JWT;
- Docker;
- Docker Compose.

## Структура проекта

```text
ads_api_flask/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── db.py
│   ├── exceptions.py
│   ├── keys.py
│   ├── middlewares.py
│   ├── models.py
│   ├── system_routes.py
│   ├── ads/
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── auth/
│   │   ├── __init__.py
│   │   └── routes.py
│   └── utils/
│       ├── __init__.py
│       ├── request_data.py
│       ├── responses.py
│       └── security.py
├── data/
├── .dockerignore
├── .env.example
├── .gitignore
├── compose.yaml
├── Dockerfile
├── main.py
├── README.md
└── requirements.txt
```

## Запуск через Docker

Соберите и запустите контейнер:

```bash
docker compose up --build -d
```

Проверьте состояние:

```bash
docker compose ps
```

Проверьте работу API:

```bash
curl http://127.0.0.1:8080/health
```

Ответ:

```json
{
  "status": "ok"
}
```

## Регистрация пользователя

```bash
curl -X POST http://127.0.0.1:8080/auth/register \
-H "Content-Type: application/json" \
-d '{
  "email": "user@example.com",
  "password": "123456"
}'
```

Пример ответа:

```json
{
  "message": "Пользователь зарегистрирован",
  "user": {
    "id": 1,
    "email": "user@example.com"
  }
}
```

## Авторизация

```bash
curl -X POST http://127.0.0.1:8080/auth/login \
-H "Content-Type: application/json" \
-d '{
  "email": "user@example.com",
  "password": "123456"
}'
```

В ответе сервер вернёт `access_token`.

Токен можно сохранить в переменную:

```bash
TOKEN=$(curl -s \
-X POST http://127.0.0.1:8080/auth/login \
-H "Content-Type: application/json" \
-d '{
  "email": "user@example.com",
  "password": "123456"
}' | python -c \
'import sys, json; print(json.load(sys.stdin)["access_token"])')
```

Проверить переменную:

```bash
echo $TOKEN
```

## Создание объявления

Создавать объявления могут только авторизованные пользователи.

```bash
curl -X POST http://127.0.0.1:8080/ads \
-H "Content-Type: application/json" \
-H "Authorization: Bearer $TOKEN" \
-d '{
  "title": "Продам велосипед",
  "description": "В хорошем состоянии"
}'
```

## Получение всех объявлений

```bash
curl http://127.0.0.1:8080/ads
```

## Получение объявления по ID

```bash
curl http://127.0.0.1:8080/ads/1
```

## Редактирование объявления

Редактировать объявление может только его владелец.

```bash
curl -X PATCH http://127.0.0.1:8080/ads/1 \
-H "Content-Type: application/json" \
-H "Authorization: Bearer $TOKEN" \
-d '{
  "title": "Срочно продам велосипед"
}'
```

## Удаление объявления

Удалять объявление может только его владелец.

```bash
curl -X DELETE http://127.0.0.1:8080/ads/1 \
-H "Authorization: Bearer $TOKEN"
```

## Методы API

| Метод | Адрес | Описание | Авторизация |
|---|---|---|---|
| GET | `/health` | Проверка работы API | Нет |
| POST | `/auth/register` | Регистрация | Нет |
| POST | `/auth/login` | Авторизация | Нет |
| GET | `/ads` | Получить все объявления | Нет |
| GET | `/ads/{id}` | Получить объявление | Нет |
| POST | `/ads` | Создать объявление | Да |
| PATCH | `/ads/{id}` | Изменить объявление | Только владелец |
| PUT | `/ads/{id}` | Изменить объявление | Только владелец |
| DELETE | `/ads/{id}` | Удалить объявление | Только владелец |

## Переменные окружения

Пример файла `.env`:

```env
DATABASE_URL=sqlite+aiosqlite:///./data/ads.db
JWT_SECRET=change-this-secret-key
JWT_EXPIRE_MINUTES=60
HOST=0.0.0.0
PORT=8080
```

Для локального запуска создайте `.env`:

```bash
cp .env.example .env
```

Перед публикацией проекта рекомендуется заменить значение `JWT_SECRET`.

## Локальный запуск

Создайте виртуальное окружение:

```bash
python3 -m venv .venv
```

Активируйте его:

### Linux и macOS

```bash
source .venv/bin/activate
```

### Windows

```bash
.venv\Scripts\activate
```

Установите зависимости:

```bash
pip install -r requirements.txt
```

Создайте `.env`:

```bash
cp .env.example .env
```

Запустите приложение:

```bash
python main.py
```

API будет доступно по адресу:

```text
http://127.0.0.1:8080
```

## Остановка контейнера

```bash
docker compose down
```

Удаление контейнера вместе с базой данных:

```bash
docker compose down -v
```

## Проверка задания

Запуск контейнера:

```bash
docker compose up --build -d
```

Проверка маршрута:

```bash
curl http://127.0.0.1:8080/health
```

Ожидаемый ответ:

```json
{
  "status": "ok"
}
```

Если этот ответ получен, контейнер запущен, а aiohttp API работает.