import axios from "axios";

const API_BASE = "http://127.0.0.1:8000";

export async function getAllProducers() {
    const res = await axios.get(`${API_BASE}/producers/all`);
    return res.data;
}

export async function getSongsByProducer(id) {
    const res = await axios.get(`${API_BASE}/producers/${id}/songs`);
    return res.data;
}

export async function getProducerInfo(id) {
    const res = await axios.get(`${API_BASE}/producers/info/${id}`);
    return res.data;
}
