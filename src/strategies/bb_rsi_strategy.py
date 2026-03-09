import pandas as pd
import numpy as np
from src.strategies.base_strategy import BaseStrategy


class BollingerRSIStrategy(BaseStrategy):
    """볼린저 밴드와 RSI를 결합한 역추세(Mean-Reversion) 전략"""

    def __init__(self, rsi_buy: int = 30, rsi_sell: int = 70):
        self.rsi_buy = rsi_buy
        self.rsi_sell = rsi_sell

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        data = df.copy()
        data['Signal'] = 0  # 초기값 세팅 (0: Hold)

        # 방어적 프로그래밍: 필수 지표 존재 여부 확인
        required_cols = ['Close', 'BB_lower', 'BB_upper', 'RSI_14']
        if not all(col in data.columns for col in required_cols):
            raise KeyError(f"전략 실행에 필요한 필수 지표가 누락되었습니다: {required_cols}")

        # 1. 매수 조건 (Buy Signal: 1)
        buy_condition = (data['Close'] <= data['BB_lower']) & (data['RSI_14'] <= self.rsi_buy)

        # 2. 매도 조건 (Sell Signal: -1)
        sell_condition = (data['Close'] >= data['BB_upper']) | (data['RSI_14'] >= self.rsi_sell)

        # 시그널 매핑 (벡터화 연산으로 속도 최적화)
        data.loc[buy_condition, 'Signal'] = 1
        data.loc[sell_condition, 'Signal'] = -1

        return data
