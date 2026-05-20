"""텔레그램 Bot API로 메시지 전송(표준 라이브러리만 사용)."""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request

from config import get_telegram_bot_token, get_telegram_chat_id

logger = logging.getLogger(__name__)


def send_telegram_message(text: str, *, timeout_sec: float = 30.0) -> None:
    token = get_telegram_bot_token()
    chat_id = get_telegram_chat_id()
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        logger.error("텔레그램 HTTP 오류: %s %s", e.code, err)
        raise RuntimeError(f"텔레그램 전송 실패: HTTP {e.code}") from e

    if not body.get("ok"):
        raise RuntimeError(f"텔레그램 API 오류: {body}")
