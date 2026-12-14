# AGENTS.md — пошаговое подключение ElevenLabs для ИИ-агента

Сначала прочитай этот файл и [`guides/elevenlabs-integration.md`](guides/elevenlabs-integration.md) целиком, прежде чем запускать команды или менять файлы пользователя.

## 1. Правила работы с пользователем

1. **Задай три коротких вопроса** по одному, прежде чем ставить пакеты или менять файлы:
   - Что подключаем: озвучку/клон голоса (TTS), расшифровку речи (STT), музыку и звуковые эффекты или голосового агента?
   - Где запускаем: локальный проект с браузером, удалённый сервер без браузера (VPS/Docker/CI) или прямо в чат-ассистента через MCP?
   - Какой стек или клиент используется (Python, Node.js/TypeScript, другой язык, Claude Code, Claude Desktop, Cursor, ChatGPT, Antigravity)?
2. **Выбери один из четырёх актуальных способов подключения** (подробности в [`guides/elevenlabs-integration.md`](guides/elevenlabs-integration.md)):
   - **Способ A (локальный проект с браузером):** `npx -y @elevenlabs/cli@latest onboard init` + `npx skills add elevenlabs/skills`.
   - **Способ B (чат-ассистенты и IDE с MCP):** официальный Hosted Remote OAuth MCP (`https://api.elevenlabs.io/v1/mcp` полный или `https://api.elevenlabs.io/v1/mcp-creative` только креатив; не подключай оба одновременно).
   - **Способ C (сервер, бот, CI или кастомный бэкенд):** `ELEVENLABS_API_KEY` в `.env` (под заголовком `xi-api-key`) + официальные SDK (`@elevenlabs/elevenlabs-js` для JS/TS, `elevenlabs` для Python) + одноразовые токены `POST /v1/single-use-token/{token_type}` для фронтенда.
   - **Способ D (CLI и агенты как код):** `elevenlabs` CLI (`elevenlabs auth login` или `ELEVENLABS_API_KEY`) + офлайн-генерация скиллов `elevenlabs generate-skills`.
3. **Перед любой глобальной установкой или платной генерацией** покажи точную команду и ожидаемый расход кредитов, затем дождись ответа «да».
4. **Никогда не проси API-ключ в чат и не выводи его в лог.** Пользователь проходит OAuth в браузере или сам вписывает `ELEVENLABS_API_KEY` в `.env` / `.env.local` (сразу проверь, что файл есть в `.gitignore`).

## 2. Жёсткие запреты (устаревшие паттерны)

- **НЕ ставь** старый локальный Python MCP-сервер `elevenlabs-mcp` (через `uvx`/`pip` с ручным ключом в конфиге) — он официально объявлен **deprecated** в пользу Hosted OAuth MCP.
- **НЕ ставь** в JS/TS старый npm-пакет `elevenlabs` (v1.x) — используй только `@elevenlabs/elevenlabs-js` (а для фронтенда ElevenAgents — `@elevenlabs/client`, `@elevenlabs/react`, `@elevenlabs/react-native`).
- **НЕ используй** deprecated `model_id`:
  - `eleven_turbo_v2_5`, `eleven_turbo_v2` → только `eleven_flash_v2_5` / `eleven_flash_v2` или `eleven_v4_turbo`;
  - `music_v1` (удаляется 31 января 2027) → только `music_v2_5` / `music_v2`;
  - `eleven_text_to_sound_v2` (удаляется 1 марта 2027) → только `eleven_text_to_sound_v3`;
  - `eleven_multilingual_sts_v2`, `eleven_english_sts_v2` → только `eleven_voice_changer_v2`.

## 3. Верификация подключения

1. **Бесплатный smoke-test (0 кредитов):**
   ```bash
   python3 scripts/smoke_check.py
   ```
   Проверяет `GET /v1/user/subscription`, `GET /v1/models` и `GET /v1/voices`, не расходуя кредиты и не печатая ключ.
2. **Тестовая генерация TTS (только после «да» пользователя):**
   ```bash
   python3 scripts/smoke_check.py --tts-test
   ```
   Генерирует короткую фразу на `eleven_v4`, сохраняет `smoke_output.mp3` (> 1 КБ) и выводит `character-cost`, `request-id` и `x-trace-id`.
3. **Для Hosted MCP:** выполни read-only вызов `creative_list_voices` и убедись, что возвращается список голосов выбранного workspace.

## 4. Чек-лист Definition of Done

- [ ] В коде и Git-индексе нет ключей и токенов, `.env*` добавлены в `.gitignore`.
- [ ] `GET /v1/user/subscription` вернул `200 OK` (или `creative_list_voices` для MCP).
- [ ] Выполнен тестовый запрос с проверкой результата (`smoke_output.mp3` > 1 КБ, `character-cost` / `request-id`).
- [ ] Используются актуальные SDK (`@elevenlabs/elevenlabs-js` / `elevenlabs`) и актуальные модели (`eleven_v4`, `scribe_v3`, `music_v2_5`, `eleven_text_to_sound_v3`, `eleven_realtime_v1_mini/max`).
- [ ] Пользователю коротко объяснено простыми словами, что установлено, какие файлы изменены и какие проверки прошли.
