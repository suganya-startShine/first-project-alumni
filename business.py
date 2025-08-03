from dataclasses import dataclass

@dataclass
class Business:
    id: str
    name: str
    industry: str
    owner_id: str
    owner_name: str
    batch_year: int
    location: str