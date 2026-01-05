import re
import unicodedata

ROMAN_NUM = {"I","II","III","IV","V","VI","VII","VIII","IX","X"}
KANJI_NUM = "一二三四五六七八九十百千"

def normalize_text(s: str) -> str:
    if not s:
        return ""

    s = unicodedata.normalize("NFKC", s).replace("\n", " ").strip()

    # 統一異體單引號
    for q in ["’", "‘", "＇"]:
        s = s.replace(q, "'")

    # 統一波浪號
    for wave in ["〜", "～", "﹏", "〰", "⁓"]:
        s = s.replace(wave, "~")

    # 清除尾部異常符號
    s = re.sub(r"[\.・'’:]+$", "", s)

    return s


SUFFIX_DICT = {
    "season": [
        r"[Ss]eason",
        r"[Ss]eason\s*\d+",
        r"[Ss]eason\s*[0-9]+",
        r"[0-9]+nd\s*Season",
        r"[0-9]+rd\s*Season",
        r"[0-9]+th\s*Season",
    ],
    "ordinal": [
        r"[0-9]+(st|nd|rd|th)",
    ],
    "numeric": [
        r"[0-9]+\s*期",
        r"[0-9]",
    ],
    "kanji_season": [
        r"第\s*\d+\s*期",
        r"第\s*[" + KANJI_NUM + r"]+\s*期",
        r"第\s*[" + KANJI_NUM + r"]+\s*幕",
    ],
    "series_seasons": [
        r"第\s*[" + KANJI_NUM + r"]+\s*シリーズ",
        r"第\s*[" + KANJI_NUM + r"]+\s*シーズン",
        r"第\s*\d+\s*シリーズ",
        r"第\s*\d+\s*シーズン",
    ],
    "movie": [
        r"映画",
        r"劇場版",
        r"Movie",
        r"Film",
    ],
    "final": [
        r"完結編",
        r"最終章",
        r"Final",
    ],
    "special": [
        r"~.*~",       # ~副標~
        r"-.*-",       # -副標-
    ],
}

SUFFIX_KEYWORDS = [p for group in SUFFIX_DICT.values() for p in group]


def is_suffix(text: str) -> bool:
    t = text.strip()

    # ① 英語序號
    if re.fullmatch(r"[0-9]+(st|nd|rd|th)", t, flags=re.IGNORECASE):
        return True

    # ② 單位數字
    if re.fullmatch(r"[0-9]", t):
        return True

    # ③ 羅馬數字（III / IV / V）
    if t.upper() in ROMAN_NUM:
        return True

    # ④ arc 名（懐玉・玉折 等，不超過 5 字）
    if "・" in t and len(t) <= 5:
        return True

    # ⑤ 編 / 篇 / 章
    if t.endswith(("編", "篇", "章")):
        return True

    # ⑥ 特殊副標: -xxx- / ~xxx~
    if (t.startswith("-") and t.endswith("-") and len(t) > 2) or \
       (t.startswith("~") and t.endswith("~") and len(t) > 2):
        return True

    # ⑦ 正規式 suffix
    for kw in SUFFIX_KEYWORDS:
        if re.fullmatch(kw, t, flags=re.IGNORECASE):
            return True

    return False

def attached_number_or_roman(last: str) -> str | None:
    """
    若最後一個字元是單位數字或羅馬數字（且前一字元符合規則）→ 回傳清掉後的字串
    否則回傳 None
    """

    if len(last) < 2:
        return None  # 不處理長度太短的

    prev = last[-2]
    end = last[-1]

    # ① 附著單位數字
    if end.isdigit():
        if not prev.isdigit():
            return last[:-1]
        return None

    # ② 附著羅馬數字（最後一位是 I V X 之一）
    if end.upper() in {"I", "V", "X"}:
        # 前一字元是英文（A-Z）→ 不洗
        if prev.isalpha() and prev.upper() in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            return None
        
        # 否則視為附著羅馬數字 → 移除最後一個字元
        return last[:-1]

    return None


def extract_series(full_name: str) -> str:
    n = normalize_text(full_name)

    # 洗前綴
    n = re.sub(r"^(劇場版|映画|Movie|Film)\s*", "", n, flags=re.IGNORECASE)

    words = n.split(" ")

    while len(words) > 1:
        last = words[-1]

        # (A) 已知 suffix → 移除
        if is_suffix(last):
            words = words[:-1]
            continue

        # (B) 附著續篇編號 → 檢查最後字元 + 前一字元
        cleaned = attached_number_or_roman(last)
        if cleaned is not None:
            words[-1] = cleaned 
            break  # 只洗一次，避免誤拆

        break  # 非 suffix，非附著數字 → 結束

    return " ".join(words).strip()

