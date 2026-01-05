from fastapi import APIRouter
from sqlmodel import Session, select, func
from db import engine
from models.work import Work
from models.work_tag import WorkTag

router = APIRouter(prefix="/works", tags=["Works"])


@router.get("/all")
def get_all_works():
    with Session(engine) as session:

        stmt = (
            select(
                Work,
                func.count(WorkTag.tag_id).label("tag_count")
            )
            .join(WorkTag, WorkTag.work_id == Work.id, isouter=True)
            .group_by(Work.id)
            .order_by(func.count(WorkTag.tag_id), Work.series)
        )

        rows = session.exec(stmt).all()

        return [
            {
                "id": w.id,
                "series": w.series,
                "tag_count": tag_count
            }
            for w, tag_count in rows
        ]
