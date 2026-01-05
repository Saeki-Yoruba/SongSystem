# services/recommend/filters.py
from sqlmodel import Session, select, func
from datetime import date
from models.event_song import EventSong
from models.event import Event
from .utils import parse_event_date

def get_last_event_used_songs(session: Session):
    """取得上一場活動的歌曲 id（可能為空）"""
    last_event = session.exec(
        select(Event).order_by(Event.event_date.desc())
    ).first()

    if not last_event:
        return []

    return session.exec(
        select(EventSong.song_id)
            .where(EventSong.event_id == last_event.id)
    ).all()

def get_usage_info(session: Session, song_id: int):
    """使用次數與間隔場次"""
    usage_count = session.exec(
        select(func.count()).select_from(EventSong)
            .where(EventSong.song_id == song_id)
    ).one()

    raw_date = session.exec(
        select(func.max(Event.event_date))
            .join(EventSong, Event.id == EventSong.event_id)
            .where(EventSong.song_id == song_id)
    ).first()

    last_used = parse_event_date(raw_date)

    if last_used:
        diff = (date.today() - last_used).days // 180  # 半年 = 1 場
    else:
        diff = 999

    return usage_count, diff
