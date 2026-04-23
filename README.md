# Платформа публикации бесплатного и платного контента

## Описание проекта
Проект реализован на Django и позволяет публиковать записи двух типов:
- **бесплатные** — доступны всем посетителям без регистрации;
- **платные** — доступны только авторизованным пользователям с оплаченной разовой подпиской.

Регистрация и вход в систему выполняются по номеру телефона. Для оплаты используется Stripe Checkout. Интерфейс проекта построен на Django Templates и Bootstrap 5.3. Развёртывание и все проверки выполняются **только через Docker Compose**.

## Что реализовано
- кастомная модель пользователя с авторизацией по номеру телефона;
- регистрация, вход и выход пользователя;
- создание бесплатных и платных публикаций;
- защита платного контента по факту успешной оплаты;
- интеграция Stripe Checkout;
- обработка Stripe webhook;
- шаблоны Django на Bootstrap 5.3;
- PostgreSQL в Docker;
- Gunicorn в контейнере приложения;
- тесты Django;
- JWT-аутентификация через SimpleJWT.

## Структура проекта
```text
content_platform/
├── accounts/               # Пользователи, формы, вход, регистрация
├── posts/                  # Публикации и шаблоны их отображения
├── payments/               # Оплаты Stripe и проверка доступа
├── config/                 # Настройки Django и маршрутизация
├── templates/              # HTML-шаблоны
├── static/                 # Локальные статические файлы, включая Bootstrap
├── Dockerfile              # Сборка контейнера Django
├── docker-compose.yml      # Сервисы web и db
├── requirements.txt        # Python-зависимости
├── .env.example            # Пример переменных окружения
└── README.md               # Инструкция по запуску
```

## Что установить на Windows 10 / PyCharm 2025
1. Docker Desktop for Windows
2. Git for Windows
3. PyCharm 2025
4. Stripe CLI для локальной проверки webhook

Python и PostgreSQL локально для запуска проекта не требуются, потому что всё работает внутри контейнеров.

## Bootstrap 5.3: что скачать и куда вставлять
С официального сайта Bootstrap скачать архив из раздела **Compiled CSS and JS**.

Из архива нужны только два файла:
- `css/bootstrap.min.css`
- `js/bootstrap.bundle.min.js`

После распаковки архива скопировать:
- `bootstrap.min.css` → `content_platform/static/css/bootstrap.min.css`
- `bootstrap.bundle.min.js` → `content_platform/static/js/bootstrap.bundle.min.js`

Итоговая структура:
```text
content_platform/
└── static/
    ├── css/
    │   └── bootstrap.min.css
    └── js/
        └── bootstrap.bundle.min.js
```

Файлы уже подключаются в шаблоне `templates/base.html`.

## Первый запуск проекта через Docker Compose
### Шаг 1. Распаковать проект
Например в папку:
```text
C:\Users\Stanislav\PycharmProjects\content_platform
```

### Шаг 2. Открыть проект в PyCharm
Открыть именно корневую папку проекта, где лежит `docker-compose.yml`.

### Шаг 3. Создать файл `.env`
В PowerShell из корня проекта:
```powershell
Copy-Item .env.example .env
```

### Шаг 4. Проверить переменные в `.env`
Минимально должны быть такие значения:
```env
DEBUG=1
DJANGO_SECRET_KEY=change_me
ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=http://127.0.0.1:8000,http://localhost:8000
POSTGRES_DB=content_platform
POSTGRES_USER=content_user
POSTGRES_PASSWORD=content_password
POSTGRES_HOST=db
POSTGRES_PORT=5432
STRIPE_SECRET_KEY=sk_test_change_me
STRIPE_PUBLISHABLE_KEY=pk_test_change_me
STRIPE_WEBHOOK_SECRET=whsec_change_me
STRIPE_PRICE_CENTS=49900
STRIPE_CURRENCY=rub
STRIPE_SUCCESS_URL=http://127.0.0.1:8000/payments/success/?session_id={CHECKOUT_SESSION_ID}
STRIPE_CANCEL_URL=http://127.0.0.1:8000/payments/cancel/
PAYMENT_LIFETIME_DAYS=36500
```

