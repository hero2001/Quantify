import pandas as pd
import numpy as np
import logging


class VectorizedBacktester:
    """Pandas 벡터화 연산을 활용한 초고속 롱온리(Long-only) 백테스터"""

    def __init__(self, initial_capital: float = 10_000_000.0, fee_rate: float = 0.002):
        self.initial_capital = initial_capital
        # fee_rate: 0.2% (한국 증권사 수수료 + 증권거래세 + 약간의 슬리피지 보수적 가정)
        self.fee_rate = fee_rate

    def run(self, df: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
        data = df.copy()

        # 1. 포지션(Position) 생성 (Long-only 기준)
        # Signal 1: 매수(100% 비중), Signal -1: 매도(현금 100%), Signal 0: 유지
        data['Position'] = np.nan
        data.loc[data['Signal'] == 1, 'Position'] = 1
        data.loc[data['Signal'] == -1, 'Position'] = 0
        data['Position'] = data['Position'].ffill().fillna(0)  # 이전 포지션 유지

        # 2. 벤치마크(단순 보유, Buy & Hold) 수익률
        data['Market_Return'] = data['Close'].pct_change()
        data['Market_Cum_Return'] = (1 + data['Market_Return']).cumprod()

        # 3. 전략 수익률 계산 (핵심: shift(1) 적용)
        # [방어적 프로그래밍] 어제(t-1) 발생한 포지션으로 오늘(t)의 종가 변동 수익을 얻음
        data['Strategy_Return'] = data['Position'].shift(1) * data['Market_Return']

        # 4. 거래 비용(수수료/세금) 차감
        # 포지션이 변동될 때(0->1 또는 1->0) 거래 발생으로 간주
        data['Trade'] = data['Position'].diff().abs().fillna(0)
        data['Strategy_Return'] -= data['Trade'] * self.fee_rate

        # 5. 누적 수익률 및 계좌 잔고 산출
        data['Strategy_Cum_Return'] = (1 + data['Strategy_Return']).cumprod()
        data['Balance'] = self.initial_capital * data['Strategy_Cum_Return']

        # 6. MDD (Maximum Drawdown, 최대 낙폭) 계산
        data['Peak'] = data['Strategy_Cum_Return'].cummax()
        data['Drawdown'] = (data['Strategy_Cum_Return'] - data['Peak']) / data['Peak']
        mdd = data['Drawdown'].min()

        # 7. 성과 리포트용 지표 딕셔너리 생성
        total_return = (data['Strategy_Cum_Return'].iloc[-1] - 1) * 100
        market_return = (data['Market_Cum_Return'].iloc[-1] - 1) * 100

        metrics = {
            "Total_Return(%)": round(total_return, 2),
            "Market_Return(%)": round(market_return, 2),
            "MDD(%)": round(mdd * 100, 2),
            "Total_Trades": int(data['Trade'].sum())
        }

        logging.info(f"백테스트 완료: 수익률 {metrics['Total_Return(%)']}%, MDD {metrics['MDD(%)']}%")
        return metrics, data