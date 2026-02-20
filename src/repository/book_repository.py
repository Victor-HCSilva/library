import os
from datetime import datetime

from .base_db import BaseDB
from .dtos import BookCreateDTO, BookDTO

# TODO: Adicionar url aqui:
# Para evitar excessos de poolings
pool = ConnectionPool(os.getenv("DATABASE_URL"))


class BookRepository:
    valid_fields = [
        "book_name",
        "release_date",
        "state_id",
        "category_id",
        "in_use",
    ]

    def retrieve_format(self, rows: tuple):
        return {
            "id": rows[0],
            "book_name": rows[1],
            "release_date": rows[2],
            "authors": rows[3],
        }

    def list(self, limit: int = 10):
        with pool.connection() as conn:
            with conn.cursor() as cur:
                query = """
                SELECT COALESCE(json_agg(b), '[]'::json)
                FROM (
                    SELECT id, book_name, release_date
                    FROM book
                    LIMIT %s
                ) b;
                """
                cur.execute(query, (limit,))
                return cur.fetchone()[0]

    def retrieve(self, pk: int):
        with pool.connection() as conn:
            with conn.cursor() as cur:
                query = """
                SELECT 
                    b.id,
                    b.book_name,
                    b.release_date,
                    COALESCE(
                        json_agg(
                            json_build_object(
                                'id', a.id,
                                'name', a.name
                            )
                        ) FILTER (WHERE a.id IS NOT NULL),
                        '[]'
                    ) AS authors
                FROM book b
                LEFT JOIN book_authors ba ON ba.book_id = b.id
                LEFT JOIN author a ON a.id = ba.author_id
                WHERE b.id = %s
                GROUP BY b.id;
                """
                cur.execute(query, (pk,))
                row = cur.fetchone()

                if not row:
                    return None

                return {
                    "id": row[0],
                    "book_name": row[1],
                    "release_date": row[2],
                    "authors": row[3],
                }

    def create(self, book: BookCreateDTO):
        with pool.connection() as conn:
            with conn.cursor() as cur:

                # 1️⃣ cria o livro
                cur.execute(
                    """
                    INSERT INTO book
                    (book_name, release_date, state_id, category_id, in_use)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id;
                    """,
                    (
                        book.book_name,
                        book.release_date,
                        book.state_id,
                        book.category_id,
                        book.in_use,
                    ),
                )

                book_id = cur.fetchone()[0]

                # 2️⃣ cria os vínculos many-to-many
                if book.author_ids:
                    author_links = [
                        (book_id, author_id) for author_id in book.author_ids
                    ]

                    cur.executemany(
                        """
                        INSERT INTO book_authors (book_id, author_id)
                        VALUES (%s, %s);
                        """,
                        author_links,
                    )

                conn.commit()

                return book_id

    def update(self, new_book: dict):
        book_id = new_book.get("id")

        if not book_id:
            return None

        fields = []
        values = []

        for key, value in new_book.items():
            if key in self.valid_fields:
                fields.append(f"{key} = %s")
                values.append(value)

        if not fields:
            return None

        return self.retrieve(book_id)

        with pool.connection() as conn:
            with conn.cursor() as cur:

                query = f"""
                UPDATE book
                SET {", ".join(fields)}
                WHERE id = %s
                RETURNING *;
                """

                cur.execute(query, tuple(values))
                updated = cur.fetchone()

                if not updated:
                    return None

                # 🔥 Atualização de authors (many-to-many)
                if "author_ids" in new_book:
                    cur.execute(
                        "DELETE FROM book_authors WHERE book_id = %s;", (book_id,)
                    )

                    author_links = [(book_id, a_id) for a_id in new_book["author_ids"]]

                    cur.executemany(
                        """
                        INSERT INTO book_authors (book_id, author_id)
                        VALUES (%s, %s);
                        """,
                        author_links,
                    )

                conn.commit()

                return updated

    def delete(self, pk: int) -> bool:
        with pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM book WHERE id = %s RETURNING id;", (pk,))

                deleted = cur.fetchone()
                conn.commit()

                return bool(deleted)
