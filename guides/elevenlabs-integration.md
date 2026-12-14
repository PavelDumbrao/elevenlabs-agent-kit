# Подключение ElevenLabs: API, MCP, SDK и модели 2026

Этот гайд читает и выполняет твой ИИ-агент (Claude Code, Codex, Cursor, Antigravity или любой другой агент с доступом к терминалу или MCP). По нему агент подключает к проекту или ассистенту **ElevenLabs**: озвучку текста и клон голоса, расшифровку речи, звуковые эффекты, музыку, дубляж и голосовых агентов.

Все команды, URL и идентификаторы моделей сверены с официальной документацией [elevenlabs.io/docs/overview/intro](https://elevenlabs.io/docs/overview/intro) **14 декабря 2026 года**.

## Агенту: с чего начать

Прочитай гайд целиком, потом начинай. Правила работы с учеником:

1. **Задай три коротких вопроса** по одному, прежде чем менять файлы или ставить пакеты:
   - Что нужно подключить: озвучка и клон голоса (TTS), расшифровка речи (STT), музыка и звуки, или голосовой агент?
   - Где запускаем: локальный проект на компьютере с браузером, удалённый сервер без браузера (VPS/Docker/CI) или прямо в чат-ассистента через MCP?
   - Какой стек или клиент используешь (Python, Node.js/TypeScript, другой язык, Claude Code, Claude Desktop, Cursor, ChatGPT)?
2. **Выбери один способ подключения** из раздела «Выбор способа подключения» и кратко объясни ученику, почему он подходит.
3. **Перед любой глобальной установкой или платной операцией** покажи точную команду и предполагаемый расход, затем жди «да».
4. **Ключи и токены в чат не проси и не выводи.** Для локальной настройки используй браузерный OAuth (`onboard init` / Hosted MCP) либо попроси ученика самому вписать `ELEVENLABS_API_KEY` в `.env` / `.env.local` (файл сразу добавь в `.gitignore`).
5. **Говори просто.** Ученик может быть не программистом — каждое действие объясняй одной понятной фразой.
6. **Проверяй результат по чек-листу:** бесплатный запрос `GET /v1/user/subscription`, затем минимальный тестовый запрос с контролем `character-cost` и `request-id` (или read-only проверку MCP).

## Карта документации для ИИ-агента

Не опирайся на устаревшие знания из памяти (SDK v1, старый локальный Python MCP, модели `turbo_v2` и `music_v1` устарели). Документация ElevenLabs оптимизирована для чтения ИИ-агентами:

- **Корневой индекс документации:** `https://elevenlabs.io/docs/llms.txt`
- **Индексы разделов** (дописывай `/llms.txt` к разделу):
  - Обзор и модели: `https://elevenlabs.io/docs/overview/llms.txt`
  - ElevenAPI (REST, WebSocket, SDK): `https://elevenlabs.io/docs/eleven-api/llms.txt`
  - ElevenAgents (голосовые агенты): `https://elevenlabs.io/docs/eleven-agents/llms.txt`
  - ElevenCreative (Flows, медиа, MCP): `https://elevenlabs.io/docs/eleven-creative/llms.txt`
- **Чистый Markdown любой страницы:** дописывай `.md` в конец URL (например, `https://elevenlabs.io/docs/overview/intro.md`, `https://elevenlabs.io/docs/overview/models.md`, `https://elevenlabs.io/docs/api-reference/authentication.md`).
- **Машинные спецификации API:**
  - OpenAPI 3.1 (REST): `https://elevenlabs.io/docs/openapi.json` (или `.yaml`)
  - AsyncAPI 2.6 (WebSockets): `https://elevenlabs.io/docs/asyncapi.json` (или `.yaml`)

Платформа состоит из четырёх частей:

| Продукт | Что делает | Когда нужен |
|---|---|---|
| **ElevenAPI** | REST/WebSocket API и официальные SDK | Встроить голос, STT, музыку, SFX, дубляж в своё приложение или бота |
| **ElevenAgents** | Голосовые и текстовые агенты (STT + turn-taking + LLM + TTS или единая Realtime-модель, виджет, телефония) | Голосовой ассистент на сайте, в телефонии Twilio/SIP или WhatsApp |
| **ElevenCreative** | Веб-студия и редактируемые графы генерации (Flows) | Генерация речи, музыки, картинок и видео через браузер или Hosted MCP |
| **Reception.ai** | Готовый ИИ-ресепшн для звонков бизнеса | Приём звонков и запись клиентов из коробки |

## Выбор способа подключения

| Сценарий | Что выбрать | Как проходит авторизация |
|---|---|---|
| Локальный проект с браузером (аккаунт ещё может не быть заведён) | **Способ A:** Coding Agent Auto-Onboarding (`@elevenlabs/cli onboard init`) | OAuth в браузере, ключ сам ложится в `.env` / `.env.local` |
| Нужны готовые инструменты ElevenLabs внутри Claude, Claude Code, ChatGPT, Cursor, Grok Build | **Способ B:** Официальный Hosted Remote MCP (`https://api.elevenlabs.io/v1/mcp`) | OAuth в браузере без копирования API-ключей |
| Сервер без браузера (VPS/Docker/CI), Telegram-бот или бэкенд приложения | **Способ C:** ElevenAPI SDK / REST / WebSocket + `ELEVENLABS_API_KEY` | Заголовок `xi-api-key` (User или Service Account key) |
| Управление ElevenAgents как кодом (Git/CI) или работа из терминала | **Способ D:** ElevenLabs CLI + офлайн-генерация скиллов (`elevenlabs generate-skills`) | `elevenlabs auth login` (системный keyring) или `ELEVENLABS_API_KEY` |

**Запрещённые устаревшие паттерны (не использовать):**
- Не ставь старый локальный Python MCP-сервер `elevenlabs-mcp` через `uvx`/`pip` с ручным ключом в конфиге — он официально устарел (**deprecated**) в пользу Hosted OAuth MCP.
- В JavaScript/TypeScript **не ставь** старый npm-пакет `elevenlabs` (v1.x) — используй только `@elevenlabs/elevenlabs-js`.

## Пошаговое подключение

### Способ A. Автоматическая настройка coding-агентом (onboard init)

Подходит, если агент работает на компьютере ученика и доступен браузер (аккаунт заранее не нужен).

1. Перейди в корень проекта и покажи ученику команду (запусти после «да»):

```bash
npx -y @elevenlabs/cli@latest onboard init
```

Если в системе нет Node.js/`npx`, установи CLI через Homebrew (`brew install elevenlabs/tap/elevenlabs` на macOS/Linux) или Scoop (`scoop install elevenlabs` на Windows), затем запусти `elevenlabs onboard init`.

2. Выполняй шаги, которые CLI выводит в терминал:
   - Откроется браузер: ученик входит или регистрируется и нажимает **Authorize**.
   - CLI сохраняет `ELEVENLABS_API_KEY` в `.env.local` (для JS/TS) или `.env` (для Python) и держит файл вне Git — в чат ключ не попадает.
   - Если браузер недоступен (удалённая машина или облачный sandbox), CLI попросит ученика вручную создать ключ в кабинете и вставить в env-файл.
3. Установи в проект официальные скиллы ElevenLabs:

```bash
npx skills add elevenlabs/skills
```

Для работы только с голосовыми агентами можно поставить один скилл: `npx skills add elevenlabs/skills --skill agents`.

> Проверка: в корне проекта есть `.env` или `.env.local` с `ELEVENLABS_API_KEY`, этот файл добавлен в `.gitignore`, ключ не появлялся в переписке.

### Способ B. Официальный Hosted Remote MCP-сервер (без API-ключей)

Локальная установка не нужна — сервер работает удалённо по HTTPS и использует OAuth.

#### 1. Выбор URL сервера

- **Полный сервер (ElevenAgents + все креативные инструменты):** `https://api.elevenlabs.io/v1/mcp`
- **Только креативные инструменты (речь, голоса, музыка, SFX, дубляж, картинки, видео, Flows):** `https://api.elevenlabs.io/v1/mcp-creative`
- **Урезанная версия каталога Claude Marketplace (без генерации картинок, видео и музыки):** `https://api.elevenlabs.io/v1/mcp-creative-claude-marketplace`

Не подключай одновременно `/v1/mcp` и `/v1/mcp-creative` — у ассистента появятся дубли одинаковых инструментов.

#### 2. Регионы Enterprise Data Residency

Если workspace клиента находится в изолированной зоне хранения данных, используй региональный URL (учётка там отдельная от глобального `elevenlabs.io`):
- EU: `https://api.eu.residency.elevenlabs.io/v1/mcp` (или `/v1/mcp-creative`)
- India: `https://api.in.residency.elevenlabs.io/v1/mcp` (или `/v1/mcp-creative`)
- Singapore: `https://api.sg.residency.elevenlabs.io/v1/mcp` (или `/v1/mcp-creative`)

#### 3. Подключение в клиентах

- **Claude Code (терминал):**

```bash
claude mcp add --transport http elevenlabs https://api.elevenlabs.io/v1/mcp
```

Затем внутри сессии Claude Code выполни `/mcp` и пройди OAuth в браузере.

- **Claude Desktop / Claude Web:** `Settings → Connectors → Add custom connector` → имя `ElevenLabs` → URL `https://api.elevenlabs.io/v1/mcp` (или `mcp-creative`) → `Add` → выбрать workspace → `Authorize`.
- **Универсальный `mcp.json` (Grok Build, Cursor и любые клиенты с remote HTTP + OAuth/CIMD):**

```json
{
  "mcpServers": {
    "elevenlabs": {
      "url": "https://api.elevenlabs.io/v1/mcp"
    }
  }
}
```

- **ChatGPT / Cursor:** можно также подключить в один клик через встроенный каталог Apps / Plugins и подтвердить вход через OAuth.

#### 4. Правила работы через MCP

- Готовые файлы приходят подписанными ссылками на домене **`elevenlabsusercontent.com`** и истекают примерно через **2 часа** (при строгом фаерволе добавь домен в allowlist; если ссылка протухла — попроси ассистента заново получить результат из Flow).
- **Не повторяй вызов (`retry`), пока генерация ещё идёт** — каждый повтор запускает новую генерацию и повторно списывает кредиты.
- На тарифах Go, Starter и Creator действует скользящий лимит **1 000 генераций за 24 часа** на пользователя (~42 в час); на Pro, Scale и Enterprise лимита нет.

> Проверка: read-only инструмент `creative_list_voices` возвращает список голосов без ошибок авторизации.

### Способ C. Прямая интеграция через API-ключ, SDK и REST/WebSocket

Выбирай этот путь для серверов без браузера, Telegram-ботов, бэкендов и продакшен-автоматизаций.

#### 1. Создание и защита ключа

Ученик создаёт ключ на странице `https://elevenlabs.io/app/settings/api-keys` (или в меню `MCP and API → API Keys`):

- **User API key** — для локальной разработки и личных скриптов; поддерживает срок истечения (**Expire After**: от 15 минут до 30 дней или `Never`), требует Full Seat.
- **Service Account API key** — **рекомендуется для бэкенда, ботов и CI/CD** (`Workspace settings → Service Accounts`); не привязан к конкретному человеку и не истекает.

Ограничения ключа по принципу минимальных привилегий:
1. **Scope restriction** — разреши только нужные эндпоинты (например, только Text-to-Speech или Speech-to-Text).
2. **Credit quota** — задай потолок кредитов на ключ.
3. **IP allowlisting** — от 1 до 100 **публичных** IPv4/IPv6-адресов или CIDR-подсетей (локальные и приватные диапазоны не принимаются). Запросы с других адресов отклоняются с `403`.

Правила хранения и передачи:
- Ключ хранится **только** в `ELEVENLABS_API_KEY` (`.env`, `.env.local`, Keychain, CI Secrets), а `.env*` — в `.gitignore`.
- **Никогда не коммить ключ в Git:** ElevenLabs участвует в программе GitHub Secret Scanning, и попавший в публичный репозиторий ключ автоматически отключается с причиной `exposed_publicly`.
- **Никогда не передавай API-ключ во фронтенд** (браузер, мобильное приложение). Для клиентов используй одноразовые токены (см. пункт 5 ниже).
- В сырых HTTP-запросах передавай заголовок:

```http
xi-api-key: <ELEVENLABS_API_KEY>
```

#### 2. Установка официального SDK

- **Python:**

```bash
pip install elevenlabs python-dotenv
```

- **TypeScript / JavaScript (Node.js):**

```bash
npm uninstall elevenlabs
npm install @elevenlabs/elevenlabs-js dotenv
```

- **Клиентские SDK для ElevenAgents (фронтенд):** `@elevenlabs/client` (Web JS), `@elevenlabs/react`, `@elevenlabs/react-native`.
- **Другие языки:** Go (`github.com/elevenlabs/elevenlabs-go`), Java (`io.elevenlabs:elevenlabs-java`), C# (`ElevenLabs.Net`), Ruby (`elevenlabs-ruby-sdk`), PHP (`elevenlabs/elevenlabs-php`), Rust (`elevenlabs-rust-sdk`).

#### 3. Базовые URL и Enterprise Data Residency

- Global (по умолчанию): `https://api.elevenlabs.io` / `wss://api.elevenlabs.io`
- US: `https://api.us.elevenlabs.io`
- EU Residency: `https://api.eu.residency.elevenlabs.io` (`wss://...`)
- India Residency: `https://api.in.residency.elevenlabs.io`
- Singapore Residency: `https://api.sg.residency.elevenlabs.io`

Выбор региона в SDK:

```python
import os
from elevenlabs import ElevenLabs, ElevenLabsEnvironment

client = ElevenLabs(
    api_key=os.getenv("ELEVENLABS_API_KEY"),
    environment=ElevenLabsEnvironment.PRODUCTION_EU,
)
```

```typescript
import { ElevenLabsClient, ElevenLabsEnvironment } from "@elevenlabs/elevenlabs-js";

const client = new ElevenLabsClient({
  apiKey: process.env.ELEVENLABS_API_KEY,
  environment: ElevenLabsEnvironment.ProductionEu,
});
```

Для Enterprise-аккаунтов также доступен **Zero Retention Mode** — query-параметр `enable_logging=false` (история и request stitching в этом режиме не сохраняются).

#### 4. Передача новых/бета-полей, которых ещё нет в SDK

Если параметр уже есть в документации API, но установленная версия SDK ещё не знает о нём, передавай поле в **`snake_case`** (сериализация SDK его не трогает):
- Python: `request_options={"additional_body_parameters": {"new_field": "value"}}`
- TypeScript (`@elevenlabs/elevenlabs-js` v2.59.0+, только JSON-тела): `{ additionalBodyParameters: { new_field: "value" } }`

#### 5. Одноразовые токены для фронтенда (Single-Use Tokens)

Если браузер или мобильное приложение подключается напрямую к WebSocket/STT/TTS, бэкенд выпускает временный токен (живёт **15 минут**, сгорает при первом использовании):

```bash
curl -X POST "https://api.elevenlabs.io/v1/single-use-token/realtime_scribe" \
  -H "xi-api-key: $ELEVENLABS_API_KEY"
```

Допустимые значения `token_type`: `realtime_scribe` (поддерживает query-параметр `max_session_duration_seconds`), `batch_scribe`, `tts_websocket`. Ответ: `{"token": "sutkn_..."}`.

> Проверка: `.env` добавлен в `.gitignore`, запрос `GET /v1/user/subscription` с `xi-api-key` возвращает `200 OK`.

### Способ D. ElevenLabs CLI и офлайн-генерация скиллов

Подходит для терминальных агентов и управления агентами ElevenAgents как кодом (Git + CI/CD):

```bash
# macOS / Linux (рекомендуется)
brew install elevenlabs/tap/elevenlabs

# или кроссплатформенно через npm
npm install -g @elevenlabs/cli

# или shell installer
curl --proto '=https' --tlsv1.2 -LsSf https://github.com/elevenlabs/cli/releases/latest/download/elevenlabs-cli-installer.sh | sh
```

Авторизация (выбери один вариант):

```bash
# Вариант 1: OAuth через браузер (сохраняет токен в системный keyring)
elevenlabs auth login

# Вариант 2: переменная окружения
export ELEVENLABS_API_KEY="your-api-key"
```

Генерация актуальных `SKILL.md` из встроенной схемы CLI (работает **офлайн** и без API-ключа):

```bash
elevenlabs generate-skills
# или в выбранный каталог:
elevenlabs generate-skills --output-dir .agents/skills
```

Инициализация проекта ElevenAgents-as-Code:

```bash
elevenlabs agents init
```

> Проверка: `elevenlabs --version` выполняется без ошибок, в каталоге появились файлы скиллов `SKILL.md`.

## Актуальная матрица моделей (декабрь 2026)

Всегда явно передавай `model_id` — не полагайся на значения по умолчанию (для некоторых старых эндпоинтов дефолт указывает на устаревшую модель).

### Text-to-Speech (TTS)

| `model_id` | Языки | Задержка / лимит | Когда брать | Важные ограничения |
|---|---|---|---|---|
| `eleven_v4` | 90+ (вкл. `ru`) | Стандартная / до 100 000 симв. | **Флагман по умолчанию.** Лучшее качество, эмоции, диалоги, audio tags (`[whispers]`, `[laughs]`) | Поддерживает только `stability` и `similarity_boost`; **нет** `style`, `speed`, SSML и `stream-input` WebSocket |
| `eleven_v4_turbo` | 90+ | ~100 мс (медиана) | Real-time TTS для кастомных голосовых пайплайнов с выразительностью v4 | Для интерактивных диалогов и стриминга |
| `eleven_flash_v2_5` | 32 (вкл. `ru`) | ~100 мс / до 40 000 симв. | Самая низкая цена (**на 50% дешевле** за символ) и `stream-input` WebSocket | Меньше эмоциональной вариативности |
| `eleven_multilingual_v2` | 29 (вкл. `ru`) | Стандартная / до 10 000 симв. | Стабильная ровная подача на длинных текстах | Параметр `language_code` **не поддерживается** |
| `eleven_v3` / `eleven_v3_conversational` | 70+ | Стандартная / ~165 мс | Предыдущее выразительное поколение (лимит 5 000 симв. у `eleven_v3`) | Для новых проектов лучше `eleven_v4` / `eleven_v4_turbo` |

### Speech-to-Text (STT)

| `model_id` | Назначение | Ключевые возможности |
|---|---|---|
| `scribe_v3` | **Флагман для файлов** (`POST /v1/speech-to-text`, до 5 ГБ) | На 27% меньше WER по сравнению с v2, диаризация до 32 спикеров с выводом имён, `secondary_language_codes`, `numbers_format` (`digits`/`words`), keyterm prompting до 1 000 терминов, `transcript_edit` (+30% к цене), пословные таймкоды |
| `scribe_v3_live` | **Флагман для потокового STT** (`wss://api.elevenlabs.io/v1/speech-to-text/realtime?model_id=scribe_v3_live`) | На 44% ниже semantic WER по сравнению с `scribe_v2_realtime`, turn prediction, `multilang_mode=true`, библиотека до 10 000 терминов |
| `scribe_v2` / `scribe_v2_realtime` / `scribe_v2_medical` | Предыдущее поколение / медицина | `scribe_v2_medical` делает на 35% меньше ошибок на клинической речи |

### Голосовые агенты (End-to-End Speech-to-Speech)

| `model_id` | Назначение | Особенности |
|---|---|---|
| `eleven_realtime_v1_mini` | Быстрые естественные диалоги (ассистенты, тьюторы) | Единая модель: STT + turn-taking + LLM + TTS (90+ языков); работает в ElevenAgents и через OpenAI-совместимый Realtime API; без ZRM/HIPAA |
| `eleven_realtime_v1_max` | Сложные инструкции и многошаговый tool calling | Рассуждает перед ответом, вызывает инструменты; доступен в US/EU, поддерживает ZRM и HIPAA |

### Музыка, эффекты и обработка голоса

- **Музыка:** `music_v2_5` (флагман) или `music_v2`
- **Звуковые эффекты (SFX):** `eleven_text_to_sound_v3`
- **Voice Changer (Speech-to-Speech):** `eleven_voice_changer_v2`
- **Voice Design (Text-to-Voice):** `eleven_ttv_v3` (70+ языков) или `eleven_multilingual_ttv_v2` (29 языков)

### Устаревшие модели (не использовать в новом коде)

- `eleven_turbo_v2_5`, `eleven_turbo_v2` → заменить на `eleven_flash_v2_5`, `eleven_flash_v2`.
- `music_v1` → **будет удалена 31 января 2027** → заменить на `music_v2_5`.
- `eleven_text_to_sound_v2` → **будет удалена 1 марта 2027** → заменить на `eleven_text_to_sound_v3`.
- `eleven_multilingual_sts_v2`, `eleven_english_sts_v2` → заменить на `eleven_voice_changer_v2` (всегда передавай `model_id` явно).

## Готовые шаблоны кода и проверок

### 1. Бесплатный smoke-test ключа (0 кредитов)

Выполни **до** любых платных запросов:

```bash
# 1. Проверка ключа, тарифа и остатка лимитов
curl -sS "https://api.elevenlabs.io/v1/user/subscription" \
  -H "xi-api-key: $ELEVENLABS_API_KEY"

# 2. Список доступных моделей
curl -sS "https://api.elevenlabs.io/v1/models" \
  -H "xi-api-key: $ELEVENLABS_API_KEY"

# 3. Список voice_id в аккаунте
curl -sS "https://api.elevenlabs.io/v1/voices" \
  -H "xi-api-key: $ELEVENLABS_API_KEY"
```

### 2. Text-to-Speech + контроль расхода кредитов (`character-cost`, `request-id`)

**Python:**

```python
import os
from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs

load_dotenv()
client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))

response = client.text_to_speech.with_raw_response.convert(
    voice_id="JBFqnCBsd6RMkjVDRZzb",  # George (тестовый голос)
    text="Привет! Интеграция ElevenLabs работает.",
    model_id="eleven_v4",
    output_format="mp3_44100_128",
)

print("character-cost:", response.headers.get("character-cost"))
print("request-id:", response.headers.get("request-id"))
print("x-trace-id:", response.headers.get("x-trace-id"))

with open("output.mp3", "wb") as f:
    for chunk in response.data:
        f.write(chunk)
```

**TypeScript / Node.js (используй `Readable.fromWeb`):**

```typescript
import { ElevenLabsClient } from "@elevenlabs/elevenlabs-js";
import { createWriteStream } from "fs";
import { Readable } from "stream";
import { pipeline } from "stream/promises";
import "dotenv/config";

const client = new ElevenLabsClient();

const { data, rawResponse } = await client.textToSpeech
  .convert("JBFqnCBsd6RMkjVDRZzb", {
    text: "Привет! Интеграция ElevenLabs работает.",
    modelId: "eleven_v4",
    outputFormat: "mp3_44100_128",
  })
  .withRawResponse();

console.log("character-cost:", rawResponse.headers.get("character-cost"));
console.log("request-id:", rawResponse.headers.get("request-id"));

await pipeline(Readable.fromWeb(data as any), createWriteStream("output.mp3"));
```

**CLI:**

```bash
elevenlabs text-to-speech convert \
  --voice-id JBFqnCBsd6RMkjVDRZzb \
  --text "Привет! Интеграция ElevenLabs работает." \
  --model-id eleven_v4 \
  --output output.mp3
```

**cURL:**

```bash
curl -X POST "https://api.elevenlabs.io/v1/text-to-speech/JBFqnCBsd6RMkjVDRZzb?output_format=mp3_44100_128" \
  -H "xi-api-key: $ELEVENLABS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"text":"Привет! Тест связи.","model_id":"eleven_v4"}' \
  --output output.mp3
```

Для пословных таймкодов (субтитры) используй `POST /v1/text-to-speech/{voice_id}/with-timestamps`, для потокового ответа — `/stream`.

### 3. Speech-to-Text (`scribe_v3`, расшифровка файла)

```bash
curl -X POST "https://api.elevenlabs.io/v1/speech-to-text" \
  -H "xi-api-key: $ELEVENLABS_API_KEY" \
  -F "model_id=scribe_v3" \
  -F "file=@sample.mp3" \
  -F "diarize=true" \
  -F "timestamps_granularity=word"
```

### 4. Встраивание готового виджета ElevenAgents на сайт

```html
<elevenlabs-convai agent-id="YOUR_AGENT_ID"></elevenlabs-convai>
<script src="https://unpkg.com/@elevenlabs/convai-widget-embed" async type="text/javascript"></script>
```

## Частые ошибки и диагностика

| Симптом / HTTP-код | Вероятная причина | Что сделать агенту |
|---|---|---|
| `401 Unauthorized` | Неверный или истёкший User API key; не подгружен `.env`; несовпадение региона (Global vs EU/IN/SG residency) | Проверить `ELEVENLABS_API_KEY` в окружении, срок жизни ключа и региональный base URL |
| `403 Forbidden` | Сработал IP allowlist; ключ отключён из-за утечки в GitHub (`exposed_publicly`); не хватает scope; запрошен формат выше тарифа (`mp3_44100_192` — Creator+, `pcm_44100`/`wav_44100` — Pro+) | Проверить внешний IP, права ключа и тариф; для теста снизить `output_format` до `mp3_44100_128` |
| `422 Unprocessable Entity` | Несовместимый параметр модели (`style`/`speed` в `eleven_v4` или `language_code` в `eleven_multilingual_v2`), либо неверный `voice_id` | Сверить поля с матрицей моделей и проверить `voice_id` через `GET /v1/voices` |
| `429 Too Many Requests` | Превышен лимит одновременных запросов тарифа (concurrency) или дневной лимит MCP | Добавить очередь и экспоненциальный backoff с jitter; не повторять запрос в плотном цикле |
| Ошибка записи аудио в Node.js | `client.textToSpeech.convert()` возвращает Web `ReadableStream`, а не Node `Readable` и не `Buffer` | Использовать `Readable.fromWeb(data)` или читать чанки через `for await` |
| Дубли инструментов в MCP | Подключены одновременно `/v1/mcp` и `/v1/mcp-creative` | Оставить только один нужный коннектор |

## Чек-лист проверки

Не говори ученику «готово», пока не пройдёшь все пункты:

1. **Секреты защищены:** в коде и Git-индексе нет ключей и токенов, `.env` / `.env.local` добавлен в `.gitignore`, ключ не выводился в чат и во фронтенд.
2. **Доступ и лимиты проверены (0 кредитов):** `GET /v1/user/subscription` вернул `200 OK`, статус активный, остаток символов достаточен.
3. **Функциональный smoke-test пройден:**
   - для SDK/REST/CLI — короткий тестовый TTS-запрос (3–5 слов) создал непустой `output.mp3` (> 1 КБ), в логе проверены `character-cost` и `request-id`;
   - для Hosted MCP — выполнен read-only запрос (`creative_list_voices`), подтверждён нужный workspace.
4. **Зависимости и модели актуальны:** нет пакета `elevenlabs` (v1) в JS/TS, нет локального `elevenlabs-mcp`, не используются deprecated `model_id`.

Официальная документация: [elevenlabs.io/docs/overview/intro](https://elevenlabs.io/docs/overview/intro) и индекс для ИИ-агентов [elevenlabs.io/docs/llms.txt](https://elevenlabs.io/docs/llms.txt).
