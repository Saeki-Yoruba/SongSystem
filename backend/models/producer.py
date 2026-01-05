from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship


class Producer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    school: str
    weight: float = 1.0

    songs: List["Song"] = Relationship(back_populates="producer")
