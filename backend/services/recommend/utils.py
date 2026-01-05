# services/recommend/utils.py
from datetime import datetime, date

def parse_event_date(raw: str):
    """安全解析 '2023-11-28' 字串"""
    if not raw:
        return None
    try:
        return datetime.strptime(raw, "%Y-%m-%d").date()
    except:
        return None

def get_segment(trace_index: int):
    """依照 trace_index 取得前 / 中 / 後段"""
    if trace_index == 0:
        return "mid"
    if 1 <= trace_index <= 6:
        return "front"
    elif 7 <= trace_index <= 20:
        return "mid"
    else:
        return "end"

def get_year_range(year_group):
    """
    year_group = None → 不指定年代 → 回傳全區間
    <=2005 → 舊歌區間 (0~2005)
    2006+ → 五年一組區間
    """

    # ⭐ 不指定年代 → 不做任何過濾
    if year_group is None:
        return (0, 9999)

    year_group = int(year_group)

    if year_group <= 2005:
        return (0, 2005)

    # 2006 之後的五年對齊
    base = 2006
    diff = year_group - base
    group_offset = (diff // 5) * 5

    start = base + group_offset
    end = start + 4
    return (start, end)


