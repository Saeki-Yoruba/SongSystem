from fastapi import APIRouter
from sqlmodel import Session, select, delete
from db import engine
from models.work import Work
from models.tag import Tag
from models.work_tag import WorkTag
from models.song import Song
from models.song_tag import SongTag

router = APIRouter(prefix="/works", tags=["Works"])


# -------------------------------------------------------
# 取得所有作品（含 tag_count）
# -------------------------------------------------------
@router.get("/all")
def get_all_works():
    with Session(engine) as session:
        stmt = select(Work)
        works = session.exec(stmt).all()

        result = []
        for w in works:
            tags = w.tags or []
            tag_count = len(w.tags) if w.tags else 0
            tag_names = [t.name for t in tags]

            result.append({
                "id": w.id,
                "series": w.series,
                "tag_count": tag_count,
                "tag_names": tag_names
            })

        # 前端要依 tag_count 少→多排序
        result.sort(key=lambda x: (x["tag_count"], x["series"]))

        return result


# -------------------------------------------------------
# 單一作品詳細（含 tags_detail）
# -------------------------------------------------------
@router.get("/{work_id}")
def get_work_detail(work_id: int):
    with Session(engine) as session:
        work = session.get(Work, work_id)
        if not work:
            return {"error": "Work not found"}

        tags_detail = [
            {"id": t.id, "name": t.name, "energy": t.energy}
            for t in work.tags
        ]

        return {
            "id": work.id,
            "series": work.series,
            "tags": [t.id for t in work.tags],
            "tags_detail": tags_detail,
        }


# -------------------------------------------------------
# 取得作品的所有 tags
# -------------------------------------------------------
@router.get("/{work_id}/tags")
def get_work_tags(work_id: int):
    with Session(engine) as session:
        work = session.get(Work, work_id)

        if not work:
            return {"error": "Work not found"}

        return [{"id": t.id, "name": t.name, "energy": t.energy} for t in work.tags]


# -------------------------------------------------------
# 更新作品 tags（全更新）
# tag_ids: list[int]
# -------------------------------------------------------
@router.patch("/{work_id}/tags/apply")
def update_and_apply_work_tags(work_id: int, payload: dict):
    with Session(engine) as session:
        tag_ids = payload.get("tag_ids", [])

        work = session.get(Work, work_id)
        if not work:
            return {"error": "Work not found"}

        # -------------------------------
        # Step 1：更新 WorkTag（全替換）
        # -------------------------------
        session.exec(delete(WorkTag).where(WorkTag.work_id == work_id))
        session.commit()

        for tid in tag_ids:
            session.add(WorkTag(work_id=work_id, tag_id=tid))
        session.commit()

        # -------------------------------
        # Step 2：同步到 SongTag
        # -------------------------------
        stmt = select(Song).where(Song.work_id == work_id)
        songs = session.exec(stmt).all()

        applied = 0

        for song in songs:
            for tid in tag_ids:
                exists = session.exec(
                    select(SongTag).where(
                        SongTag.song_id == song.id,
                        SongTag.tag_id == tid
                    )
                ).first()

                if not exists:
                    session.add(SongTag(song_id=song.id, tag_id=tid))
                    applied += 1

        session.commit()

        return {
            "status": "success",
            "work_id": work_id,
            "tags": tag_ids,
            "songs_updated": applied
        }

