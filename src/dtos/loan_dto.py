from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class LoanCreateDTO:
    user_id: int
    book_id: int


@dataclass
class LoanDTO:
    id: int
    user_id: int
    book_id: int
    borrowed_at: datetime
    returned_at: Optional[datetime] = None
    user_name: Optional[str] = None  # Útil para listagens
    book_name: Optional[str] = None  # Útil para listagens
