import os

from ...configs import pool
from .dtos import LoanCreateDTO


class LoanRepository:

    def borrow_book(self, data: LoanCreateDTO) -> int:
        """
        Registra um novo empréstimo.
        """
        with pool.connection() as conn:
            with conn.cursor() as cur:
                # Opcional: Verificar se o livro já não está emprestado (não devolvido)
                cur.execute(
                    """
                    SELECT id FROM users_books 
                    WHERE book_id = %s AND returned_at IS NULL
                """,
                    (data.book_id,),
                )

                if cur.fetchone():
                    raise Exception("Este livro já está emprestado no momento.")

                # Insere o empréstimo
                cur.execute(
                    """
                    INSERT INTO users_books (user_id, book_id, borrowed_at)
                    VALUES (%s, %s, NOW())
                    RETURNING id;
                """,
                    (data.user_id, data.book_id),
                )

                loan_id = cur.fetchone()[0]
                return loan_id

    def return_book(self, loan_id: int) -> bool:
        """
        Atualiza o empréstimo com a data de devolução (Update).
        """
        with pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE users_books
                    SET returned_at = NOW()
                    WHERE id = %s AND returned_at IS NULL
                    RETURNING id;
                """,
                    (loan_id,),
                )

                updated = cur.fetchone()
                return updated is not None

    def list_active_loans(self):
        """
        Lista todos os livros que estão atualmente com usuários.
        """
        with pool.connection() as conn:
            with conn.cursor() as cur:
                query = """
                SELECT 
                    json_agg(json_build_object(
                        'loan_id', ub.id,
                        'user_name', u.name,
                        'book_name', b.book_name,
                        'borrowed_at', ub.borrowed_at
                    ))
                FROM users_books ub
                JOIN users u ON u.id = ub.user_id
                JOIN book b ON b.id = ub.book_id
                WHERE ub.returned_at IS NULL;
                """
                cur.execute(query)
                return cur.fetchone()[0] or []

    def get_user_history(self, user_id: int):
        """
        Retorna o histórico de livros de um usuário específico.
        """
        with pool.connection() as conn:
            with conn.cursor() as cur:
                query = """
                SELECT json_agg(h) FROM (
                    SELECT 
                        b.book_name, 
                        ub.borrowed_at, 
                        ub.returned_at
                    FROM users_books ub
                    JOIN book b ON b.id = ub.book_id
                    WHERE ub.user_id = %s
                    ORDER BY ub.borrowed_at DESC
                ) h;
                """
                cur.execute(query, (user_id,))
                return cur.fetchone()[0] or []
