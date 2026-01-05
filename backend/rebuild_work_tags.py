# rebuild_work_tags.py
import sys, os
from sqlmodel import Session, select
from db import engine

# 🔥 載入所有 models，避免 relationship 初始化錯誤
from models import (
    tag, song, song_tag, work, work_tag, event,
    event_song, song_singer, singer, producer
)

from models.song import Song
from models.song_tag import SongTag
from models.work import Work
from models.work_tag import WorkTag


def rebuild_tags():
    with Session(engine) as session:

        # STEP 1：刪除全部歌曲標籤連結
        print("🧹 清除所有 SongTag 連結...")
        deleted = session.exec(select(SongTag)).all()
        for link in deleted:
            session.delete(link)
        session.commit()
        print(f"✔ 已清除 {len(deleted)} 筆 SongTag 資料\n")

        # STEP 2：重新依 Work.tags 綁定
        print("🔧 重建歌曲 work_tag 中...")
        songs = session.exec(select(Song)).all()
        added_count = 0

        for song in songs:
            if not song.work_id:
                continue

            work = session.get(Work, song.work_id)
            work_tag_ids = {t.id for t in work.tags}

            for tag_id in work_tag_ids:
                session.add(SongTag(song_id=song.id, tag_id=tag_id))
                added_count += 1

        session.commit()

        print(f"🎉 重建完成！新增 {added_count} 筆 work_tag。")
        print("📌 歌曲自己的 song_tag 可自行補回。")


if __name__ == "__main__":
    rebuild_tags()