from dataclasses import dataclass
from datetime import datetime

# Enuns
CATEGORYS = ["romance", "poetry", "educational", "science fiction"]


@dataclass
class BookCreateDTO:
    book_name: str
    realease_date: int
    author: str
    state: str
    category: list[str]
    in_use: bool
    created_at: datetime

    def validate(self) -> True or None:
        for category in self.category:
            if category.lower() not in CATEGORYS:
                raise (
                    f"{self.category} not is a valid category, the categorys: {CATEGORYS}"
                )
        if self.realease_date > datetime.today().year or self.realease_date < 1500:
            raise (f"The realease date is not valid: {self.realease_date}")

        return True

    def prepare_data(self) -> tuple | None:
        self.validate()
        return (
            self.book_name,
            self.realease_date,
            self.author,
            self.state,
            self.category,
            self.in_use,
            self.created_at,
        )


@dataclass
class BookDTO:
    id: int or None
    book_name: str
    realease_date: int
    author: str
    state: str
    category: list[str]
    in_use: bool
    created_at: datetime
