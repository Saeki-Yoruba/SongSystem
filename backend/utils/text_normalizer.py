# utils/text_normalizer.py
import unicodedata
import re

def normalize_compare_text(text: str) -> str:
    """
    用於歌曲比對的正規化：
    - Unicode NFKC（全形變半形）
    - 移除換行、Tab
    - 多空白轉單空白
    - 全部轉小寫
    - 移除尾部符號
    """
    if not text:
        return ""

    s = unicodedata.normalize("NFKC", text)
    s = s.replace("\r", " ").replace("\n", " ").replace("\t", " ")

    # 多空白 → 單空白
    s = re.sub(r"\s+", " ", s).strip()

    # 全部變小寫（大小寫視為同曲）
    s = s.lower()

    # 尾部多餘符號
    s = re.sub(r"[!！?？.\-‐–—]+$", "", s)

    return s
