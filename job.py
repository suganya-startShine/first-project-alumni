from dataclasses import dataclass
from typing import List

@dataclass
class Job:
    id: str
    title: str
    company: str
    location: str
    salary: str
    posted_at: str
    skills: List[str]
    posted_by: str