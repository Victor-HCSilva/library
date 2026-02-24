import os

from ...configs import pool
from ..dtos.loan_dtos import LoanCreateDTO, LoanDTO
from .permissions_enums import LEVEL_1, LEVEL_2, LEVEL_3


def get_field_or_error(kwargs, field):
    if (value := kwargs.get(field)) is None:
        raise ValueError(f"O campo {field} não está presente")  # Corrigido raise
    return value


class UserRepository:
    # Ajustado para bater com as colunas da tabela 'users'
    valid_fields = ["name", "password", "is_admin", "permission_level"]

    def list(self, limit: int = 10):
        with pool.connection() as conn:
            with conn.cursor() as cur:
                query = """
                SELECT COALESCE(json_agg(u), '[]'::json)
                FROM (
                    SELECT id, name, is_admin, permission_level
                    FROM users
                    LIMIT %s
                ) u;
                """
                cur.execute(query, (limit,))
                return cur.fetchone()[0]

    def get_permission(self, user_id: int):
        """
        Busca as permissões reais do banco e retorna o nível mapeado
        """
        with pool.connection() as conn:
            with conn.cursor() as cur:
                query = """
                SELECT u.is_admin, p.id
                FROM users u
                JOIN permission p ON u.permission_level = p.id
                WHERE u.id = %s
                """
                cur.execute(query, (user_id,))
                row = cur.fetchone()

                if not row:
                    return None

                is_admin, perm_id = row

                # Lógica baseada nos seus Enums
                if is_admin:
                    if perm_id == 3:
                        return LEVEL_3
                    if perm_id == 2:
                        return LEVEL_2
                return LEVEL_1

    def create(self, **kwargs):
        """
        Cria o usuário.
        Nota: A tabela users_books é para empréstimos,
        então não deve ser preenchida na criação do usuário.
        """
        name = get_field_or_error(kwargs, "name")
        password = get_field_or_error(kwargs, "password")
        is_admin = kwargs.get("is_admin", False)
        permission_level = get_field_or_error(kwargs, "permission_level")

        with pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO users (name, password, is_admin, permission_level)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id;
                    """,
                    (name, password, is_admin, permission_level),
                )
                user_id = cur.fetchone()[0]
                return user_id

    def update(self, user_id: int, **kwargs):
        fields = []
        values = []

        for key, value in kwargs.items():
            if key in self.valid_fields:
                fields.append(f"{key} = %s")
                values.append(value)

        if not fields:
            return None

        with pool.connection() as conn:
            with conn.cursor() as cur:
                values.append(user_id)
                query = f"""
                UPDATE users
                SET {", ".join(fields)}
                WHERE id = %s
                RETURNING id;
                """
                cur.execute(query, tuple(values))
                updated = cur.fetchone()
                return updated is not None

    def delete(self, pk: int) -> bool:
        with pool.connection() as conn:
            with conn.cursor() as cur:
                # O nome da tabela no SQL é 'users'
                cur.execute("DELETE FROM users WHERE id = %s RETURNING id;", (pk,))
                deleted = cur.fetchone()
                return bool(deleted)
