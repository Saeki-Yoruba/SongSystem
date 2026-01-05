from fastapi import APIRouter
from sqlmodel import Session, select
from db import engine
from models.tag import Tag

router = APIRouter(prefix="/tags", tags=["Tags"])


# 前端會一次抓全部，然後自行分類 (song/work)
@router.get("/")
def get_all_tags():
    with Session(engine) as session:
        stmt = select(Tag).order_by(Tag.name)
        tags = session.exec(stmt).all()

        return [
            {
                "id": t.id,
                "name": t.name,
                "type": t.type,
                "energy": t.energy,
            }
            for t in tags
        ]

@router.get("/{tag_id}/songs")
def get_songs_by_tag(tag_id: int):
    with Session(engine) as session:
        tag = session.get(Tag, tag_id)
        if not tag:
            return {"error": "Tag not found"}

        songs = tag.songs
        return [
            {
                "song_id": s.id,
                "title": s.title,
                "duration_sec": s.duration_sec,

                # 作品名稱（可點作品頁）
                "work_id": s.work_id,
                "full_work_name": s.full_work_name,

                # 製作者
                "producer_id": s.producer_id,
                "producer": s.producer.name if s.producer else None,
            }
            for s in songs
        ]
