// src/api/singers.js
import axios from "axios";

const API_BASE = "http://127.0.0.1:8000";

export async function getAllSingers() {
    return axios.get(`${API_BASE}/singers`).then(res => res.data);
}
