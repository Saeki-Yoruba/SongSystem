// src/api/works.js
import axios from "axios";

const API_BASE = "http://127.0.0.1:8000";

// 全部作品（含 tag_count）
export async function getAllWorks() {
    const res = await axios.get(`${API_BASE}/works/all`);
    return res.data;
}

// 取得單一作品
export async function getWorkDetail(id) {
    const res = await axios.get(`${API_BASE}/works/${id}`);
    return res.data;
}

// 更新作品 tag
export async function updateWorkTags(id, tagIds) {
    const res = await axios.patch(`${API_BASE}/works/${id}/tags/apply`, {
        tag_ids: tagIds
    });
    return res.data;
}
