// src/api/series.js
import axios from "axios";

const API_BASE = "http://127.0.0.1:8000";

// 依作品ID取得所有歌曲
export async function getSeriesSongs(work_id) {
    const res = await axios.get(`${API_BASE}/series/${work_id}/songs`);
    return res.data;
}
