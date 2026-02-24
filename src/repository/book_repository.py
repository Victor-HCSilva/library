import os

from ...configs pool

class BookRepository:
    valid_fields = ["book_name", "release_date", "state_id", "category_id", "in_use"]

    def list(self, limit: int = 10):
        with pool.connection() as conn:
            with conn.cursor() as cur:
                # Retorna como JSON direto do banco (muito rápido)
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
                    b.id, b.book_name, b.release_date, b.state_id, b.category_id,
                    COALESCE(json_agg(json_build_object('id', a.id, 'name', a.name)) 
                             FILTER (WHERE a.id IS NOT NULL), '[]') AS authors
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
                    "state_id": row[3],
                    "category_id": row[4],
                    "authors": row[5],
                }

    def create(self, book: BookCreateDTO):
        with pool.connection() as conn:
            with conn.cursor() as cur:
                # 1. Inserir Livro
                cur.execute(
                    """
                    INSERT INTO book (book_name, release_date, state_id, category_id, in_use)
                    VALUES (%s, %s, %s, %s, %s) RETURNING id;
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

                # 2. Inserir Autores (Many-to-Many)
                if book.author_ids:
                    author_links = [(book_id, a_id) for a_id in book.author_ids]
                    cur.executemany(
                        "INSERT INTO book_authors (book_id, author_id) VALUES (%s, %s);",
                        author_links,
                    )
                return book_id  # O pool commita automaticamente ao sair do bloco se não houver erro

    def update(self, book_id: int, update_data: dict):
        fields = []
        values = []

        for key, value in update_data.items():
            if key in self.valid_fields:
                fields.append(f"{key} = %s")
                values.append(value)

        if not fields and "author_ids" not in update_data:
            return None

        with pool.connection() as conn:
            with conn.cursor() as cur:
                # Atualiza campos básicos do livro
                if fields:
                    values.append(book_id)
                    query = f"UPDATE book SET {', '.join(fields)} WHERE id = %s"
                    cur.execute(query, tuple(values))

                # Atualiza autores (deleta antigos e insere novos)
                if "author_ids" in update_data:
                    cur.execute(
                        "DELETE FROM book_authors WHERE book_id = %s", (book_id,)
                    )
                    author_links = [
                        (book_id, a_id) for a_id in update_data["author_ids"]
                    ]
                    cur.executemany(
                        "INSERT INTO book_authors (book_id, author_id) VALUES (%s, %s)",
                        author_links,
                    )
        return self.retrieve(book_id)

    def delete(self, pk: int) -> bool:
        with pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM book WHERE id = %s RETURNING id;", (pk,))
                return cur.fetchone() is not None
