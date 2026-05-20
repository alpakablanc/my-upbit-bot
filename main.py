"""업비트 BTC 시세 + DXY 조회 후 텔레그램으로 전송."""

from __future__ import annotations

import logging
import sys
import time
from datetime import datetime, timezone

from config import get_alert_interval_seconds
from quotes import DXY_YAHOO_SYMBOL, UPBIT_BTC_MARKET, get_dxy_last_close, get_upbit_btc_krw
from telegram_notify import send_telegram_message

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def _fmt_krw(v: float | None) -> str:
    if v is None:
        return "조회 실패"
    return f"{v:,.0f} KRW"


def _fmt_dxy(v: float | None) -> str:
    if v is None:
        return "조회 실패"
    return f"{v:.2f}"


def build_message() -> str:
    btc = get_upbit_btc_krw()
    dxy = get_dxy_last_close()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines = [
        "시세 스냅샷",
        f"시각: {now}",
        "",
        f"업비트 {UPBIT_BTC_MARKET}: {_fmt_krw(btc)}",
        f"달러 인덱스 DXY ({DXY_YAHOO_SYMBOL}, yfinance 종가): {_fmt_dxy(dxy)}",
    ]
    return "\n".join(lines)


def run_once() -> int:
    """한 번 조회·전송. 성공 0, 실패 1."""
    try:
        msg = build_message()
        logger.info("%s", msg.replace("\n", " | "))
        send_telegram_message(msg)
    except RuntimeError as e:
        logger.error("%s", e)
        return 1
    logger.info("텔레그램 전송 완료")
    return 0


def main() -> int:
    interval = get_alert_interval_seconds()
    if interval <= 0:
        logger.info("시세 조회 및 텔레그램 전송 (1회)")
        return run_once()

    logger.info("ALERT_INTERVAL_SECONDS=%s — 이 간격으로 반복합니다. 중단: Ctrl+C", interval)
    while True:
        run_once()
        logger.info("%s초 대기 중…", interval)
        try:
            time.sleep(interval)
        except KeyboardInterrupt:
            logger.info("사용자 중단")
            return 0


if __name__ == "__main__":
    sys.exit(main())
