"""업비트 BTC 시세 및 달러 인덱스(DXY) 조회."""

from __future__ import annotations

import logging

import pyupbit
import yfinance as yf

logger = logging.getLogger(__name__)

# 야후 파이낸스 ICE 달러 인덱스(통상 DXY 지표로 쓰는 선물/지수 심볼)
DXY_YAHOO_SYMBOL = "DX-Y.NYB"
UPBIT_BTC_MARKET = "KRW-BTC"


def get_upbit_btc_krw() -> float | None:
    """업비트 KRW-BTC 현재가(공개 API, 별도 API 키 불필요)."""
    try:
        p = pyupbit.get_current_price(UPBIT_BTC_MARKET)
        return float(p) if p is not None else None
    except Exception:
        logger.exception("업비트 BTC 가격 조회 실패")
        return None


def get_dxy_last_close() -> float | None:
    """yfinance로 달러 인덱스(DXY에 해당하는 DX-Y.NYB) 최근 종가."""
    try:
        hist = yf.Ticker(DXY_YAHOO_SYMBOL).history(period="10d", auto_adjust=True)
        if hist is None or hist.empty or "Close" not in hist.columns:
            return None
        return float(hist["Close"].iloc[-1])
    except Exception:
        logger.exception("DXY(yfinance) 조회 실패")
        return None
