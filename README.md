# 🎙️ VoicePost Bot

Telegram-бот, который превращает голосовые сообщения в чистые посты.

**Что делает:**
1. Принимает голосовое сообщение
2. Транскрибирует через OpenAI Whisper
3. Убирает воду, структурирует, форматирует через GPT-4o
4. Возвращает готовый пост, сохраняя твой стиль

---

## Быстрый старт

### 1. Получи токены

**Telegram Bot Token:**
- Открой [@BotFather](https://t.me/BotFather) в Telegram
- `/newbot` → придумай имя → получи токен

**OpenAI API Key:**
- [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
- Нужен баланс (Whisper ~$0.006/мин, GPT-4o ~$0.01-0.05 за пост)

### 2. Установи зависимости

```bash
# Создай виртуальное окружение
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Установи пакеты
pip install -r requirements.txt
```

### 3. Установи ffmpeg (нужен для конвертации аудио)

```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Windows
# Скачай с https://ffmpeg.org/download.html и добавь в PATH
```

### 4. Настрой .env

```bash
cp .env.example .env
# Открой .env и вставь свои токены
```

### 5. Запусти

```bash
python bot.py
```

---

## Структура проекта

```
voicepost-bot/
├── bot.py          # Главный файл, хэндлеры Telegram
├── transcriber.py  # Транскрипция через Whisper
├── formatter.py    # Форматирование через GPT-4o (здесь промпт)
├── requirements.txt
├── .env.example
└── README.md
```

---

## Кастомизация

**Изменить стиль форматирования** → редактируй `SYSTEM_PROMPT` в `formatter.py`

**Изменить язык транскрипции** → в `transcriber.py` измени `language="ru"` или убери параметр для авто-определения

**Изменить модель** → в `formatter.py` замени `gpt-4o` на `gpt-4o-mini` (дешевле, но хуже) или `gpt-4-turbo`

---

## Команды бота

- `/start` — приветствие
- `/raw` — показать исходную транскрипцию последнего голосового
- Текстовое сообщение — тоже форматирует (удобно для теста)
