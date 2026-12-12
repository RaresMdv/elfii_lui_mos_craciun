from enum import Enum

class UserRole(str, Enum):
    USER = "user"
    MODERATOR = "moderator"
    RECEPTIONER = "receptioner"
    SUPERADMIN = "superadmin"

class LetterStatus(str, Enum):
    UNCLAIMED = "unclaimed"
    CLAIMED = "claimed"
    COMPLETED = "completed"