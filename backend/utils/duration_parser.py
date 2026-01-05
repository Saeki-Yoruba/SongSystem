# utils/duration_parser.py
from datetime import datetime, time

def parse_duration_to_sec(value):
    """
    統一轉成「秒數」。
    支援格式：
    - 3:39 → mm:ss
    - 03:39 → mm:ss
    - 0:03:39 (Excel) → 視為 mm:ss
    - 3:39:00 (Excel) → 視為 mm:ss
    - 190sec / 190 → 秒數
    - Excel 浮點數 → 轉成秒
    """

    if value is None:
        return None

    s = str(value).strip()

    # Excel 小數（天數）
    # 例如 0.12345 → 小數代表一天的一部分
    try:
        if s.replace(".", "", 1).isdigit() and "." in s:
            seconds = int(float(s) * 24 * 3600)
            return seconds
    except:
        pass

    # 有冒號
    if ":" in s:
        parts = s.split(":")

        # ⭐ Case 1: hh:mm:ss（Excel 常見自動格式）
        if len(parts) == 3:
            h = int(parts[0])
            m = int(parts[1])
            sec = int(parts[2])

            # 🎵 關鍵：如果秒 = 0，視為 mm:ss
            if sec == 0 and h >= 0:
                # 例：3:39:00 → 3 分 39 秒
                # 例：0:03:39 → mm:ss
                return h * 60 + m

            # ⭐ Case 1.2：秒數不是 0 → 依照標準 hh:mm:ss
            return h * 3600 + m * 60 + sec

        # ⭐ Case 2: mm:ss
        if len(parts) == 2:
            m = int(parts[0])
            sec = int(parts[1])
            return m * 60 + sec

    # ★ Case 3: 純秒數（190 或 "190sec"）
    if s.replace("sec", "").isdigit():
        return int(s.replace("sec", ""))

    # 其他格式無法解析 → 回傳 0
    return 0
