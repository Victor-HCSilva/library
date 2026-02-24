from decouple import config
from psycopg_pool import ConnectionPool

DEBUG = config("DEBUG", True)
DB_NAME = config(DB_NAME, "booksDB")
DB_TABLE = config(DB_NAME, "books")

pool = pool = ConnectionPool(os.getenv("DATABASE_URL"))
