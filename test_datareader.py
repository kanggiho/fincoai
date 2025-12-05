import FinanceDataReader as fdr

# 주가 가져오기 테스트 코드

# 삼성전자 주가 가져오기
df = fdr.DataReader('005930')


print(df.head())
print(df.tail())
