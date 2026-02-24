"""Tabelas usadas"""

db = """
CREATE TABLE IF NOT EXISTS author (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    name TEXT NOT NULL UNIQUE -- Adicionado UNIQUE
);

CREATE TABLE IF NOT EXISTS category (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    name TEXT NOT NULL UNIQUE -- Adicionado UNIQUE
);

CREATE TABLE IF NOT EXISTS state (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    name TEXT NOT NULL UNIQUE -- Adicionado UNIQUE (ex: Novo, Usado, Danificado)
);

CREATE TABLE IF NOT EXISTS book (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    book_name TEXT NOT NULL,
    release_year INTEGER, -- Renomeado para clareza
    state_id INTEGER REFERENCES state(id),
    category_id INTEGER REFERENCES category(id),
    in_use BOOLEAN NOT NULL DEFAULT TRUE, -- Indica se o livro está ativo no acervo
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS book_authors (
    book_id INTEGER NOT NULL REFERENCES book(id) ON DELETE CASCADE,
    author_id INTEGER NOT NULL REFERENCES author(id) ON DELETE CASCADE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    PRIMARY KEY (book_id, author_id)
);

CREATE TABLE IF NOT EXISTS permission (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    can_delete BOOLEAN DEFAULT FALSE,
    can_update BOOLEAN DEFAULT FALSE,
    can_list BOOLEAN DEFAULT TRUE,
    description TEXT UNIQUE -- Ex: "Admin", "Bibliotecário", "Leitor"
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL UNIQUE, -- Unique para login
    password TEXT NOT NULL,
    is_admin BOOLEAN DEFAULT FALSE,
    permission_level INTEGER NOT NULL REFERENCES permission(id),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS users_books (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES book(id),
    user_id INTEGER NOT NULL REFERENCES users(id),
    borrowed_at TIMESTAMP NOT NULL DEFAULT NOW(),
    returned_at TIMESTAMP 
);
"""
