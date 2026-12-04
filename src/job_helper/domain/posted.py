from enum import StrEnum


class PostedWindow(StrEnum):
    LAST_24H = "last_24h"
    LAST_WEEK = "last_week"
    ANY = "any"
