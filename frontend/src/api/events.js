import axios from "axios";

const API_BASE = "http://127.0.0.1:8000";

export async function getAllEvents() {
    const res = await axios.get(`${API_BASE}/events/all`);
    return res.data;
}

export async function getEventSongs(eventId) {
    const res = await axios.get(`${API_BASE}/events/${eventId}/songs`);
    return res.data;
}
