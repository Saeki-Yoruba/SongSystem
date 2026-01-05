from typing import Optional
from sqlmodel import SQLModel, Field


class SongSinger(SQLModel, table=True):
    song_id: Optional[int] = Field(default=None, foreign_key="song.id", primary_key=True)
    singer_id: Optional[int] = Field(default=None, foreign_key="singer.id", primary_key=True)
