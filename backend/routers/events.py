from fastapi import APIRouter, HTTPException
from sqlalchemy import func
from sqlmodel import Session, select
from db import engine
from models.event import Event
from models.event_song import EventSong
from models.song import Song
from models.producer import Producer
from models.work import Work

router = APIRouter(prefix="/events", tags=["Events"])


@router.get("/all")
def get_all_events():
    with Session(engine) as session:

        stmt = select(Event).order_by(Event.event_date.desc())
        events = session.exec(stmt).all()

        result = []
        for e in events:

            # 自動判斷學期樣式：上學期 / 下學期
            name = e.name.strip()
            if "上" in name or "上學期" in name:
                semester = "upper"
            elif "下" in name or "下學期" in name:
                semester = "lower"
            elif "其他" in name:
                semester = "other"
            else:
                semester = "unknown"

            # 活動歌曲數量
            stmt_count = (
                select(func.count())
                .select_from(EventSong)
                .where(EventSong.event_id == e.id)
            )
            count = session.exec(stmt_count).one()

            result.append({
                "id": e.id,
                "name": e.name,
                "date": e.event_date,
                "semester": semester,       # ⭐ 前端依據這個決定顏色/樣式
                "song_count": count         # ⭐ 顯示活動內歌數
            })

        return result
@router.get("/{event_id}/songs")
def get_event_songs(event_id: int):
    with Session(engine) as session:

        event = session.get(Event, event_id)
        if not event:
            raise HTTPException(404, "Event not found")

        stmt = (
            select(EventSong, Song, Producer, Work)
            .join(Song, Song.id == EventSong.song_id)
            .join(Producer, Producer.id == Song.producer_id)
            .join(Work, Work.id == Song.work_id)
            .where(EventSong.event_id == event_id)
            .order_by(EventSong.stage_index.asc(), EventSong.track_index.asc())
        )

        rows = session.exec(stmt).all()

        result = []
        for es, s, p, w in rows:
            result.append({
                "song_id": s.id,
                "title": s.title,
                "full_work_name": s.full_work_name, 
                "series": w.series,    
                "producer": p.name,
                "school": p.school,
                "duration_sec": s.duration_sec,
                "stage_index": es.stage_index,
                "track_index": es.track_index,
            })

        return {
            "event": {
                "name": event.name,
                "date": event.event_date
            },
            "songs": result
        }

