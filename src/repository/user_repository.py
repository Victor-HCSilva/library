pool = ConnectionPool(os.getenv("DATABASE_URL"))


def get_field_or_error(kwargs, field):
    if (name := kwargs.get(field, None)) is None:
        raise (f"O campo {field} não está presente")
    return name


class UserRepository:
    valid_fields = ["name", "password", "is_admin", "permissions"]

    def list(self, limit: int = 10):
        with pool.connection() as conn:
            with conn.cursor() as cur:
                query = """
                SELECT COALESCE(json_agg(b), '[]'::json)
                FROM (
                    SELECT name, is_admin, permission_level)
                    FROM users
                    LIMIT %s
                ) b;
                """
                cur.execute(query, (limit,))
                return cur.fetchone()[0]

    def get_permission(self, pk):
        with pool.connection() as conn:
            with conn.cursor() as cur:
                query = """
                SELECT COALESCE(json_agg(b), '[]'::json)
                FROM (SELECT permission_level, )
                    FROM users
                    WHERE id = %s
                ) b;
                """
                cur.execute(query, (pk,))
                permission_id = cur.fetchone()[0]
                is_admin = cur.fetchone()[1]

                second_query = """
                SELECT permission_level FROM permission_level WHERE id = %s
                """
                cus.second_query(second_query, (permission_id,))
                permission = cursor.fetchone()[0]

                if is_admin:
                    if permission == 3:
                        return "list", "create", "update", "delete"
                    elif permission == 2:
                        return "list", "create", "update"
                else:
                    return "list"

    def update(self, **kwargs):
        user = kwargs.get("id")

        if not user:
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
                UPDATE user
                SET {", ".join(fields)}
                WHERE id = %s
                RETURNING *;
                """
                cur.execute(query, tuple(values))
                updated = cur.fetchone()

                if not updated:
                    return None

                conn.commit()

                return updated

    def create(self, **kwargs):
        with pool.connection() as conn:
            with conn.cursor() as cur:
                data = tuple([v for k, v in kwargs.items()])
                cur.execute(
                    """
                    INSERT INTO user
                    (name, password, is_admin, permission_level)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id;
                    """,
                    (),
                )
                conn.commit()
                return cur.fetchone()[0]

    def delete(self, pk: int) -> bool:
        with pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM user WHERE id = %s RETURNING id;", (pk,))
                deleted = cur.fetchone()
                conn.commit()
                return bool(deleted)
