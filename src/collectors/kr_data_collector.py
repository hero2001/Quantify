from src.collectors.base_data_collector import BaseDataCollector

import numpy as np
import pandas as pd
from pykrx import stock
import time
import logging


class KrxDataCollector(BaseDataCollector):
    """국내 주식(pykrx) 데이터 수집기"""

    def __init__(self, sleep_time: float = 0.5):
        self.sleep_time = sleep_time  # API Rate Limit 방어용 대기 시간

    def get_ticker_name(self, ticker: str) -> str:
        """종목 코드를 입력받아 종목명을 반환합니다."""
        try:
            return stock.get_market_ticker_name(ticker)
        except Exception as e:
            logging.error(f"[{ticker}] 종목명 조회 실패: {e}")
            return "Unknown"

    def fetch_ohlcv(self, ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        특정 종목의 OHLCV 데이터와 메타데이터(종목코드, 종목명)를 수집합니다.
        """
        try:
            start_dt = start_date.replace("-", "")
            end_dt = end_date.replace("-", "")

            df = stock.get_market_ohlcv(start_dt, end_dt, ticker)
            time.sleep(self.sleep_time)

            if df.empty:
                logging.warning(f"[{ticker}] 조회된 데이터가 없습니다. 날짜를 확인하세요.")
                return pd.DataFrame()

            # 1. 컬럼명 표준화
            column_mapping = {
                '시가': 'Open', '고가': 'High', '저가': 'Low',
                '종가': 'Close', '거래량': 'Volume'
            }
            df = df.rename(columns=column_mapping)

            core_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
            available_columns = [col for col in core_columns if col in df.columns]
            df = df[available_columns]

            # 2. 메타데이터(종목코드, 종목명) 추가 (신규 로직)
            stock_name = self.get_ticker_name(ticker)
            df['Ticker'] = ticker
            df['Name'] = stock_name

            # 3. 예외 처리
            df = df.replace(0, np.nan).ffill()
            df.index.name = 'Date'

            logging.info(f"[{ticker} - {stock_name}] 데이터 수집 완료 ({len(df)} rows)")
            return df

        except Exception as e:
            logging.error(f"[{ticker}] 데이터 수집 중 오류 발생: {e}")
            return pd.DataFrame()


# --- 실행 테스트용 (이후 삭제하거나 주석 처리하세요) ---
if __name__ == "__main__":
    collector = KrxDataCollector(sleep_time=0.5)
    # 삼성전자 데이터 수집 테스트
    df_samsung = collector.fetch_ohlcv("005930", "2023-01-01", "2023-12-31")
    print(df_samsung.head())