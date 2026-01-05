from fastapi import APIRouter, HTTPException
from sqlmodel import Session, select, func
from db import engine

from models.song import Song
from models.producer import Producer
from models.work import Work
from models.singer import Singer
from models.song_singer import SongSinger
from models.tag import Tag
from models.song_tag import SongTag
from models.work_tag import WorkTag
from models.event_song import EventSong
from models.event import Event

router = APIRouter(prefix="/songs", tags=["Songs"])


# ============================================
# 🔍 搜尋歌曲
# ============================================
@router.get("/search")
def search_songs(keyword: str = ""):
    with Session(engine) as session:
        kw = f"%{keyword}%"

        stmt = (
            select(Song, Producer, Work)
            .join(Producer, Producer.id == Song.producer_id)
            .join(Work, Work.id == Song.work_id)
            .where(Song.is_deleted == False)
            .where(
                Song.title.ilike(kw)
                | Producer.name.ilike(kw)
                | Work.series.ilike(kw)
            )
            .limit(200)
        )

        rows = session.exec(stmt).all()

        return [
            {
                "id": s.id,
                "title": s.title,
                "producer": p.name,
                "year": s.year,
                "duration_sec": s.duration_sec,
                "series": w.series,
                "full_work_name": s.full_work_name,
                "usage_count": s.usage_count,
                "last_used": s.last_used_at,
            }
            for s, p, w in rows
        ]


# ============================================
# 📄 歌曲列表
# ============================================
@router.get("/all-table")
def get_all_songs_table():
    with Session(engine) as session:

        stmt = (
            select(Song, Work, Producer)
            .join(Work, Work.id == Song.work_id)
            .join(Producer, Producer.id == Song.producer_id)
            .where(Song.is_deleted == False)
        )

        rows = session.exec(stmt).all()

        result = []
        for s, w, p in rows:
            result.append({
                "id": s.id,
                "title": s.title,
                "year": s.year,
                "full_work_name": s.full_work_name,
                "producer": p.name,
                "school": p.school,
                "duration_sec": s.duration_sec,
                "series": w.series,
                "usage_count": s.usage_count,
                "last_used": s.last_used_at,
                "note": s.note,
                "link": s.link,
            })

        return result


# ============================================
# 📄 分頁歌曲列表
# ============================================
@router.get("/all-table-paged")
def get_all_songs_paged(limit: int = 50, offset: int = 0):
    with Session(engine) as session:

        base = (
            select(Song, Work, Producer)
            .join(Work, Work.id == Song.work_id)
            .join(Producer, Producer.id == Song.producer_id)
            .where(Song.is_deleted == False)
        )

        total = len(session.exec(base).all())
        rows = session.exec(base.offset(offset).limit(limit)).all()

        result = []
        for s, w, p in rows:
            result.append({
                "id": s.id,
                "title": s.title,
                "full_work_name": s.full_work_name,
                "producer": p.name,
                "school": p.school,
                "duration_sec": s.duration_sec,
                "usage_count": s.usage_count,
                "last_used": s.last_used_at,
            })

        return {
            "total": total,
            "limit": limit,
            "offset": offset,
            "data": result,
        }


# ============================================
# 📘 取得單一歌曲詳細資訊（使用快取）
# ============================================
@router.get("/{song_id}")
def get_song_detail(song_id: int):
    with Session(engine) as session:

        stmt = (
            select(Song, Producer, Work)
            .join(Producer, Producer.id == Song.producer_id)
            .join(Work, Work.id == Song.work_id)
            .where(Song.id == song_id)
        )

        row = session.exec(stmt).first()

        if not row:
            raise HTTPException(status_code=404, detail="Song not found")

        s, p, w = row

        # --------------------------------------
        # 使用快取欄位
        # --------------------------------------
        last_used = s.last_used_at
        first_used = s.first_used_at
        usage_count = s.usage_count

        # -----------------------------
        # 歌手
        # -----------------------------
        singer_rows = session.exec(
            select(Singer)
            .join(SongSinger, SongSinger.singer_id == Singer.id)
            .where(SongSinger.song_id == song_id)
        ).all()

        singers_detail = [{"id": sg.id, "name": sg.name} for sg in singer_rows]
        singer_ids = [sg.id for sg in singer_rows]

        # -----------------------------
        # 歌曲標籤
        # -----------------------------
        tag_rows = session.exec(
            select(Tag)
            .join(SongTag, SongTag.tag_id == Tag.id)
            .where(SongTag.song_id == song_id)
        ).all()

        tags_detail = [{"id": t.id, "name": t.name, "type": t.type} for t in tag_rows]
        tag_ids = [t.id for t in tag_rows]

        # -----------------------------
        # 作品標籤
        # -----------------------------
        work_tag_rows = session.exec(
            select(Tag)
            .join(WorkTag, WorkTag.tag_id == Tag.id)
            .where(WorkTag.work_id == w.id)
        ).all()

        work_tags_detail = [
            {"id": t.id, "name": t.name, "type": t.type}
            for t in work_tag_rows
        ]

        # -----------------------------
        # 合併所有標籤
        # -----------------------------
        all_tag_map = {}

        for t in work_tag_rows:
            all_tag_map[int(t.id)] = {"id": int(t.id), "name": t.name, "type": t.type}

        for t in tag_rows:
            all_tag_map[int(t.id)] = {"id": int(t.id), "name": t.name, "type": t.type}

        all_tags = list(all_tag_map.values())

        # -----------------------------
        # 回傳
        # -----------------------------
        return {
            "id": s.id,
            "title": s.title,
            "duration_sec": s.duration_sec,
            "producer": p.name,
            "producer_id": p.id,
            "full_work_name": s.full_work_name,
            "work_id": w.id,
            "work_name": w.series,
            "series": w.series,
            "note": s.note,
            "link": s.link,
            "year": s.year,

            # 回傳快取
            "last_used": last_used,
            "first_used": first_used,
            "usage_count": usage_count,

            "singers": singer_ids,
            "singers_detail": singers_detail,
            "tags": tag_ids,
            "tags_detail": tags_detail,
            "work_tags": work_tags_detail,
            "all_tags": all_tags,
        }

# ============================================
# ✏️ 更新歌曲資料（note, link, singers, tags）
# ============================================
@router.put("/{song_id}")
def update_song(song_id: int, data: dict):
    with Session(engine) as session:

        song = session.get(Song, song_id)
        if not song:
            raise HTTPException(status_code=404, detail="Song not found")

        # -----------------------------
        # 更新單欄位
        # -----------------------------
        song.year = data.get("year", song.year)
        song.note = data.get("note", song.note)
        song.link = data.get("link", song.link)

        # -----------------------------
        # 更新歌手 (SongSinger)
        # -----------------------------
        session.exec(
            select(SongSinger).where(SongSinger.song_id == song_id)
        ).all()

        session.query(SongSinger).filter(SongSinger.song_id == song_id).delete()

        for sid in data.get("singers", []):
            session.add(SongSinger(song_id=song_id, singer_id=sid))

        # -----------------------------
        # 更新歌曲標籤 (SongTag)
        # -----------------------------
        session.query(SongTag).filter(SongTag.song_id == song_id).delete()

        for tid in data.get("tags", []):
            session.add(SongTag(song_id=song_id, tag_id=tid))

        session.commit()
        session.refresh(song)

        return {"status": "ok", "message": "Song updated successfully"}
