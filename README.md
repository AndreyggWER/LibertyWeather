# Liberty - Погодное приложение

Веб-приложение для отображения погоды с интеграцией NASA Power API и социальными функциями.

## О проекте

Liberty — это современное погодное приложение, которое предоставляет:
- Текущую погоду и прогноз на 10 дней
- УФ-индекс и информацию о пыльце
- Интерактивную карту погоды (Windy)
- Месячный прогноз погоды
- REST API для интеграции с другими сервисами
- Социальные функции (посты, комментарии, лайки)

## Технологический стек

### Backend
- **Django 4.2** - веб-фреймворк
- **Django REST Framework** - API
- **SQLite** - база данных
- **JWT** - аутентификация

### Интеграции
- **NASA Power API** - данные о погоде
- **Geopy** - геокодирование
- **Windy** - интерактивная карта

### Frontend
- **HTML/CSS/JavaScript** - интерфейс
- **Google Fonts (Inter)** - шрифты

## Быстрый старт

### Требования

- Python 3.8 или выше
- pip (менеджер пакетов Python)

### Установка и запуск

1. **Клонируйте репозиторий:**
   ```bash
   git clone <url-репозитория>
   cd PythonProject5
   ```

2. **Создайте виртуальное окружение:**
   ```bash
   python -m venv venv
   ```

3. **Активируйте виртуальное окружение:**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. **Установите зависимости:**
   ```bash
   pip install -r liberty/requirements.txt
   ```

5. **Перейдите в папку проекта:**
   ```bash
   cd liberty
   ```

6. **Примените миграции:**
   ```bash
   python manage.py migrate
   ```

7. **Создайте суперпользователя (опционально):**
   ```bash
   python manage.py createsuperuser
   ```

8. **Запустите сервер:**
   ```bash
   python manage.py runserver
   ```

9. **Откройте в браузере:**
   ```
   http://127.0.0.1:8000/
   ```

## Основные страницы

- **Главная** (`/`) - текущая погода и прогноз на день
- **УФ-индекс** (`/uv-index/`) - информация об УФ-излучении
- **Пыльца** (`/pollen/`) - данные о пыльце и аллергенах
- **Прогноз на месяц** (`/month/`) - календарь погоды на месяц
- **Прогноз на 10 дней** (`/10days/`) - детальный прогноз
- **Админ-панель** (`/admin/`) - управление приложением

## API

### Погода
- `GET /api/nasa-data/` - данные NASA APOD
- `GET /api/nasa-weather/` - погодные данные NASA
- `GET /api/v1/nasa/` - прокси для NASA API
- `GET /api/v1/geocode/` - геокодирование городов

### Аутентификация
- `POST /api/v1/auth/register/` - регистрация
- `POST /api/v1/auth/login/` - вход
- `POST /api/v1/auth/token/` - получение JWT токена
- `POST /api/v1/auth/token/refresh/` - обновление токена

### Пользователи и посты
- `GET /api/v1/users/me/` - профиль текущего пользователя
- `GET /api/v1/posts/` - список постов
- `POST /api/v1/posts/` - создание поста
- `POST /api/v1/posts/<id>/like/` - лайк поста
- `POST /api/v1/posts/<id>/comments/` - комментарий к посту

## Структура проекта

```
PythonProject5/
├── liberty/                   # Django проект
│   ├── Shym/                  # Основное приложение
│   │   ├── migrations/        # Миграции базы данных
│   │   ├── templates/         # HTML шаблоны
│   │   │   └── Shym/HTML/     # Страницы погоды
│   │   ├── models.py          # Модели данных
│   │   ├── views.py           # Представления
│   │   ├── urls.py            # Маршруты URL
│   │   ├── serializers.py     # Сериализаторы API
│   │   └── permissions.py     # Права доступа
│   ├── liberty/               # Настройки проекта
│   │   ├── settings.py        # Конфигурация Django
│   │   └── urls.py            # Главные маршруты
│   ├── media/                 # Загруженные файлы
│   ├── static/                # Статические файлы
│   ├── manage.py              # Скрипт управления Django
│   └── requirements.txt       # Зависимости Python
├── venv/                      # Виртуальное окружение
└── README.md                  # Этот файл
```

## Возможные проблемы

### Ошибка при активации виртуального окружения (Windows)
Если PowerShell блокирует выполнение скриптов:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\venv\Scripts\Activate.ps1
```

### Ошибка установки зависимостей
Убедитесь, что используете Python 3.8 или выше:
```bash
python --version
```

## Разработка

### Создание миграций после изменения моделей
```bash
cd liberty
python manage.py makemigrations
python manage.py migrate
```

### Сбор статических файлов
```bash
cd liberty
python manage.py collectstatic
```

## Авторы

Проект разработан как учебное приложение для демонстрации возможностей Django и интеграции с внешними API.

## Благодарности

- **Django** - веб-фреймворк
- **Django REST Framework** - REST API
- **NASA Power API** - данные о погоде
- **Geopy** - геокодирование
- **Windy** - интерактивная карта погоды
