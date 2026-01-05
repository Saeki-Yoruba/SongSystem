# services/recommend/scorer.py

from sqlmodel import Session, select
from models.event import Event
from models.event_song import EventSong
from .utils import get_segment


# ----------------------------
# tag_bonus：先計算、最多 +10、不乘 weight
# ----------------------------
def calc_tag_bonus(song, segment_cfg):
    if "tag_bonus" not in segment_cfg:
        return 0

    bonus_tags = segment_cfg["tag_bonus"]
    bonus_score = 0
    per_match_bonus = 10  # 每個符合的 tag bonus 分數

    for t in song.tags:
        if t.name in bonus_tags:
            bonus_score += per_match_bonus

    return min(bonus_score, 10)  # 全部封頂為 +10


# ----------------------------
# TAG 能量（依 tag 與 energy_target 差距計算）
# ----------------------------
def calc_tag_energy(song, segment_cfg):
    if not hasattr(song, "tags") or not song.tags:
        return 0
    
    target = segment_cfg["energy_target"]
    total_score = 0

    for t in song.tags:
        diff = abs(t.energy - target)

        per_tag_score = 4 - diff * 2  # 越近越高
        per_tag_score = max(-1, per_tag_score)

        total_score += per_tag_score

    return total_score


# ----------------------------
# Scene 能量（允許 None → 0.5「中性」）
# ----------------------------
def calc_scene_energy(song, scene_target):
    if scene_target is None:
        return 0.5

    if not hasattr(song, "tags") or not song.tags:
        return 0.5
    
    total_score = 0

    for t in song.tags:
        diff = abs(t.energy - scene_target)
        per_tag_score = 4 - diff * 2
        per_tag_score = max(-1, per_tag_score)
        total_score += per_tag_score

    return total_score


# ----------------------------
# 歷史加權：同場、同段落 bonus
# ----------------------------
def calc_historical_bonus(session: Session, song_id: int, round_index: int, target_segment: str, cfg):
    bonus = 0

    rows = session.exec(
        select(EventSong, Event)
        .join(Event, Event.id == EventSong.event_id)
        .where(EventSong.song_id == song_id)
    ).all()

    for ev_song, ev in rows:
        if ev_song.stage_index == round_index:
            bonus += cfg["same_round"]

        seg = get_segment(ev_song.track_index)
        if seg == target_segment:
            bonus += cfg["same_segment"]

    return bonus


# ======================================================
# Final Score 佔比調整計算（Normalization → per-segment weights → 0~100）
# ======================================================
def calculate_final_score(
    raw_scores: dict, 
    segment_weights: dict, 
    module_cap: dict
):
    # 1. Normalize per-module weights（每段落佔比總和 = 1）
    sum_w = sum(segment_weights.values())
    external_w = {k: v / sum_w for k, v in segment_weights.items()}

    # 2. module normalize function
    def normalize(value, mi, ma):
        if ma == mi:
            return 0
        return (value - mi) / (ma - mi)

    # 3. Normalize score 0~1
    norm = {
        "frequency": normalize(
            raw_scores["frequency"],
            module_cap["frequency"]["min"], module_cap["frequency"]["max"]
        ),
        "interval": normalize(
            raw_scores["interval"],
            module_cap["interval"]["min"], module_cap["interval"]["max"]
        ),
        "producer": normalize(
            raw_scores["producer"],
            module_cap["producer"]["min"], module_cap["producer"]["max"]
        ),
        "tag_energy": normalize(
            raw_scores["tag_energy"],
            module_cap["tag_energy"]["min"], module_cap["tag_energy"]["max"]
        ),
        "scene_energy": normalize(
            raw_scores["scene_energy"],
            module_cap["scene_energy"]["min"], module_cap["scene_energy"]["max"]
        ),
        "historical": normalize(
            raw_scores["historical"],
            module_cap["historical"]["min"], module_cap["historical"]["max"]
        ),
    }

    # 4. weighted sum (0~1)
    final_norm = sum(norm[k] * external_w[k] for k in norm.keys())

    # 5. 轉到 0~100
    return final_norm * 100
