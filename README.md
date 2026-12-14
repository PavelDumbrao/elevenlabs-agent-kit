# elevenlabs-agent-kit — пошаговое подключение ElevenLabs руками ИИ-агента

Готовый набор инструкций (`AGENTS.md`, полный гайд по актуальной документации и бесплатный smoke-test на Python) для **Antigravity**, **Claude Code**, **Codex**, **Cursor**, **OpenCode** и других ИИ-агентов.

Все URL, команды, пакеты и идентификаторы моделей сверены с официальной документацией [elevenlabs.io/docs/overview/intro](https://elevenlabs.io/docs/overview/intro) **14 декабря 2026 года**.

---

## Быстрый старт (1 минута)

Откройте своего ИИ-агента и отправьте этот промпт:

```text
Склонируй репозиторий https://github.com/PavelDumbrao/elevenlabs-agent-kit, прочитай AGENTS.md и проведи меня шаг за шагом до подключения ElevenLabs и первой проверки.
```

Агент сам задаст 3 коротких вопроса (что подключаем, где запускаем и какой стек), выберет подходящий способ, покажет команды до установки и проверит результат через `scripts/smoke_check.py` (0 кредитов на проверку подписки, моделей и голосов).

---

## Что внутри

- **4 актуальных способа подключения:**
  1. **Способ A (`onboard init`):** `npx -y @elevenlabs/cli@latest onboard init` + `npx skills add elevenlabs/skills` — OAuth в браузере, ключ сам сохраняется в `.env` / `.env.local` вне Git.
  2. **Способ B (Hosted Remote OAuth MCP):** `https://api.elevenlabs.io/v1/mcp` (полный: агенты + креатив) или `https://api.elevenlabs.io/v1/mcp-creative` (только креатив), плюс региональные Data Residency URL (`eu`, `in`, `sg`). **Без копирования API-ключей** и без устаревшего локального Python `elevenlabs-mcp`.
  3. **Способ C (ElevenAPI SDK / REST / WebSocket):** переменная `ELEVENLABS_API_KEY` + заголовок `xi-api-key`, актуальные SDK (`elevenlabs` для Python, `@elevenlabs/elevenlabs-js` для Node/TS, Go/Java/C#/Ruby/PHP/Rust), одноразовые токены `POST /v1/single-use-token/{token_type}` для фронтенда, Zero Retention Mode (`enable_logging=false`).
  4. **Способ D (ElevenLabs CLI):** `brew install elevenlabs/tap/elevenlabs` / `npm i -g @elevenlabs/cli`, `elevenlabs auth login` и офлайн-генерация скиллов `elevenlabs generate-skills`.
- **Актуальная матрица моделей (декабрь 2026):**
  - **TTS:** `eleven_v4` (флагман, 90+ языков, audio tags), `eleven_v4_turbo` (~100 мс), `eleven_flash_v2_5` (~100 мс, на 50% дешевле), `eleven_multilingual_v2`.
  - **STT:** `scribe_v3` (файлы до 5 ГБ, диаризация до 32 спикеров), `scribe_v3_live` (WebSocket).
  - **Голосовые агенты:** `eleven_realtime_v1_mini`, `eleven_realtime_v1_max` (включая OpenAI-совместимый Realtime API).
  - **Музыка, SFX, Voice Changer:** `music_v2_5`, `eleven_text_to_sound_v3`, `eleven_voice_changer_v2`, `eleven_ttv_v3`.
  - **Список устаревших моделей (не ставить):** `eleven_turbo_v2*`, `music_v1` (удаляется 31.01.2027), `eleven_text_to_sound_v2` (удаляется 01.03.2027), `eleven_*_sts_v2`.
- **Важное предупреждение про пакеты:** в Node.js/TS нельзя ставить старый пакет `elevenlabs` (v1.x) — только `@elevenlabs/elevenlabs-js`; старый локальный `elevenlabs-mcp` объявлен deprecated.

---

## Бесплатный smoke-test ключа (`scripts/smoke_check.py`)

Скрипт работает на стандартной библиотеке Python 3 (без `pip install`):

```bash
cp .env.example .env
# Впишите ваш ELEVENLABS_API_KEY в .env (не в чат с агентом!)

# 1. Бесплатная проверка (0 кредитов): подписка, модели и голоса
python3 scripts/smoke_check.py

# 2. Короткий платный тест TTS (4 слова → smoke_output.mp3 + character-cost и request-id)
python3 scripts/smoke_check.py --tts-test
```

Поддерживаемые флаги: `--region global|us|eu|in|sg`, `--voice-id`, `--model-id`, `--output`, `--tts-test`.

---

## Структура репозитория

```text
elevenlabs-agent-kit/
├── AGENTS.md                        # Главная инструкция для ИИ-агента (точка входа)
├── CLAUDE.md                        # Перенаправление для Claude Code
├── GEMINI.md                        # Перенаправление для Antigravity / Gemini CLI
├── README.md                        # Этот обзор
├── .env.example                     # Шаблон переменных окружения
├── .gitignore                       # Исключает .env*, *.mp3, venv и node_modules
├── LICENSE                          # MIT
├── guides/
│   └── elevenlabs-integration.md    # Полный справочник: способы, модели, код, диагностика 401/403/422/429
└── scripts/
    └── smoke_check.py               # Stdlib-проверка ключа (0 кредитов) и опциональный TTS-тест
```

---

## Безопасность

- Никогда не вставляйте `ELEVENLABS_API_KEY` в чат с агентом и не коммитьте `.env` в Git (ElevenLabs участвует в GitHub Secret Scanning и автоматически отключает утекшие ключи с причиной `exposed_publicly`).
- На созвонах в Zoom ставьте демонстрацию экрана на паузу перед открытием раздела API Keys.
- Для фронтенда никогда не используйте постоянный API-ключ — выпускайте на бэкенде одноразовый токен (`POST /v1/single-use-token/{token_type}`, живёт 15 минут).
