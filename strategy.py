"""매매 전략: 여기서 조건을 구현하세요."""

from __future__ import annotations

import logging

from upbit_client import UpbitClient

logger = logging.getLogger(__name__)

# 예시 마켓 (필요 시 변경)
DEFAULT_MARKET = "KRW-BTC"


def run_once(client: UpbitClient) -> None:
    """한 번의 판단/주문 사이클."""
    price = client.get_current_price(DEFAULT_MARKET)
    logger.info("현재가 %s: %s", DEFAULT_MARKET, price)

    # TODO: 지표·포지션·리스크에 따라 buy_market_order / sell_market_order 호출
    # 예: client.buy_market_order(DEFAULT_MARKET, 5000)  # 5천원 시장가 매수
