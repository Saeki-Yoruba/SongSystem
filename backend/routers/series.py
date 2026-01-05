from fastapi import APIRouter
from sqlalchemy import func
from sqlmodel import Session, select
from db import engine
from models.song import Song
from models.work import Work
from models.producer import Producer
from models.event_song import EventSong
from models.event import Event
from difflib import SequenceMatcher
import unicodedata

router = APIRouter(prefix="/series", tags=["Series"])


def normalize(text: str):
    if not text:
        return ""
    return unicodedata.normalize("NFKC", text).lower().strip()


def fuzzy_related_work_ids(session, target_work_id: int, threshold: float = 0.65):
    """找出 series 名稱相似度 ≥ threshold 的所有 work_id"""

    # 先取得傳入的 series 名稱
    target_work = session.get(Work, target_work_id)
    if not target_work:
        return [target_work_id]

    target = normalize(target_work.series)

    # 找全部作品
    stmt = select(Work)
    all_works = session.exec(stmt).all()

    related_ids = []

    for w in all_works:
        series_norm = normalize(w.series)
        sim = SequenceMatcher(None, target, series_norm).ratio()

        if sim >= threshold:
            related_ids.append(w.id)

    return related_ids


@router.get("/{work_id}/songs")
def get_songs_by_work_group(work_id: int):
    with Session(engine) as session:

        # ⭐ 取得所有相似作品的 work_id（含自己本身）
        related_ids = fuzzy_related_work_ids(session, work_id)

        stmt = (
            select(Song, Work, Producer)
            .join(Work, Work.id == Song.work_id)
            .join(Producer, Producer.id == Song.producer_id)
            .where(Work.id.in_(related_ids))
            .where(Song.is_deleted == False)
            .order_by(Work.id, Song.id)
        )

        rows = session.exec(stmt).all()

        # 包裝使用紀錄函式
        def last_used(song_id):
            stmt2 = (
                select(func.max(Event.event_date))
                .join(EventSong, Event.id == EventSong.event_id)
                .where(EventSong.song_id == song_id)
            )
            return session.exec(stmt2).first()

        def usage(song_id):
            stmt3 = (
                select(func.count())
                .select_from(EventSong)
                .where(EventSong.song_id == song_id)
            )
            return session.exec(stmt3).one()

        # 最終回傳結果（包含多個系列）
        result = []
        for s, w, p in rows:
            result.append({
                "id": s.id,
                "title": s.title,
                "full_work_name": s.full_work_name,
                "producer": p.name,
                "school": p.school,
                "duration_sec": s.duration_sec,
                "last_used": last_used(s.id),
                "usage_count": usage(s.id),
                "note": s.note,
                "link": s.link,
                "work_id": w.id,
                "work_name": w.series,
                "series": w.series,
            })

        return {
            "target_work_id": work_id,
            "related_work_ids": related_ids,
            "count": len(result),
            "songs": result
        }