### Шаг 5. Собрать и запустить контейнеры
```powershell
docker compose up --build
```

После успешного запуска сайт будет доступен по адресу:
```text
http://127.0.0.1:8000/
```

## Создание суперпользователя
В отдельном терминале PowerShell из корня проекта:
```powershell
docker compose exec web python manage.py createsuperuser
```

После этого административная панель будет доступна по адресу:
```text
http://127.0.0.1:8000/admin/
```

## Проверка состояния контейнеров
```powershell
docker compose ps
```

Остановка проекта:
```powershell
docker compose down
```

Остановка с удалением томов базы данных:
```powershell
docker compose down -v
```

## Запуск тестов через Docker
### 1. Запустить контейнеры
```powershell
docker compose up -d --build
```

### 2. Выполнить тесты
```powershell
docker compose exec web python manage.py test
```

### 3. Проверить покрытие
```powershell
docker compose exec web coverage run --source='accounts,posts,payments,config' manage.py test
docker compose exec web coverage report -m
```

### 4. Проверить стиль кода
```powershell
docker compose exec web ruff check .
```

## Проверка JWT через Docker
Получение токена:
```powershell
curl -X POST http://127.0.0.1:8000/api/token/ ^
  -H "Content-Type: application/json" ^
  -d "{\"phone_number\":\"+79990000001\",\"password\":\"YourPassword123\"}"
```

Обновление токена:
```powershell
curl -X POST http://127.0.0.1:8000/api/token/refresh/ ^
  -H "Content-Type: application/json" ^
  -d "{\"refresh\":\"ВАШ_REFRESH_TOKEN\"}"
```

## Настройка Stripe для локальной проверки
### 1. Зарегистрироваться в Stripe и получить ключи
В кабинете Stripe взять:
- `STRIPE_SECRET_KEY`
- `STRIPE_PUBLISHABLE_KEY`

### 2. Вставить ключи в `.env`
Пример:
```env
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
```

### 3. Авторизоваться в Stripe CLI
```powershell
stripe login
```

### 4. Пробросить webhook на локальный контейнер
```powershell
stripe listen --forward-to localhost:8000/payments/webhook/
```

Stripe CLI покажет секрет webhook вида:
```text
whsec_xxxxxxxxxxxxxxxxx
```

Его нужно вставить в `.env`:
```env
STRIPE_WEBHOOK_SECRET=whsec_xxxxxxxxxxxxxxxxx
```

### 5. Перезапустить контейнеры
```powershell
docker compose down
docker compose up --build
```

## Ручной сценарий проверки
1. Открыть главную страницу.
2. Зарегистрировать пользователя по телефону в формате `+7XXXXXXXXXX`.
3. Войти в систему.
4. Создать бесплатную публикацию.
5. Создать платную публикацию.
6. Открыть платную публикацию без авторизации — доступ должен быть закрыт.
7. Открыть платную публикацию после входа, но без оплаты — доступ должен быть закрыт.
8. Нажать кнопку оплаты.
9. Завершить тестовую оплату в Stripe Checkout.
10. Убедиться, что после webhook доступ к платной публикации открыт.

## Команды для полной проверки проекта
```powershell
docker compose up -d --build
docker compose exec web python manage.py test
docker compose exec web coverage run --source='accounts,posts,payments,config' manage.py test
docker compose exec web coverage report -m
docker compose exec web ruff check .
docker compose exec web python manage.py createsuperuser
docker compose down
```

## Важно
- проект запускается только через Docker;
- PostgreSQL запускается в контейнере `db`;
- Django запускается в контейнере `web`;
- миграции и сбор статики выполняются автоматически при старте контейнера `web`;
- без корректных ключей Stripe оплата работать не будет, но остальной проект запустится.
