// src/api/tags.js
import axios from "axios";

const API_BASE = "http://127.0.0.1:8000";

// 取所有標籤（分類由前端做）
export async function getAllTags() {
    const res = await axios.get(`${API_BASE}/tags`);
    return res.data;
}

export async function getSongTags() {
    const all = await getAllTags();
    return all.filter(t => t.type === "song");
}

export async function getWorkTags() {
    const all = await getAllTags();
    return all.filter(t => t.type === "work");
}

export async function getSongsByTag(tagId) {
    const res = await axios.get(`${API_BASE}/tags/${tagId}/songs`);
    return res.data;
}