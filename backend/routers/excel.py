import pandas as pd
from fastapi import APIRouter, UploadFile, File, HTTPException
from sqlmodel import Session, select

from db import engine
from models.song import Song
from models.event import Event
from models.event_song import EventSong
from models.producer import Producer
from models.work import Work

from utils.series_cleaner import extract_series
from utils.duration_parser import parse_duration_to_sec
from utils.text_normalizer import normalize_compare_text  # 用於比對

router = APIRouter(prefix="/excel", tags=["Excel Upload"])


REQUIRED_COLS = [
    "title",
    "full_work_name",
    "duration_sec",
    "producer_name",
    "producer_school",
    "stage_index",
    "track_index",
]


@router.post("/upload")
async def upload_excel(event_id: int, file: UploadFile = File(...)):

    # 讀取 Excel
    try:
        df = pd.read_excel(file.file)
    except Exception:
        raise HTTPException(status_code=400, detail="無法解析檔案，請確認格式為 .xlsx")

    # 欄位檢查
    for col in REQUIRED_COLS:
        if col not in df.columns:
            raise HTTPException(status_code=400, detail=f"缺少欄位：{col}")

    results = []
    success = 0
    failed = 0

    with Session(engine) as session:

        # 檢查 event
        event = session.get(Event, event_id)
        if not event:
            raise HTTPException(status_code=404, detail="event_id 不存在")

        # -----------------------------------------------------------
        # 逐列處理 Excel
        # -----------------------------------------------------------
        for idx, row in df.iterrows():
            row_num = idx + 2  # Excel 列號顯示用

            try:
                # 1️⃣ 讀取欄位（只做 trim）
                title_raw = str(row["title"]).strip()
                work_raw = str(row["full_work_name"]).strip()
                producer_name_raw = str(row["producer_name"]).strip()
                producer_school_raw = str(row["producer_school"]).strip()

                stage_index = (
                    int(row["stage_index"]) 
                    if not pd.isna(row["stage_index"]) else 0
                )
                track_index = (
                    int(row["track_index"]) 
                    if not pd.isna(row["track_index"]) else 0
                )
                
                # 時間格式統一轉秒
                duration_sec = parse_duration_to_sec(row["duration_sec"])
                if duration_sec <= 0:
                    raise ValueError("duration_sec 必須是正整數")

                # 2️⃣ normalized 字串（比對用）
                title_norm = normalize_compare_text(title_raw)
                work_norm = normalize_compare_text(work_raw)

                # 3️⃣ Producer 找或建（不做 normalize）
                stmt_prod = select(Producer).where(
                    Producer.name == producer_name_raw,
                    Producer.school == producer_school_raw
                )
                producer = session.exec(stmt_prod).first()

                if not producer:
                    producer = Producer(
                        name=producer_name_raw,
                        school=producer_school_raw,
                        weight=1
                    )
                    session.add(producer)
                    session.commit()
                    session.refresh(producer)

                # 4️⃣ Work（用 series_cleaner 處理）
                series = extract_series(work_raw)

                stmt_work = select(Work).where(Work.series == series)
                work = session.exec(stmt_work).first()

                if not work:
                    work = Work(
                        series=series,
                        series_weight=1
                    )
                    session.add(work)
                    session.commit()
                    session.refresh(work)

                # 5️⃣ Song 找或建（根據 normalized）
                stmt_song = select(Song).where(
                    Song.title_normalized == title_norm,
                    Song.full_work_normalized == work_norm,
                    Song.producer_id == producer.id
                )

                song = session.exec(stmt_song).first()

                # 找不到 → 創建（原始文字不動）
                if not song:
                    song = Song(
                        title=title_raw,
                        full_work_name=work_raw,

                        # 比對用
                        title_normalized=title_norm,
                        full_work_normalized=work_norm,

                        duration_sec=duration_sec,
                        producer_id=producer.id,
                        work_id=work.id,
                        is_deleted=False
                    )
                    session.add(song)
                    session.commit()
                    session.refresh(song)

                # 6️⃣ EventSong（避免重複插入）
                stmt_es = select(EventSong).where(
                    EventSong.event_id == event_id,
                    EventSong.song_id == song.id
                )
                exists = session.exec(stmt_es).first()

                if not exists:
                    es = EventSong(
                        event_id=event_id,
                        song_id=song.id,
                        stage_index=stage_index,
                        track_index=track_index,
                    )
                    session.add(es)

                session.commit()
                success += 1

            except Exception as e:
                failed += 1
                results.append({
                    "row": row_num,
                    "title": row.get("title", ""),
                    "error": str(e)
                })

    return {
        "event_id": event_id,
        "total_rows": len(df),
        "success": success,
        "failed": failed,
        "details": results
    }
