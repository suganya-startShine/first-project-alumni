from dataclasses import dataclass
from typing import Optional

@dataclass
class Alumni:
    id: str
    user_id: str
    batch_year: int
    industry: str
    location: Optional[str] = None