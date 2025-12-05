import psycopg2

# postgre 연결 코드

def get_conn():
    conn = psycopg2.connect(
        host="localhost",
        user="root",
        password="1234",
        database="finco_db",
        port=5432
    )
    return conn
