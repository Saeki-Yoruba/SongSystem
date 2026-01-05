from typing import Optional
from sqlmodel import SQLModel, Field


class WorkTag(SQLModel, table=True):
    work_id: Optional[int] = Field(default=None, foreign_key="work.id", primary_key=True)
    tag_id: Optional[int] = Field(default=None, foreign_key="tag.id", primary_key=True)
