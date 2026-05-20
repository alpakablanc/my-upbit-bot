"""업비트 API 래퍼. DRY_RUN 시 주문은 실행하지 않습니다."""

from __future__ import annotations

import logging
from typing import Any

import pyupbit

from config import get_access_key, get_secret_key, is_dry_run

logger = logging.getLogger(__name__)


class UpbitClient:
    def __init__(self) -> None:
        self._dry = is_dry_run()
        if self._dry:
            logger.warning("DRY_RUN=true — 실제 주문은 보내지 않습니다.")
            self._upbit: pyupbit.Upbit | None = None
        else:
            self._upbit = pyupbit.Upbit(get_access_key(), get_secret_key())

    @property
    def dry_run(self) -> bool:
        return self._dry

    def get_balance(self, ticker: str = "KRW") -> float:
        """KRW 또는 코인 심볼 잔고 (예: ticker='KRW', 'BTC')."""
        if self._dry:
            return 0.0
        assert self._upbit is not None
        bal = self._upbit.get_balance(ticker)
        return float(bal) if bal is not None else 0.0

    def get_current_price(self, market: str) -> float | None:
        return pyupbit.get_current_price(market)

    def buy_market_order(self, market: str, amount_krw: float) -> Any:
        """시장가 매수 (원화 금액)."""
        if self._dry:
            logger.info("[DRY_RUN] buy_market_order %s amount_krw=%s", market, amount_krw)
            return {"dry_run": True, "market": market, "amount_krw": amount_krw}
        assert self._upbit is not None
        return self._upbit.buy_market_order(market, amount_krw)

    def sell_market_order(self, market: str, volume: float) -> Any:
        """시장가 매도 (코인 수량)."""
        if self._dry:
            logger.info("[DRY_RUN] sell_market_order %s volume=%s", market, volume)
            return {"dry_run": True, "market": market, "volume": volume}
        assert self._upbit is not None
        return self._upbit.sell_market_order(market, volume)
