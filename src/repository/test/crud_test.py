import os
import sys
import traceback

# python -m src.db.test.crud_test
s = sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")

try:
    import sqlite3
    from datetime import datetime

    from ..db import DB
    from ..dtos import BookCreateDTO

except Exception as e:
    traceback.print_exc()
    print("Erro ao tentar importar: ", e)
    exit()


class TestOperations:
    db = DB(sqlite3, "books", "book")
    # The tables .__start__("""
       CREATE TABLE books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_name TEXT NOT NULL,
    release_date INTEGER,
    author INTEGER,
    state INTEGER,
    category INTEGER,
    created_at TEXT NOT NULL,
    FOREIGN KEY (author) REFERENCES author(id),
    FOREIGN KEY (state) REFERENCES state(id),
    FOREIGN KEY (category) REFERENCES category(id)
);
        """)

    def create(self):
        book = BookCreateDTO(
            book_name="Test",
            realease_date=1990,
            author="Self",
            state="using",
            category=["educational"],
            is_active=True,
            created_at=datetime.now(),
        )
        return self.db.create(book)

    def list(self):
        return self.db.list()

    def retrieve(self, pk):
        return self.db.retrieve(pk)

    def delete(self, pk):
        return self.db.delete(pk)


if __name__ == "__main__":
    test_db = TestOperations()

    print("Teste de criação")
    try:
        print("Retorno: ", test_db.create())
    except Exception as e:
        traceback.print_exc()
        print(f"Erro ocorrido: {e}")
        exit()

    print("\nTeste de listagem")
    try:
        print("Retorno: ", test_db.create())
    except Exception as e:
        traceback.print_exc()
        print(f"Erro ocorrido: {e}")
        exit()

    print("\nTeste de deleção")
    try:
        print("Retorno: ", test_db.create())
    except Exception as e:
        traceback.print_exc()
        print(f"Erro ocorrido: {e}")
        exit()

    print("\nTeste retrieve")
    try:
        pk = input("Insira o ID: ")
        print("Retorno: ", test_db.create(pk))
    except Exception as e:
        traceback.print_exc()
        print(f"Erro ocorrido: {e}")
        exit()
