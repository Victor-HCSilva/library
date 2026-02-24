import os
import random
from datetime import datetime, timedelta

import psycopg
from faker import Faker

# Configurações
DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgres://usuario:senha@localhost:5432/nome_do_banco"
)

fake = Faker()


def seed_database():
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                print("--- Criando Tabelas ---")
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS author (
                        id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        created_at TIMESTAMP NOT NULL DEFAULT NOW(),
                        name TEXT NOT NULL UNIQUE
                    );

                    CREATE TABLE IF NOT EXISTS category (
                        id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        created_at TIMESTAMP NOT NULL DEFAULT NOW(),
                        name TEXT NOT NULL UNIQUE
                    );

                    CREATE TABLE IF NOT EXISTS state (
                        id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        created_at TIMESTAMP NOT NULL DEFAULT NOW(),
                        name TEXT NOT NULL UNIQUE
                    );

                    CREATE TABLE IF NOT EXISTS book (
                        id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        book_name TEXT NOT NULL,
                        release_date INTEGER,
                        state_id INTEGER REFERENCES state(id),
                        category_id INTEGER REFERENCES category(id),
                        in_use BOOLEAN NOT NULL DEFAULT TRUE,
                        created_at TIMESTAMP NOT NULL DEFAULT NOW()
                    );

                    CREATE TABLE IF NOT EXISTS book_authors (
                        book_id INTEGER NOT NULL REFERENCES book(id) ON DELETE CASCADE,
                        author_id INTEGER NOT NULL REFERENCES author(id) ON DELETE CASCADE,
                        PRIMARY KEY (book_id, author_id)
                    );

                    CREATE TABLE IF NOT EXISTS permission (
                        id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        can_delete BOOLEAN DEFAULT FALSE,
                        can_update BOOLEAN DEFAULT FALSE,
                        can_list BOOLEAN DEFAULT TRUE,
                        description TEXT UNIQUE
                    );

                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        name TEXT NOT NULL UNIQUE,
                        password TEXT NOT NULL,
                        is_admin BOOLEAN DEFAULT FALSE,
                        permission_level INTEGER NOT NULL REFERENCES permission(id),
                        created_at TIMESTAMP NOT NULL DEFAULT NOW()
                    );

                    CREATE TABLE IF NOT EXISTS users_books (
                        id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        book_id INTEGER NOT NULL REFERENCES book(id),
                        user_id INTEGER NOT NULL REFERENCES users(id),
                        borrowed_at TIMESTAMP DEFAULT NOW(),
                        returned_at TIMESTAMP
                    );
                """)

                print("--- Inserindo Dados Base (Categorias, Estados, Permissões) ---")

                # Inserir Estados
                states = ["Novo", "Usado", "Danificado"]
                state_ids = []
                for s in states:
                    cur.execute(
                        "INSERT INTO state (name) VALUES (%s) ON CONFLICT DO NOTHING RETURNING id",
                        (s,),
                    )
                    res = cur.fetchone()
                    if res:
                        state_ids.append(res[0])

                # Inserir Categorias
                categories = ["Ficção", "Terror", "Romance", "Ciência", "História"]
                category_ids = []
                for c in categories:
                    cur.execute(
                        "INSERT INTO category (name) VALUES (%s) ON CONFLICT DO NOTHING RETURNING id",
                        (c,),
                    )
                    res = cur.fetchone()
                    if res:
                        category_ids.append(res[0])

                # Inserir Permissões
                permissions = [
                    (False, False, True, "Leitor"),
                    (False, True, True, "Bibliotecário"),
                    (True, True, True, "Admin"),
                ]
                permission_ids = []
                for p in permissions:
                    cur.execute(
                        "INSERT INTO permission (can_delete, can_update, can_list, description) VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING RETURNING id",
                        p,
                    )
                    res = cur.fetchone()
                    if res:
                        permission_ids.append(res[0])

                # Se já houver dados, vamos buscar os IDs existentes
                if not state_ids:
                    cur.execute("SELECT id FROM state")
                    state_ids = [r[0] for r in cur.fetchall()]
                if not category_ids:
                    cur.execute("SELECT id FROM category")
                    category_ids = [r[0] for r in cur.fetchall()]
                if not permission_ids:
                    cur.execute("SELECT id FROM permission")
                    permission_ids = [r[0] for r in cur.fetchall()]

                print("--- Gerando Autores ---")
                author_ids = []
                for _ in range(10):
                    cur.execute(
                        "INSERT INTO author (name) VALUES (%s) ON CONFLICT DO NOTHING RETURNING id",
                        (fake.name(),),
                    )
                    res = cur.fetchone()
                    if res:
                        author_ids.append(res[0])

                print("--- Gerando Usuários ---")
                user_ids = []
                for _ in range(5):
                    name = fake.user_name()
                    cur.execute(
                        """
                        INSERT INTO users (name, password, is_admin, permission_level) 
                        VALUES (%s, %s, %s, %s) RETURNING id
                    """,
                        (name, "senha123", False, random.choice(permission_ids)),
                    )
                    user_ids.append(cur.fetchone()[0])

                print("--- Gerando Livros e Vínculos ---")
                for _ in range(20):
                    cur.execute(
                        """
                        INSERT INTO book (book_name, release_date, state_id, category_id)
                        VALUES (%s, %s, %s, %s) RETURNING id
                    """,
                        (
                            fake.catch_phrase(),
                            random.randint(1950, 2024),
                            random.choice(state_ids),
                            random.choice(category_ids),
                        ),
                    )
                    book_id = cur.fetchone()[0]

                    # Vincula de 1 a 2 autores por livro
                    sampled_authors = random.sample(author_ids, random.randint(1, 2))
                    for a_id in sampled_authors:
                        cur.execute(
                            "INSERT INTO book_authors (book_id, author_id) VALUES (%s, %s)",
                            (book_id, a_id),
                        )

                    # Gerar alguns empréstimos aleatórios
                    if random.choice([True, False]):
                        u_id = random.choice(user_ids)
                        borrowed_at = fake.date_time_between(
                            start_date="-30d", end_date="now"
                        )
                        # Metade já devolveu
                        returned_at = (
                            borrowed_at + timedelta(days=7)
                            if random.choice([True, False])
                            else None
                        )
                        cur.execute(
                            """
                            INSERT INTO users_books (book_id, user_id, borrowed_at, returned_at)
                            VALUES (%s, %s, %s, %s)
                        """,
                            (book_id, u_id, borrowed_at, returned_at),
                        )

                conn.commit()
                print("✅ Banco de dados populado com sucesso!")

    except Exception as e:
        print(f"❌ Erro: {e}")


if __name__ == "__main__":
    seed_database()
