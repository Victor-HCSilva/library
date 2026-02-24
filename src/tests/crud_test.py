import os
import sys
import traceback

from src.repository.book_repository import BookRepository
from src.repository.loan_repository import LoanRepository

s = sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")
b_repository = BookRepository()


if __name__ == "__main__":
    repo = LoanRepository()

    # 1. Usuário id=5 quer pegar o livro id=10
    try:
        novo_emprestimo_id = repo.borrow_book(LoanCreateDTO(user_id=5, book_id=10))
        print(f"Empréstimo realizado! ID: {novo_emprestimo_id}")
    except Exception as e:
        print(e)

    # 2. Usuário devolveu o livro
    sucesso = repo.return_book(novo_emprestimo_id)
    if sucesso:
        print("Livro devolvido com sucesso!")

    # 3. Ver quem está com livros agora
    pendentes = repo.list_active_loans()
    print(pendentes)
