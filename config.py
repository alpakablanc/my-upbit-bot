"""환경 변수 로드 및 실행 옵션."""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()


def get_access_key() -> str:
    key = os.getenv("UPBIT_ACCESS_KEY", "").strip()
    if not key:
        raise RuntimeError("UPBIT_ACCESS_KEY가 설정되지 않았습니다. .env를 확인하세요.")
    return key


def get_secret_key() -> str:
    key = os.getenv("UPBIT_SECRET_KEY", "").strip()
    if not key:
        raise RuntimeError("UPBIT_SECRET_KEY가 설정되지 않았습니다. .env를 확인하세요.")
    return key


def is_dry_run() -> bool:
    return os.getenv("DRY_RUN", "true").strip().lower() in ("1", "true", "yes", "on")


def get_telegram_bot_token() -> str:
    # GitHub 가이드의 TELEGRAM_TOKEN 과 로컬 .env 의 TELEGRAM_BOT_TOKEN 모두 허용
    token = (
        os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        or os.getenv("TELEGRAM_TOKEN", "").strip()
    )
    if not token:
        raise RuntimeError(
            "텔레그램 봇 토큰이 없습니다. TELEGRAM_BOT_TOKEN 또는 TELEGRAM_TOKEN을 설정하세요."
        )
    return token


def get_telegram_chat_id() -> str:
    chat = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not chat:
        raise RuntimeError("TELEGRAM_CHAT_ID가 설정되지 않았습니다. .env를 확인하세요.")
    return chat


def get_claude_api_key() -> str | None:
    key = os.getenv("CLAUDE_API_KEY", "").strip()
    return key or None


def get_alert_interval_seconds() -> int:
    """0이면 한 번 전송 후 종료. 3600이면 1시간마다 반복."""
    raw = os.getenv("ALERT_INTERVAL_SECONDS", "0").strip()
    try:
        n = int(raw)
    except ValueError:
        return 0
    return max(0, n)
