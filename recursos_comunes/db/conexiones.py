from config import get_sqlserver_config, get_postgres_config
from urllib.parse import quote_plus
from sqlalchemy import create_engine

def connect_sqlserver(db_name=str):
    try:
        config = get_sqlserver_config(db_name)
        conn_str = (
            f"DRIVER={{ODBC Driver 18 for SQL Server}};"
            f"SERVER={config['server']};"
            f"DATABASE={config['database']};"
            f"UID={config['user']};"
            f"PWD={config['password']};"
            f"TrustServerCertificate=yes;"
            f"Encrypt=yes"
        )
        conn_str = quote_plus(conn_str)
        engine = create_engine(f'mssql+pyodbc:///?odbc_connect={conn_str}')
        return engine

    except Exception as e:
        print(f'Error conectando a SQL server: {e}')

def connect_postgres():
    try:
        config = get_postgres_config()
        conn_str = (
            f"postgresql+psycopg://{config['user']}:"
            f"{config['password']}@"
            f"{config['host']}:{config['port']}/"
            f"{config['database']}"
        )

        engine = create_engine(conn_str)
        print(conn_str)
        return engine

    except Exception as e:
        print(f'Error conectando a PostgreSQL: {e}')


    
    except Exception as e:
        print(f'Error conectando a SQL server: {e}')

