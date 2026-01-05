from typing import Optional, List
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship
from .work_tag import WorkTag


class Work(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    series: str
    series_weight: int = Field(default=1)
    created_at: datetime = Field(default_factory=datetime.now)

    songs: List["Song"] = Relationship(back_populates="work")

    tags: List["Tag"] = Relationship(
        back_populates="works",
        link_model=WorkTag
    )
