import json
import unicodedata
from collections import defaultdict
from sqlmodel import Session
from db import engine

# 🔥 必須載入所有有關聯的 model，不然 SQLAlchemy mapper 會報錯
from models.song import Song
from models.event import Event
from models.event_song import EventSong
from models.singer import Singer
from models.producer import Producer
from models.work import Work
from models.tag import Tag

# ===============================
# Normalize for matching only
# ===============================

def normalize_for_match(s: str) -> str:
    if not s:
        return ""

    # 全形 → 半形
    s = unicodedata.normalize("NFKC", s)

    # 移除所有空白（中間也去掉，避免 lazy / la zy）
    s = "".join(s.split())

    # 統一單引號 & 雙引號
    quote_map = {
        "’": "'", "‘": "'", "＇": "'", "´": "'",
        "“": '"', "”": '"', "＂": '"',
    }
    for k, v in quote_map.items():
        s = s.replace(k, v)

    # 其他常見異體字處理
    s = s.replace("〜", "~")
    s = s.replace("—", "-")
    s = s.replace("–", "-")

    return s


# ===============================
# Load year-song data
# ===============================

def load_year_song_data(path="songs.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ===============================
# Build normalized mapping
# ===============================

def build_song_year_map(data):
    # key: normalized song name → (original_name, year)
    song_to_year = {}
    duplicates = defaultdict(list)

    for block in data:
        year = block["year"]
        for title in block["songs"]:
            norm = normalize_for_match(title)

            if norm in song_to_year:
                # 重複歌名
                duplicates[norm].append(song_to_year[norm][1])
                duplicates[norm].append(year)

                # 更新為較晚年份
                if year > song_to_year[norm][1]:
                    song_to_year[norm] = (title, year)
            else:
                song_to_year[norm] = (title, year)

    return song_to_year, duplicates


# ===============================
# Patch DB
# ===============================

def patch_song_years(session: Session, song_year_map):
    all_songs = session.query(Song).all()

    not_found = []
    patched = []

    for song in all_songs:
        norm = normalize_for_match(song.title)

        if norm not in song_year_map:
            not_found.append(song.title)
            continue

        _, year = song_year_map[norm]
        song.year = year 
        patched.append((song.title, year))

    return patched, not_found


# ===============================
# Main
# ===============================

def main():
    print("⏳ Loading year-song data...")
    data = load_year_song_data("songs.txt")

    print("⏳ Normalizing & mapping...")
    song_year_map, duplicates = build_song_year_map(data)

    with Session(engine) as session:
        print("⏳ Updating songs.year...")
        patched, not_found = patch_song_years(session, song_year_map)
        session.commit()

    print("\n=== 重複歌名（取較後年的） ===")
    for norm, years in duplicates.items():
        print(f"{song_year_map[norm][0]} -> 出現於年份: {sorted(set(years))}")

    print("\n=== 資料庫中未找到的歌曲 ===")
    for title in not_found:
        print(title)

    print("\n=== 成功更新 year 的歌曲 ===")
    for name, y in patched:
        print(f"{name}: {y}")

    print("\n🎉 完成! 歌名未被修改，只更新 year。")


if __name__ == "__main__":
    main()
