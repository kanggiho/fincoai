from db import get_conn
from stock_downloader import get_price
from stock_downloader import get_stock_list

# 가격을 모두 저장하는 코드

def save_price(symbol):
    df = get_price(symbol)
    if df is None:
        return

    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS price_daily (
            symbol VARCHAR(10),
            date DATE,
            open FLOAT,
            high FLOAT,
            low FLOAT,
            close FLOAT,
            volume BIGINT,
            PRIMARY KEY(symbol, date)
        )
    """)

    for date, row in df.iterrows():
        cur.execute("""
            INSERT INTO price_daily(symbol, date, open, high, low, close, volume)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (symbol, date) DO NOTHING
        """, (
            row['symbol'],
            date,
            row['Open'],
            row['High'],
            row['Low'],
            row['Close'],
            row['Volume']
        ))

    conn.commit()
    cur.close()
    conn.close()
    print(f"Saved {symbol}")


if __name__ == "__main__":
    stock_list = get_stock_list()

    for symbol in stock_list['symbol']:
        save_price(symbol)
