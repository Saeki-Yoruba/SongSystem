import axios from "axios";

const API_BASE = "http://127.0.0.1:8000";

// ========================================
// 搜尋
// ========================================
export async function searchSongs(keyword) {
    const res = await axios.get(`${API_BASE}/songs/search`, {
        params: { keyword }
    });
    return res.data;
}

// ========================================
// 單首歌
// ========================================
export async function getSongDetail(id) {
    const res = await axios.get(`${API_BASE}/songs/${id}`);
    return res.data;
}

// ========================================
// 一次抓全部
// ========================================
export async function getAllSongsTable() {
    const res = await axios.get(`${API_BASE}/songs/all-table`);
    return res.data;
}

// ========================================
// ⭐新的：分頁抓取歌曲（建議所有頁面改用這個）
// ========================================
export async function getAllSongsPaged(limit = 50, offset = 0) {
    const res = await axios.get(`${API_BASE}/songs/all-table-paged`, {
        params: { limit, offset }
    });
    return res.data; // { total, limit, offset, data: [...] }
}

export async function updateSong(id, payload) {
    return axios.put(`${API_BASE}/songs/${id}`, payload).then(res => res.data);
}