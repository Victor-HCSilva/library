from decouple import config

DEBUG = config("DEBUG", True)
DB_NAME = config(DB_NAME, "booksDB")
DB_TABLE = config(DB_NAME, "books")
