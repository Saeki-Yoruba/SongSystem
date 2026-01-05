// src/api/recommend.js
import axios from "axios";

const API_URL = "http://localhost:8000/recommend";

export function getRecommendations(params) {
    return axios.get(API_URL, { params });
}
