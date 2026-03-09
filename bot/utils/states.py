from enum import Enum

class UserState(Enum):
    WAITING_NAME = 1
    WAITING_DESCRIPTION = 2
    WAITING_VARIANTS = 3
    WAITING_API_KEY = 4