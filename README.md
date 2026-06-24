# StreamBot — Twitch & YouTube Monitor v2.0

Бот для мониторинга стримов на Twitch и YouTube. Отслеживает зрителей, чат, подписчиков и статистику в реальном времени.

## Возможности

### Twitch
- Мониторинг онлайн/офлайн статуса
- Количество зрителей
- Список чатеров
- Количество фолловеров
- Название стрима, игра, uptime

### YouTube
- Количество подписчиков
- Просмотры канала
- Статус прямой трансляции
- Concurrent viewers
- Сообщения из live чата

## Установка

### Быстрый старт (готовый EXE)
1. `dist/StreamBot.exe` — просто запусти и пользуйся

### Запуск через Python

```bash
# 1. Установи Python 3.8+ с python.org
# 2. Открой терминал в папке проекта
# 3. Установи зависимости:
pip install -r requirements.txt

# 4. Настрой .env файл (см. ниже)
# 5. Запусти:
python main.py
```

### Или просто запусти `start.bat`

## Получение API ключей

### Twitch
1. **Client ID & Secret:**
   - Перейди на https://dev.twitch.tv/console/apps
   - Нажми "Register Your Application"
   - Category: Application Integration
   - Скопируй Client ID, нажми "New Secret" и скопируй Client Secret

2. **OAuth Token:**
   - Перейди на https://twitchtokengenerator.com
   - Выбери "Chat Bot" или "Custom Scope"
   - Выбери scope: `chat:read chat:edit`
   - Скопируй сгенерированный Access Token (с префиксом `oauth:`)

### YouTube
1. **API Key:**
   - Перейди на https://console.cloud.google.com
   - Создай новый проект или выбери существующий
   - Перейди в "APIs & Services" → "Library"
   - Найди "YouTube Data API v3" и включи
   - Перейди в "Credentials" → "Create Credentials" → "API Key"
   - Скопируй ключ и ограничь его для YouTube API

2. **Channel ID:**
   - Зайди на свой канал YouTube
   - В URL: `youtube.com/channel/UC...` — это и есть Channel ID
   - Или: `youtube.com/@username` → зайди в расширенные настройки

## Настройка

Все настройки в файле `.env`:

```env
TWITCH_CLIENT_ID=твой_client_id
TWITCH_CLIENT_SECRET=твой_client_secret
TWITCH_ACCESS_TOKEN=твой_oauth_token
TWITCH_BOT_NICK=имя_бота
TWITCH_CHANNEL=название_канала
YOUTUBE_API_KEY=твой_api_ключ
YOUTUBE_CHANNEL_ID=id_твоего_канала
YOUTUBE_VIDEO_ID=  # оставь пустым, найдется автоматически
```

Или используй меню "Настройки" в самой программе.

## Сборка EXE

```bash
python build_exe.py
```
Готовый файл будет в папке `dist/StreamBot.exe`

## Использование

1. Запусти программу
2. Выбери пункт меню:
   - `[1]` — Только Twitch
   - `[2]` — Только YouTube
   - `[3]` — Всё вместе
   - `[4]` — Настройки
3. Нажми Ctrl+C для остановки

## Структура проекта

```
twitch_bot/
├── main.py           # Главный файл (меню, запуск)
├── twitch_bot.py     # Twitch API и IRC
├── youtube_bot.py    # YouTube API
├── config.py         # Загрузка настроек
├── .env              # Твои API ключи
├── requirements.txt  # Зависимости
├── build_exe.py      # Сборка EXE
├── start.bat         # Быстрый запуск
└── README.md         # Инструкция
```

## Требования

- Python 3.8+
- Windows 10/11 (или Linux/macOS)
- Интернет

## Лицензия

MIT
