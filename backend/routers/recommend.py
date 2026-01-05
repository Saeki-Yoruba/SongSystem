from typing import Optional
from fastapi import APIRouter, Query
from services.recommend.recommend_service import recommend_service

router = APIRouter(prefix="/recommend", tags=["Recommend"])


@router.get("/")
def recommend_songs(
    round_index: int = Query(..., description="第幾場（1/2/3）"),
    trace_index: int = Query(..., description="第幾首（1~20+）"),
    max_sec: int = Query(9999, description="限制最大秒數"),
    year_group: Optional[int] = Query(
        None,
        description="年代分組：不指定請留白；2021→21-25, 2016→16-20, 2005以前"
    ),
    scene_target_energy: Optional[int] = Query(
        None,
        description="手動能量控制：-1=降溫、0=平穩、1或2=提升能量。不指定時不啟用。"
    ),
):
    """
    推薦歌曲（支援手動 scene 能量控制）
    """
    return recommend_service.recommend(
        round_index=round_index,
        trace_index=trace_index,
        max_sec=max_sec,
        year_group=year_group,
        scene_target_energy=scene_target_energy,
    )
