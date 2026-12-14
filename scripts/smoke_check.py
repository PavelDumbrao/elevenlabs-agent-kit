#!/usr/bin/env python3
"""Бесплатная проверка ключа и окружения ElevenLabs (0 кредитов) + опциональный TTS-тест.

Работает на чистой стандартной библиотеке Python 3 (сторонние пакеты не нужны).
Никогда не печатает значение ELEVENLABS_API_KEY.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

REGIONS = {
    "global": "https://api.elevenlabs.io",
    "us": "https://api.us.elevenlabs.io",
    "eu": "https://api.eu.residency.elevenlabs.io",
    "in": "https://api.in.residency.elevenlabs.io",
    "sg": "https://api.sg.residency.elevenlabs.io",
}

DEFAULT_VOICE_ID = "JBFqnCBsd6RMkjVDRZzb"  # George
DEFAULT_MODEL_ID = "eleven_v4"


def load_env_files(cwd: Path) -> None:
    """Читает .env.local и .env из текущей папки, не перезаписывая уже заданные env vars."""
    for name in (".env.local", ".env"):
        path = cwd / name
        if not path.is_file():
            continue
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
                val = val[1:-1]
            if key and key not in os.environ:
                os.environ[key] = val


def request_json(url: str, api_key: str) -> tuple[int, dict | list, dict[str, str]]:
    req = urllib.request.Request(
        url,
        headers={
            "xi-api-key": api_key,
            "Accept": "application/json",
            "User-Agent": "elevenlabs-agent-kit-smoke/1.0",
        },
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = resp.read().decode("utf-8")
        headers = {k.lower(): v for k, v in resp.headers.items()}
        return resp.status, json.loads(body), headers


def explain_http_error(code: int, body: str) -> str:
    hints = {
        401: "401 Unauthorized: неверный/просроченный ключ или ключ от другого региона Data Residency.",
        403: "403 Forbidden: проверьте IP allowlist, права (scopes) ключа, тариф или статус GitHub secret scanning.",
        422: "422 Unprocessable Entity: проверьте voice_id, model_id и совместимость параметров модели.",
        429: "429 Too Many Requests: превышен лимит одновременных запросов или квота.",
    }
    hint = hints.get(code, f"HTTP {code}")
    snippet = body.strip().replace("\n", " ")[:240]
    return f"{hint} Ответ API: {snippet}"


def run_tts_test(base_url: str, api_key: str, voice_id: str, model_id: str, output_path: Path) -> int:
    url = f"{base_url}/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128"
    payload = json.dumps(
        {"text": "Привет! Проверка ElevenLabs.", "model_id": model_id},
        ensure_ascii=False,
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "User-Agent": "elevenlabs-agent-kit-smoke/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        audio = resp.read()
        headers = {k.lower(): v for k, v in resp.headers.items()}

    output_path.write_bytes(audio)
    size = len(audio)
    print(
        f"[TTS] OK -> {output_path} ({size} bytes) | "
        f"character-cost={headers.get('character-cost', '?')} | "
        f"request-id={headers.get('request-id', '?')} | "
        f"x-trace-id={headers.get('x-trace-id', '?')}"
    )
    if size <= 1024:
        print("[TTS] Внимание: файл слишком маленький (<= 1024 bytes).", file=sys.stderr)
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Проверка подключения ElevenLabs (0 кредитов по умолчанию).")
    parser.add_argument(
        "--region",
        choices=sorted(REGIONS),
        default=None,
        help="Регион API: global (default), us, eu, in, sg",
    )
    parser.add_argument(
        "--tts-test",
        action="store_true",
        help="Выполнить короткий тестовый TTS-запрос (тратит ~27 символов квоты).",
    )
    parser.add_argument("--voice-id", default=None, help=f"Voice ID для --tts-test (по умолчанию {DEFAULT_VOICE_ID})")
    parser.add_argument("--model-id", default=DEFAULT_MODEL_ID, help=f"Model ID для --tts-test (по умолчанию {DEFAULT_MODEL_ID})")
    parser.add_argument("--output", default="smoke_output.mp3", help="Путь сохранения MP3 при --tts-test")
    args = parser.parse_args()

    load_env_files(Path.cwd())

    api_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        print(
            "Ошибка: переменная ELEVENLABS_API_KEY не задана. "
            "Добавьте её в .env (или запустите npx -y @elevenlabs/cli@latest onboard init).",
            file=sys.stderr,
        )
        return 2

    region = (args.region or os.environ.get("ELEVENLABS_REGION", "global")).strip().lower()
    if region not in REGIONS:
        print(f"Ошибка: неизвестный регион '{region}'. Допустимо: {', '.join(REGIONS)}", file=sys.stderr)
        return 2

    base_url = REGIONS[region]
    print(f"[ENV] ELEVENLABS_API_KEY: set (len={len(api_key)}) | region={region} ({base_url})")

    try:
        status, sub, _ = request_json(f"{base_url}/v1/user/subscription", api_key)
        print(
            f"[1/3 Subscription] HTTP {status} | tier={sub.get('tier')} | status={sub.get('status')} | "
            f"chars={sub.get('character_count')}/{sub.get('character_limit')}"
        )

        status_m, models, _ = request_json(f"{base_url}/v1/models", api_key)
        model_ids = {m.get("model_id") for m in models if isinstance(m, dict)}
        flagships = [m for m in ("eleven_v4", "eleven_v4_turbo", "eleven_flash_v2_5", "eleven_multilingual_v2") if m in model_ids]
        print(f"[2/3 Models] HTTP {status_m} | всего={len(model_ids)} | флагманы={', '.join(flagships) or 'не найдены'}")

        status_v, voices_data, _ = request_json(f"{base_url}/v1/voices", api_key)
        voices = voices_data.get("voices", []) if isinstance(voices_data, dict) else []
        preview = ", ".join(f"{v.get('name')} ({v.get('voice_id')})" for v in voices[:5])
        print(f"[3/3 Voices] HTTP {status_v} | всего={len(voices)} | первые: {preview}")

        if args.tts_test:
            voice_id = (args.voice_id or os.environ.get("ELEVENLABS_VOICE_ID") or DEFAULT_VOICE_ID).strip()
            return run_tts_test(base_url, api_key, voice_id, args.model_id, Path(args.output))

    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(explain_http_error(exc.code, body), file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Сетевая ошибка: {exc.reason}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
