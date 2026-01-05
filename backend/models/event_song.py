from typing import Optional
from sqlmodel import SQLModel, Field, Relationship


class EventSong(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    event_id: int = Field(foreign_key="event.id")
    song_id: int = Field(foreign_key="song.id")

    stage_index: int = Field(default=0)
    track_index: int = Field(default=0)

    event: Optional["Event"] = Relationship(back_populates="event_songs")
    song: Optional["Song"] = Relationship(back_populates="event_songs")
