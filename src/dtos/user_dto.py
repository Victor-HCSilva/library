from dataclasses import dataclass


@dataclass
class UserCreateDTO:
    name: str
    password: str
    is_admin: str
    permission_level: int

    def validate(self):
        self.min_pass_len = 6
        if self.permission_level < 1 or self.permission_level > 3:
            raise (
                "Nivel de permissão deve ser: 1 para leitura - 2 para leitura e atualização e 3 para todas as ações"
            )
        if len(self.password) < self.min_pass_len:
            raise (f"Senha com menos de {self.min_pass_len} não pode ser atribuida")
        return True
