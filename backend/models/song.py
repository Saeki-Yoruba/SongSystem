from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship

from .event_song import EventSong
from .song_singer import SongSinger
from .singer import Singer
from .song_tag import SongTag
from .tag import Tag
from .work import Work
from .producer import Producer


class Song(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    duration_sec: int
    year: Optional[int] = None
    link: Optional[str] = None
    note: Optional[str] = None

    full_work_name: str
    full_work_normalized: str = Field(index=True)

    work_id: Optional[int] = Field(foreign_key="work.id")
    producer_id: Optional[int] = Field(foreign_key="producer.id")

    is_deleted: bool = Field(default=False)
    title_normalized: str = Field(index=True)

    # 快取欄位
    usage_count: int = Field(default=0)
    first_used_at: Optional[str] = None
    last_used_at: Optional[str] = None

    work: Optional["Work"] = Relationship(back_populates="songs")
    producer: Optional["Producer"] = Relationship(back_populates="songs")

    event_songs: List[EventSong] = Relationship(back_populates="song")

    singers: List[Singer] = Relationship(
        back_populates="songs",
        link_model=SongSinger
    )

    tags: List[Tag] = Relationship(
        back_populates="songs",
        link_model=SongTag
    )
