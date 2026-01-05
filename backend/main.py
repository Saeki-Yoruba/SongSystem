from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel
from db import engine

from sqladmin import Admin, ModelView

# ============================
#   Import All Models
# ============================
from models.event import Event
from models.song import Song
from models.event_song import EventSong
from models.producer import Producer
from models.work import Work
from models.singer import Singer
from models.tag import Tag
from models.song_singer import SongSinger
from models.song_tag import SongTag
from models.work_tag import WorkTag


# ============================
#       Admin Views
# ============================
class EventAdmin(ModelView, model=Event):
    column_list = [Event.id, Event.name, Event.event_date]


class ProducerAdmin(ModelView, model=Producer):
    column_list = [Producer.id, Producer.name, Producer.school, Producer.weight]


class WorkAdmin(ModelView, model=Work):
    column_list = [Work.id, Work.series, Work.series_weight]


class SongAdmin(ModelView, model=Song):
    column_list = [
        Song.id,
        Song.title,
        Song.duration_sec,
        Song.year,
        Song.full_work_name,
        Song.work_id,
        Song.producer_id,
    ]


class EventSongAdmin(ModelView, model=EventSong):
    column_list = [
        EventSong.id,
        EventSong.event_id,
        EventSong.song_id,
        EventSong.stage_index,
        EventSong.track_index
    ]


class SingerAdmin(ModelView, model=Singer):
    column_list = [Singer.id, Singer.name, Singer.name_normalized]


class TagAdmin(ModelView, model=Tag):
    column_list = [Tag.id, Tag.name, Tag.type, Tag.energy]


# ============================
#         App Init
# ============================
app = FastAPI(title="Song DB System")

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# SQLAdmin
admin = Admin(app, engine)

# ============================
#       Import Routers
# ============================
from routers.songs import router as search_router
from routers.producers import router as producer_router
from routers.series import router as series_router
from routers.events import router as events_router
from routers.excel import router as excel_router
from routers.singers import router as singers_router
from routers.tags import router as tags_router
from routers.work_tags import router as work_tags_router
from routers.recommend import router as recommend_router

# Router 註冊
app.include_router(search_router)
app.include_router(producer_router)
app.include_router(series_router)
app.include_router(events_router)
app.include_router(excel_router)
app.include_router(singers_router)
app.include_router(tags_router)
app.include_router(work_tags_router)
app.include_router(recommend_router)

# Admin Views 註冊
admin.add_view(EventAdmin)
admin.add_view(ProducerAdmin)
admin.add_view(WorkAdmin)
admin.add_view(SongAdmin)
admin.add_view(EventSongAdmin)
admin.add_view(SingerAdmin)
admin.add_view(TagAdmin)


# ============================
#     Database Init
# ============================
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)
    print("資料表建立完成 + Admin 成功啟動")


@app.get("/")
def root():
    return {"status": "ok"}
