import logging
from src.collectors.kr_data_collector import KrxDataCollector
from src.indicators.indicators import FeatureEngineer
from src.strategies.bb_rsi_strategy import BollingerRSIStrategy
from src.backtesters.vectorized_backtester import VectorizedBacktester

# 로깅 설정 (메인에서 한 번만 설정)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def main():
    # 1. 데이터 수집
    logging.info("--- 1. 데이터 수집 시작 ---")
    collector = KrxDataCollector()
    raw_df = collector.fetch_ohlcv("005930", "2023-01-01", "2023-12-31")

    if raw_df.empty:
        logging.error("데이터 수집 실패. 파이프라인을 종료합니다.")
        return

    # 2. 피처 엔지니어링 (보조지표 추가)
    logging.info("--- 2. 보조지표 계산 시작 ---")
    processed_df = FeatureEngineer.apply_all(raw_df)

    # 3. 매매 시그널 생성
    logging.info("--- 3. 매매 시그널 생성 시작 ---")
    strategy = BollingerRSIStrategy(rsi_buy=30, rsi_sell=70)
    signal_df = strategy.generate_signals(processed_df)

    # # 4. 결과 확인 (Signal이 발생한 날짜만 필터링하여 출력)
    # print("\n[매수/매도 시그널 발생 내역]")
    # action_days = signal_df[signal_df['Signal'] != 0]
    #
    # if not action_days.empty:
    #     # 보기 쉽게 핵심 컬럼만 출력
    #     print(action_days[['Close', 'BB_lower', 'BB_upper', 'RSI_14', 'Signal']].tail(10))
    # else:
    #     print("지정된 기간 내에 매수/매도 조건에 부합하는 시그널이 없습니다.")
    #

    # --- [수정된 부분] 4. 백테스팅 실행 ---
    logging.info("--- 4. 백테스팅 실행 시작 ---")
    backtester = VectorizedBacktester(initial_capital=10_000_000)  # 천만원으로 시작
    metrics, result_df = backtester.run(signal_df)

    # 5. 최종 성과 리포트 출력
    print("\n" + "=" * 40)
    print("         [백테스팅 성과 리포트]         ")
    print("=" * 40)
    for key, value in metrics.items():
        print(f"* {key}: {value}")
    print("=" * 40)


if __name__ == "__main__":
    main()