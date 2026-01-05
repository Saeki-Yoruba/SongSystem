# services/recommend/recommend_service.py

import json
from sqlmodel import Session, select
from sqlalchemy.orm import selectinload

from db import engine
from models.song import Song
from models.producer import Producer
from models.work import Work

from .utils import get_segment, get_year_range
from .filters import get_last_event_used_songs, get_usage_info
from .scorer import (
    calc_tag_bonus,
    calc_tag_energy,
    calc_historical_bonus,
    calc_scene_energy,
    calculate_final_score
)

def clamp(v, mi, ma):
    return max(mi, min(v, ma))


class RecommendService:
    def __init__(self):
        with open("config/scene_preferences.json", "r", encoding="utf-8") as f:
            self.pref = json.load(f)

    def recommend(self, round_index, trace_index, max_sec, year_group, scene_target_energy=None):

        with Session(engine) as session:

            # 上一場排除歌曲
            used_song_ids = get_last_event_used_songs(session)

            # 年代範圍
            year_min, year_max = get_year_range(year_group)

            # 載入 Song.tags / Work.tags
            rows = session.exec(
                select(Song, Producer, Work)
                .options(
                    selectinload(Song.tags),
                    selectinload(Work.tags)
                )
                .join(Producer, Producer.id == Song.producer_id)
                .join(Work, Work.id == Song.work_id)
                .where(Song.is_deleted == False)
                .where(Song.duration_sec <= max_sec)
                .where(Song.year >= year_min)
                .where(Song.year <= year_max)
            ).all()

            segment = get_segment(trace_index)
            round_cfg = self.pref["rounds"][str(round_index)][segment]
            weights = round_cfg["weights"]
            global_cfg = self.pref["global"]
            module_cap = global_cfg["module_cap"]

            results = []

            for song, prod, work in rows:

                if song.id in used_song_ids:
                    continue

                usage_count, interval = get_usage_info(session, song.id)

                # ================
                # 原始分數
                # ================
                # frequency
                if usage_count == 0:
                    freq_score = global_cfg["frequency_score"]["0"]
                elif 1 <= usage_count <= 2:
                    freq_score = global_cfg["frequency_score"]["1-2"]
                elif 3 <= usage_count <= 5:
                    freq_score = global_cfg["frequency_score"]["3-5"]
                else:
                    freq_score = global_cfg["frequency_score"]["6+"]

                # interval
                if 1 <= interval <= 2:
                    interval_score = global_cfg["interval_score"]["1-2"]
                elif 3 <= interval <= 6:
                    interval_score = global_cfg["interval_score"]["3-6"]
                elif 7 <= interval <= 10:
                    interval_score = global_cfg["interval_score"]["7-10"]
                else:
                    interval_score = global_cfg["interval_score"]["11+"]

                # producer
                producer_score = getattr(prod, "weight", 0) * 10

                # tags
                tag_energy_score = calc_tag_energy(song, round_cfg)
                tag_bonus_score = calc_tag_bonus(song, round_cfg)

                scene_energy_raw = calc_scene_energy(song, scene_target_energy)

                historical_score = calc_historical_bonus(
                    session,
                    song.id,
                    round_index,
                    segment,
                    global_cfg["historical_bonus"]
                )

                # ================
                # CAP（內部）
                # ================
                freq_final = clamp(freq_score, module_cap["frequency"]["min"], module_cap["frequency"]["max"])
                interval_final = clamp(interval_score, module_cap["interval"]["min"], module_cap["interval"]["max"])
                producer_final = clamp(producer_score, module_cap["producer"]["min"], module_cap["producer"]["max"])

                tag_total_raw = tag_bonus_score + tag_energy_score
                tag_final = clamp(tag_total_raw, module_cap["tag_energy"]["min"], module_cap["tag_energy"]["max"])

                scene_final = clamp(scene_energy_raw, module_cap["scene_energy"]["min"], module_cap["scene_energy"]["max"])

                historical_final = clamp(historical_score, module_cap["historical"]["min"], module_cap["historical"]["max"])

                # ================
                # ⭐ 呼叫抽出的 calculate_final_score()
                # ================
                raw_dict = {
                    "frequency": freq_final,
                    "interval": interval_final,
                    "producer": producer_final,
                    "tag_energy": tag_final,
                    "scene_energy": scene_final,
                    "historical": historical_final
                }

                final_score = calculate_final_score(
                    raw_scores=raw_dict,
                    segment_weights=weights,
                    module_cap=module_cap
                )

                # ================
                results.append({
                    "song_id": song.id,
                    "title": song.title,
                    "full_work_name": song.full_work_name,
                    "producer": prod.name,
                    "duration_sec": song.duration_sec,
                    "score": final_score
                })

            return sorted(results, key=lambda x: x["score"], reverse=True)[:10]


recommend_service = RecommendService()
