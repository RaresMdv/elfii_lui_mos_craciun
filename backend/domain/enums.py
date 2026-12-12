from enum import Enum

class UserRole(str, Enum):
    USER = "user"
    RECEPTIONIST = "receptionist"
    SUPERADMIN = "superadmin"

class LetterStatus(str, Enum):
    UNCLAIMED = "unclaimed"
    CLAIMED = "claimed"
    COMPLETED = "completed"