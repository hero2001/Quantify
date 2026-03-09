import pandas as pd
import numpy as np
import talib
import logging


class FeatureEngineer:
    """TA-Lib 기반 기술적 지표(Feature) 생성기"""

    @staticmethod
    def add_trend_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """추세 지표: 이동평균선(SMA), MACD"""
        df['SMA_20'] = talib.SMA(df['Close'], timeperiod=20)
        df['SMA_60'] = talib.SMA(df['Close'], timeperiod=60)
        df['MACD'], df['MACD_signal'], df['MACD_hist'] = talib.MACD(
            df['Close'], fastperiod=12, slowperiod=26, signalperiod=9
        )
        return df

    @staticmethod
    def add_momentum_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """모멘텀 지표: RSI, Stochastic"""
        df['RSI_14'] = talib.RSI(df['Close'], timeperiod=14)
        df['Stoch_K'], df['Stoch_D'] = talib.STOCH(
            df['High'], df['Low'], df['Close'],
            fastk_period=14, slowk_period=3, slowk_matype=0, slowd_period=3, slowd_matype=0
        )
        return df

    @staticmethod
    def add_volatility_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """변동성 지표: 볼린저 밴드(Bollinger Bands), ATR"""
        df['BB_upper'], df['BB_middle'], df['BB_lower'] = talib.BBANDS(
            df['Close'], timeperiod=20, nbdevup=2, nbdevdn=2, matype=0
        )
        df['ATR_14'] = talib.ATR(df['High'], df['Low'], df['Close'], timeperiod=14)
        return df

    @classmethod
    def apply_all(cls, df: pd.DataFrame, drop_nan: bool = True) -> pd.DataFrame:
        """
        모든 지표를 한 번에 계산하여 DataFrame에 추가합니다.
        :param df: OHLCV 데이터가 포함된 DataFrame
        :param drop_nan: 지표 계산을 위한 초기 윈도우 기간의 결측치 제거 여부
        """
        if df.empty:
            return df

        data = df.copy()  # 원본 데이터 오염 방지(방어적 프로그래밍)

        try:
            data = cls.add_trend_indicators(data)
            data = cls.add_momentum_indicators(data)
            data = cls.add_volatility_indicators(data)

            if drop_nan:
                # MACD(26일) 등 장기 지표 계산 시 발생하는 앞부분의 NaN 행 제거
                data = data.dropna()

            logging.info(f"기술적 지표 계산 완료. 현재 형태: {data.shape}")
            return data

        except KeyError as e:
            logging.error(f"필수 컬럼이 누락되었습니다: {e}")
            return df
        except Exception as e:
            logging.error(f"지표 계산 중 오류 발생: {e}")
            return df


# --- 실행 테스트용 ---
if __name__ == "__main__":
    # 절대 경로(Absolute Import)로 수정
    from src.collectors.kr_data_collector import KrxDataCollector

    collector = KrxDataCollector()
    raw_df = collector.fetch_ohlcv("005930", "2023-01-01", "2023-12-31")

    if not raw_df.empty:
        processed_df = FeatureEngineer.apply_all(raw_df)
        print(processed_df.tail())