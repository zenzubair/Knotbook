import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "mysecretkey"
    MYSQL_HOST = "localhost"
    MYSQL_USER = "root"
    MYSQL_PASSWORD = "12345678"
    MYSQL_DB = "knotbook"
    MYSQL_CURSORCLASS = "DictCursor"