import enum

class ClassCategory(str, enum.Enum):
    LANGUAGE = "language"
    MUSIC = "music"
    ACADEMIC = "academic"
    SPORTS = "sports"
    ART = "art"
    TECHNOLOGY = "technology"
    COOKING = "cooking"
    BUSINESS = "business"
    HEALTH = "health"
    OTHER = "other"
