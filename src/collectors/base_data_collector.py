from abc import ABC, abstractmethod
import pandas as pd
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class BaseDataCollector(ABC):
    """데이터 수집을 위한 추상 베이스 클래스 (확장성 확보)"""

    @abstractmethod
    def fetch_ohlcv(self, ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
        pass
