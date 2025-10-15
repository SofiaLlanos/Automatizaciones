import os
from dotenv import load_dotenv

load_dotenv("C:\\Users\\Usuario\\Desktop\\Amipass\\deals_apollo\\.env")

dict_db = {
    "Amipass_Amired": {"server": "SQLSERVER_SERVER_PROD",
                       "database": "SQLSERVER_DATABASE_AMIPASS_AMIRED",
                       "user": "SQLSERVER_USER_PROD",
                       "password": "SQLSERVER_PASSWORD_PROD"},
    "Amipass_Prod": {"server": "SQLSERVER_SERVER_REPORTERIA",
                     "database": "SQLSERVER_DATABASE_AMIPASS_PROD",
                     "user": "SQLSERVER_USER_REPORTERIA",
                     "password": "SQLSERVER_PASSWORD_REPORTERIA"},
    "Amipass_BI": {"server": "SQLSERVER_SERVER_REPORTERIA",
                     "database": "SQLSERVER_DATABASE_AMIPASS_BI",
                     "user": "SQLSERVER_USER_REPORTERIA",
                     "password": "SQLSERVER_PASSWORD_REPORTERIA"},
}

def get_sqlserver_config(db_name= str):
    return {
        "server": os.getenv(dict_db.get(db_name).get("server")),
        "database": os.getenv(dict_db.get(db_name).get("database")),
        "user": os.getenv(dict_db.get(db_name).get("user")),
        "password": os.getenv(dict_db.get(db_name).get("password")),
    }

def get_postgres_config():
    return {
        "host": os.getenv("POSTGRES_HOST"),
        "port": os.getenv("POSTGRES_PORT", "5432"),  
        "database": os.getenv("POSTGRES_DB"),
        "user": os.getenv("POSTGRES_USER"),
        "password": os.getenv("POSTGRES_PASSWORD"),
    }




