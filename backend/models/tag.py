from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from .song_tag import SongTag
from .work_tag import WorkTag


class Tag(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    name: str
    type: str
    energy: int = Field(default=0)
    description: Optional[str] = None

    songs: List["Song"] = Relationship(back_populates="tags", link_model=SongTag)
    works: List["Work"] = Relationship(back_populates="tags", link_model=WorkTag)
