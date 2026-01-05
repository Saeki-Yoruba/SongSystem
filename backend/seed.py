from sqlmodel import Session
from db import engine

from models.event import Event
from models.event_song import EventSong
from models.song import Song
from models.singer import Singer
from models.producer import Producer
from models.work import Work
from models.tag import Tag


# ===============================
# 基本資料
# ===============================

SEMESTER_EVENTS = [
    ("其他活動", "2017-01-01"),
    ("26屆上學期歌謠祭", "2017-12-09"),
    ("26屆下學期歌謠祭", "2018-05-12"),
    ("27屆上學期歌謠祭", "2018-12-08"),
    ("27屆下學期歌謠祭", "2019-05-04"),
    ("28屆上學期歌謠祭", "2019-11-30"),
    ("28屆下學期歌謠祭", "2020-05-15"),
    ("29屆上學期歌謠祭", "2020-12-05"),
    ("30屆上學期歌謠祭", "2021-12-11"),
    ("30屆下學期歌謠祭", "2022-05-14"),
    ("31屆上學期歌謠祭", "2022-12-17"),
    ("31屆下學期歌謠祭", "2023-05-20"),
    ("32屆上學期歌謠祭", "2023-12-09"),
    ("32屆下學期歌謠祭", "2024-06-02"),
    ("33屆上學期歌謠祭", "2024-12-07"),
    ("33屆下學期歌謠祭", "2025-05-24"),
]

SINGERS = [
    "Aimer", "EGOIST", "LiSA", "ReoNa", "藍井エイル", "ClariS",
    "Eve", "米津玄師", "ヨルシカ", "Mrs. GREEN APPLE",
    "SEKAI NO OWARI", "RADWIMPS", "Official髭男dism",
    "BUMP OF CHICKEN", "KANA-BOON", "King Gnu",
    "TK from 凛として時雨", "女王蜂", "美波", "ASCA",
    "T.M.Revolution", "水樹奈々", "yama", "MAN WITH A MISSION",
    "Kalafina", "fripSide", "May'n", "sumika", "ALI",
    "UNISON SQUARE GARDEN", "FLOW", "オーイシマサヨシ",
    "YOASOBI", "PENGUIN RESEARCH", "星野源", "VOCALOID"
]

# 歌曲分類 Tag（song type）
SONG_TAGS = [
    ("J-pop", "song", 2),
    ("惡搞向", "song", 2),
    ("經典", "song", 2),
    ("壯闊", "song", 1),
    ("電子音樂", "song", 1),
    ("午餐", "song", 0),
    ("搖滾", "song", 0),
    ("輕快", "song", 0),
    ("交響樂", "song", -1),
    ("可愛", "song", -1),
    ("抒情", "song", -2),
    ("悲傷", "song", -2),
]

# 作品分類 Tag（work type）
WORK_TAGS = [
    ("動作", "work", 2),
    ("校園", "work", 2),
    ("王道", "work", 2),
    ("異世界", "work", 2),
    ("喜劇", "work", 2),
    ("運動", "work", 1),
    ("青春", "work", 1),
    ("機甲", "work", 1),
    ("日常", "work", 1),
    ("冒險", "work", 1),
    ("奇幻", "work", 1),
    ("偶像", "work", 1),
    ("網路媒體", "work", 1),
    ("超能力", "work", 1),
    ("戀愛", "work", 0),
    ("後宮", "work", 0),
    ("特攝", "work", 0),
    ("美食", "work", 0),
    ("音樂", "work", 0),
    ("樂團", "work", -1),
    ("懸疑", "work", -1),
    ("黑暗", "work", -1),
    ("百合", "work", -1),
    ("遊戲改編", "work", -1),
    ("瑟瑟", "work", -1),
    ("歷史", "work", -2),
    ("催淚", "work", -2),
    ("孱弱", "work", -2),
    ("甲甲", "work", -2),
    ("女性向", "work", -2),
]


# ===============================
# 主要執行流程
# ===============================

def seed_events(session: Session):
    for name, date in SEMESTER_EVENTS:
        exists = session.query(Event).filter(Event.name == name).first()
        if not exists:
            session.add(Event(name=name, event_date=date))


def seed_singers(session: Session):
    for name in SINGERS:
        exists = session.query(Singer).filter(Singer.name == name).first()
        if not exists:
            session.add(Singer(name=name, name_normalized=name.lower()))


def seed_tags(session: Session):
    # Song Tags
    for name, t, energy in SONG_TAGS:
        exists = session.query(Tag).filter(Tag.name == name).first()
        if not exists:
            session.add(Tag(name=name, type=t, energy=energy))

    # Work Tags
    for name, t, energy in WORK_TAGS:
        exists = session.query(Tag).filter(Tag.name == name).first()
        if not exists:
            session.add(Tag(name=name, type=t, energy=energy))


def main():
    with Session(engine) as session:
        seed_events(session)
        seed_singers(session)
        seed_tags(session)

        session.commit()
        print("🎉 seed 完成！已建立 Events / Singers / Tags")


if __name__ == "__main__":
    main()
