from db import get_conn
from stock_downloader import get_stock_list

# 티커를 모두 저장하는 코드

def save_symbols():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS symbols (
            symbol VARCHAR(10) PRIMARY KEY,
            name VARCHAR(100),
            market VARCHAR(20)
        )
    """)

    df = get_stock_list()

    for _, row in df.iterrows():
        cur.execute("""
            INSERT INTO symbols (symbol, name, market)
            VALUES (%s, %s, %s)
            ON CONFLICT (symbol) DO NOTHING
        """, (row['symbol'], row['name'], row['market']))

    conn.commit()
    cur.close()
    conn.close()

    print("🔥 Symbols saved successfully!")


if __name__ == "__main__":
    save_symbols()
