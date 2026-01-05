from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from .song_singer import SongSinger


class Singer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    name: str
    name_normalized: str = Field(index=True)

    songs: List["Song"] = Relationship(
        back_populates="singers",
        link_model=SongSinger
    )
