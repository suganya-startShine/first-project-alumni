import re

def is_valid_location(location: str) -> bool:
    return bool(location and len(location) <= 100)

def is_valid_industry(industry: str) -> bool:
    return bool(industry and len(industry) <= 50)