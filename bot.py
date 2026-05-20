"""GitHub Actions용 매크로·코인 에이전트 뼈대: 시세 수집 → (선택) Claude 판단 → 텔레그램 알림.

실제 주문은 ENABLE_UPBIT_TRADING=true 이고 TRADE_AMOUNT_KRW>0 일 때만 실행됩니다.
기본값은 분석·알림만 수행합니다."""

from __future__ import annotations

import logging
import os
import re
import sys

import pyupbit
import yfinance as yf
from anthropic import Anthropic
from dotenv import load_dotenv

from config import get_access_key, get_claude_api_key, get_secret_key
from telegram_notify import send_telegram_message

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

TICKER_DXY = "DX-Y.NYB"
TICKER_US10Y = "^TNX"
MARKET_BTC = "KRW-BTC"


def _env_truthy(name: str, default: str = "false") -> bool:
    return os.getenv(name, default).strip().lower() in ("1", "true", "yes", "on")


def _last_close(ticker: str) -> float | None:
    try:
        hist = yf.Ticker(ticker).history(period="5d", auto_adjust=True)
        if hist is None or hist.empty or "Close" not in hist.columns:
            return None
        return float(hist["Close"].iloc[-1])
    except Exception:
        logger.exception("yfinance 조회 실패: %s", ticker)
        return None


def get_macro_data() -> tuple[float | None, float | None]:
    return _last_close(TICKER_DXY), _last_close(TICKER_US10Y)


def _parse_signal(text: str) -> str:
    """Claude 출력 끝줄의 SIGNAL: BUY|SELL|HOLD 를 파싱. 없으면 HOLD."""
    for line in reversed(text.strip().splitlines()):
        m = re.match(r"^\s*SIGNAL:\s*(BUY|SELL|HOLD)\s*$", line, re.I)
        if m:
            return m.group(1).upper()
    return "HOLD"


def _claude_analyze(dxy: float | None, us10y: float | None, btc: float | None) -> str:
    api_key = get_claude_api_key()
    if not api_key:
        return "CLAUDE_API_KEY가 없어 LLM 판단을 건너뜁니다."

    model = os.getenv("CLAUDE_MODEL", "claude-3-5-haiku-20241022").strip()
    client = Anthropic(api_key=api_key)

    prompt = (
        f"현재 DXY(종가 추정): {dxy}, 미 국채 10년 수익률(^TNX, 퍼센트 포인트 근사): {us10y}, "
        f"업비트 BTC 원화 가격: {btc}.\n"
        "시장을 간단히 분석한 뒤 한국어로 짧게 이유를 적고, "
        "반드시 마지막 줄에만 다음 중 하나를 정확히 출력하세요:\n"
        "SIGNAL: BUY\n"
        "또는 SIGNAL: SELL\n"
        "또는 SIGNAL: HOLD"
    )

    msg = client.messages.create(
        model=model,
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
    )
    if not msg.content:
        return "(Claude 응답 본문 없음)"
    block = msg.content[0]
    text = getattr(block, "text", None) or str(block)
    return text.strip()


def _maybe_trade(signal: str) -> str:
    if signal != "BUY":
        return "주문: 없음 (신호가 BUY 아님)"
    if not _env_truthy("ENABLE_UPBIT_TRADING", "false"):
        return "주문: 스킵 (ENABLE_UPBIT_TRADING=false)"
    try:
        amount = int(os.getenv("TRADE_AMOUNT_KRW", "0").strip() or "0")
    except ValueError:
        amount = 0
    if amount <= 0:
        return "주문: 스킵 (TRADE_AMOUNT_KRW<=0)"

    try:
        upbit = pyupbit.Upbit(get_access_key(), get_secret_key())
        res = upbit.buy_market_order(MARKET_BTC, amount)
        logger.info("업비트 매수 응답 수신: %s", type(res).__name__)
        return f"주문: 시장가 매수 요청 완료 ({amount:,} KRW)"
    except RuntimeError as e:
        return f"주문: 스킵 — {e}"
    except Exception as e:
        logger.exception("업비트 주문 실패")
        return f"주문: 실패 — {type(e).__name__}: {e}"


def run_agent() -> int:
    dxy, us10y = get_macro_data()
    try:
        btc_raw = pyupbit.get_current_price(MARKET_BTC)
        btc = float(btc_raw) if btc_raw is not None else None
    except Exception:
        logger.exception("업비트 BTC 가격 조회 실패")
        btc = None

    logger.info("매크로 스냅샷: DXY=%s US10Y=%s BTC=%s", dxy, us10y, btc)

    try:
        llm_text = _claude_analyze(dxy, us10y, btc)
    except Exception:
        logger.exception("Claude 호출 실패")
        llm_text = "Claude 호출 중 오류가 났습니다. 로그를 확인하세요."

    signal = _parse_signal(llm_text) if get_claude_api_key() else "HOLD"
    trade_line = _maybe_trade(signal)

    lines = [
        "[Crypto Agent]",
        f"DXY ({TICKER_DXY}): {dxy if dxy is not None else 'N/A'}",
        f"US10Y ({TICKER_US10Y}): {us10y if us10y is not None else 'N/A'}",
        f"Upbit {MARKET_BTC}: {f'{btc:,.0f} KRW' if btc is not None else 'N/A'}",
        "",
        "--- Claude ---",
        llm_text,
        "",
        f"파싱 신호: {signal}",
        trade_line,
    ]
    summary = "\n".join(lines)

    try:
        send_telegram_message(summary)
    except Exception:
        logger.exception("텔레그램 전송 실패")
        return 1

    logger.info("실행 완료 (텔레그램 전송됨)")
    return 0


if __name__ == "__main__":
    sys.exit(run_agent())
