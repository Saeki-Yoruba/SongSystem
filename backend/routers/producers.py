from fastapi import APIRouter, HTTPException
from sqlalchemy import func
from sqlmodel import Session, select
from db import engine
from models.song import Song
from models.producer import Producer
from models.event_song import EventSong
from models.event import Event
from models.work import Work

router = APIRouter(prefix="/producers", tags=["Producers"])

@router.get("/all")
def get_all_producers():
    with Session(engine) as session:

        # 查所有 producer
        producers = session.exec(select(Producer)).all()

        # 查每位作者的歌曲數
        result = []
        for p in producers:
            stmt_count = (
                select(func.count())
                .select_from(Song)
                .where(Song.producer_id == p.id, Song.is_deleted == False)
            )
            count = session.exec(stmt_count).one()

            result.append({
                "id": p.id,
                "name": p.name,
                "school": p.school,
                "song_count": count,
            })

        # 依歌曲數排序（最多在前）
        result.sort(key=lambda x: x["song_count"], reverse=True)

        return result

@router.get("/info/{producer_id}")
def get_producer_info(producer_id: int):
    with Session(engine) as session:
        prod = session.get(Producer, producer_id)
        if not prod:
            raise HTTPException(404, "Producer not found")

        return {
            "id": prod.id,
            "name": prod.name,
            "school": prod.school,
            "weight": prod.weight,
        }

@router.get("/{producer_id}/songs")
def get_songs_by_producer(producer_id: int):
    with Session(engine) as session:

        # 確認 producer 存在
        producer = session.get(Producer, producer_id)
        if not producer:
            raise HTTPException(404, "Producer not found")

        # 查所有歌曲
        stmt = (
            select(Song, Work)
            .join(Work, Work.id == Song.work_id)
            .where(Song.producer_id == producer_id)
            .where(Song.is_deleted == False)
        )

        rows = session.exec(stmt).all()

        def get_last_used(song_id):
            stmt = (
                select(func.max(Event.event_date))
                .join(EventSong, Event.id == EventSong.event_id)
                .where(EventSong.song_id == song_id)
            )
            return session.exec(stmt).first()

        def get_usage(song_id):
            stmt = (
                select(func.count())
                .select_from(EventSong)
                .where(EventSong.song_id == song_id)
            )
            return session.exec(stmt).one()

        result = []
        for s, w in rows:
            result.append({
                "id": s.id,
                "title": s.title,
                "full_work_name": s.full_work_name,
                "duration_sec": s.duration_sec,
                "series": w.series,
                "usage_count": get_usage(s.id),
                "last_used": get_last_used(s.id),
                "note": s.note,
                "link": s.link,
            })

        return result
