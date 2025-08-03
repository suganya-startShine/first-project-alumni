from dataclasses import dataclass

@dataclass
class Event:
    id: str
    title: str
    description: str
    date: str
    location: str