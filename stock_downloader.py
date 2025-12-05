import FinanceDataReader as fdr
import pandas as pd

# 주식 탑 순위를 가져오는 코드

def get_stock_list():
    kospi = fdr.StockListing('KOSPI')
    kosdaq = fdr.StockListing('KOSDAQ')

    df = pd.concat([kospi, kosdaq])
    df = df[['Code', 'Name', 'Market']]
    df = df.rename(columns={
        'Code': 'symbol',
        'Name': 'name',
        'Market': 'market'
    })

    return df


def get_price(symbol):
    try:
        df = fdr.DataReader(symbol)
        df['symbol'] = symbol
        return df
    except Exception as e:
        print(f"Error fetching {symbol}: {e}")
        return None


if __name__ == "__main__":
    stock_list = get_stock_list()
    print(stock_list.head())
