from enum import StrEnum, auto
from pydantic import BaseModel, Field

from datetime import datetime

class Status(StrEnum):
    OK = auto()
    HTTP_ERROR = auto()
    NETWORK_ERROR = auto()
    BLOCKED_BY_ROBOTS = auto()
    NOT_HTML = auto()

class Page(BaseModel):
    url: str
    attempts: int
    fetched_at: datetime
    status: Status
    title: str | None = None
    text: str | None = None
    word_count: int | None = None

    html: str | None = Field(default = None, exclude = True)
    

