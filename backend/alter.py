# 更新使用快取
from sqlmodel import Session, select
from db import engine
from models.song import Song
from models.event_song import EventSong
from models.event import Event

with Session(engine) as session:

    songs = session.exec(select(Song)).all()

    for song in songs:
        usage_records = session.exec(
            select(EventSong, Event)
            .join(Event, EventSong.event_id == Event.id)
            .where(EventSong.song_id == song.id)
        ).all()

        if not usage_records:
            song.usage_count = 0
            song.first_used_at = None
            song.last_used_at = None

        else:
            song.usage_count = len(usage_records)

            dates = [ev.event_date for _, ev in usage_records]
            song.first_used_at = min(dates)
            song.last_used_at = max(dates)

        session.add(song)

    session.commit()

print("Cache fields updated!")
