from abc import ABC, abstractmethod
import pandas as pd


class BaseStrategy(ABC):
    """모든 매매 전략의 기본이 되는 추상 클래스"""

    @abstractmethod
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        보조지표가 포함된 DataFrame을 입력받아 매수/매도 시그널을 생성합니다.
        반환되는 DataFrame에는 'Signal' 컬럼이 포함되어야 합니다. (1: 매수, -1: 매도, 0: 관망)
        """
        pass
