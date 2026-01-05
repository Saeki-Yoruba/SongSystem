from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship


class Event(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    name: str
    event_date: str

    event_songs: List["EventSong"] = Relationship(back_populates="event")
