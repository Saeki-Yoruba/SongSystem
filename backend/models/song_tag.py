from typing import Optional
from sqlmodel import SQLModel, Field


class SongTag(SQLModel, table=True):
    song_id: Optional[int] = Field(default=None, foreign_key="song.id", primary_key=True)
    tag_id: Optional[int] = Field(default=None, foreign_key="tag.id", primary_key=True)
