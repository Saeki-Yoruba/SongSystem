from fastapi import APIRouter
from sqlmodel import Session, select
from db import engine
from models.singer import Singer

router = APIRouter(prefix="/singers", tags=["Singers"])


# 取得所有歌手（給前端多選）
@router.get("/")
def get_all_singers():
    with Session(engine) as session:
        stmt = select(Singer).order_by(Singer.name)
        rows = session.exec(stmt).all()

        return [
            {
                "id": s.id,
                "name": s.name,
            }
            for s in rows
        ]
