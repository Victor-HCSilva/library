from dataclasses import dataclass
from datetime import datetime

# Se as categorias estão no banco, evite hardcoded enums no Python 
# para não desincronizar. Mas para validação simples, pode manter.
CATEGORYS = ["romance", "poetry", "educational", "science fiction"]

@dataclass
class BookCreateDTO:
    book_name: str
    release_date: int  # Corrigido o nome
    authors: list[str] # Alterado para lista, conforme tabela book_authors
    state: str         # O repository buscará o state_id
    category: str      # Alterado para str (já que no SQL o book tem apenas um category_id)
    in_use: bool = True
    created_at: datetime = datetime.now()

    def validate(self) -> bool:
        # Validação de categoria única
        if self.category.lower() not in CATEGORYS:
            raise ValueError(f"{self.category} is not a valid category. Valid: {CATEGORYS}")
        
        # Validação de ano
        current_year = datetime.today().year
        if self.release_date > current_year or self.release_date < 1500:
            raise ValueError(f"The release date is not valid: {self.release_date}")

        return True

    def prepare_data(self) -> tuple:
        self.validate()
        return (
            self.book_name,
            self.release_date,
            self.authors,
            self.state,
            self.category,
            self.in_use,
            self.created_at,
        )
