from enum import Enum

class RouteType(str, Enum):
    VECTOR_SEARCH = "VECTOR_SEARCH"
    CALCULATION   = "CALCULATION"
    SUMMARIZE     = "SUMMARIZE"
    CHITCHAT      = "CHITCHAT"
