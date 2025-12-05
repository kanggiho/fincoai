from db import get_conn
from stock_downloader import get_stock_list
import FinanceDataReader as fdr
import datetime
import numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed

# 누락되거나 추가된 데이터 업데이트 코드

def get_latest_date(symbol):
    """각 스레드에서 DB 연결 새로 만들고 최신 날짜 조회"""
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT MAX(date)
        FROM price_daily
        WHERE symbol = %s
    """, (symbol,))
    result = cur.fetchone()

    cur.close()
    conn.close()
    return result[0]


def to_float(x):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return None
    return float(x)


def to_int(x):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return None
    return int(x)


def process_symbol(symbol, today):
    """하나의 종목을 병렬로 처리하는 함수"""

    try:
        # DB 연결은 스레드마다 별도로
        conn = get_conn()
        cur = conn.cursor()

        latest = get_latest_date(symbol)

        if latest is None:
            return f"[INFO] {symbol}: 기존 데이터 없음 → Skip"

        if latest >= today:
            return f"[SKIP] {symbol}: 최신"

        start_date = latest + datetime.timedelta(days=1)
        df = fdr.DataReader(symbol, start=start_date, end=today)

        if df is None or df.empty:
            return f"[WARN] {symbol}: 새 데이터 없음"

        inserted_rows = 0
        for date, row in df.iterrows():
            cur.execute("""
                INSERT INTO price_daily(symbol, date, open, high, low, close, volume)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT(symbol, date) DO NOTHING
            """, (
                symbol,
                date.date(),
                to_float(row.get("Open")),
                to_float(row.get("High")),
                to_float(row.get("Low")),
                to_float(row.get("Close")),
                to_int(row.get("Volume"))
            ))
            inserted_rows += cur.rowcount

        conn.commit()
        cur.close()
        conn.close()

        return f"[DONE] {symbol}: +{inserted_rows} rows"

    except Exception as e:
        return f"[ERROR] {symbol}: {e}"


def save_price_incremental_fast():
    stock_list = get_stock_list()
    today = datetime.date.today()

    MAX_WORKERS = 40  # 더 빠르게 하고 싶으면 50~80까지도 가능

    print(f"🔥 시작: 병렬 수집 (스레드 {MAX_WORKERS} 개)")

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = [
            executor.submit(process_symbol, symbol, today)
            for symbol in stock_list["symbol"]
        ]

        for future in as_completed(futures):
            print(future.result())

    print("🔥 Incremental Load Completed (FAST PARALLEL)")


if __name__ == "__main__":
    save_price_incremental_fast()
