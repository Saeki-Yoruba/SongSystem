<script setup>
import { ref, onMounted } from "vue";
import { getAllEvents, getEventSongs } from "../api/events.js";
import { formatDuration } from "../utils/time.js";

const events = ref([]);
const selectedEvent = ref(null);
const grouped = ref([]);
const currentStage = ref(1);

function truncate(str, len = 25) {
    if (!str) return "";
    return str.length > len ? str.slice(0, len) + "…" : str;
}

function formatDate(dateStr) {
    if (!dateStr) return "";
    return dateStr.replace(/-/g, "/"); // 2024-12-17 → 2024/12/17
}

async function loadEvents() {
    events.value = await getAllEvents();
    if (events.value.length > 0) {
        selectEvent(events.value[0]);
    }
}

/* ⭐ 使用 semester 欄位決定顏色（保留你的藍 / 橘風格） */
function getEventColor(ev) {
    if (ev.semester === "upper") return "event-spring"; // 藍色
    if (ev.semester === "lower") return "event-fall";   // 橘色
    return "event-other";                              // 灰色
}

async function selectEvent(event) {
    selectedEvent.value = event;
    currentStage.value = 1;

    const res = await getEventSongs(event.id);
    const songs = res.songs || res || [];

    const groups = {};
    songs.forEach((s) => {
        const stage = s.stage_index || 1;
        if (!groups[stage]) groups[stage] = [];
        groups[stage].push({
            ...s,
            title_display: truncate(s.title),
            work_display: truncate(s.full_work_name)
        });
    });

    Object.values(groups).forEach((g) => {
        g.sort((a, b) => a.track_index - b.track_index);
    });

    grouped.value = Object.entries(groups)
        .sort((a, b) => Number(a[0]) - Number(b[0]))
        .map(([stage, list]) => ({
            stage: Number(stage),
            songs: list,
        }));
}

function nextStage() {
    if (currentStage.value < grouped.value.length) {
        currentStage.value++;
    }
}

function prevStage() {
    if (currentStage.value > 1) {
        currentStage.value--;
    }
}

onMounted(loadEvents);
</script>

<template>
    <div class="event-bg py-5">
        <div class="container">
            <h2 class="text-light text-center mb-4">活動歌曲</h2>

            <div class="row">

                <!-- 左側 活動列表 -->
                <div class="col-md-3">
                    <div class="panel-dark">
                        <h5 class="panel-title">活動列表</h5>

                        <ul class="list-group list-group-flush">
                            <li v-for="ev in events" :key="ev.id" class="list-group-item event-item" :class="[
                                selectedEvent?.id === ev.id ? 'active' : '',
                                getEventColor(ev)
                            ]" @click="selectEvent(ev)">
                                {{ ev.name }}
                            </li>
                        </ul>
                    </div>
                </div>

                <!-- 右側 歌曲表格 -->
                <div class="col-md-9">
                    <div class="panel-dark">

                        <!-- ⭐ 活動名稱（活動日期） -->
                        <div class="event-title-row text-center mb-3">
                            <span class="event-title">
                                {{ selectedEvent?.name || "請選擇活動" }}
                            </span>
                            <span v-if="selectedEvent?.date" class="event-title-date">
                                （{{ formatDate(selectedEvent.date) }}）
                            </span>
                        </div>

                        <!-- 分場切換按鈕 -->
                        <div v-if="grouped.length > 0" class="d-flex justify-content-between align-items-center mb-3">
                            <button class="btn btn-outline-light btn-sm" @click="prevStage"
                                :disabled="currentStage === 1">
                                上一場
                            </button>

                            <span class="stage-label">第 {{ currentStage }} 場</span>

                            <button class="btn btn-outline-light btn-sm" @click="nextStage"
                                :disabled="currentStage === grouped.length">
                                下一場
                            </button>
                        </div>

                        <!-- 表格 -->
                        <table v-if="grouped.length > 0" class="table table-dark table-bordered align-middle">
                            <thead>
                                <tr>
                                    <th style="width:70px; text-align:center">曲順</th>
                                    <th style="width:260px;">標題</th>
                                    <th style="width:260px;">作品名</th>
                                    <th style="width:130px">製作者</th>
                                    <th style="width:80px; text-align:center">時長</th>
                                </tr>
                            </thead>

                            <tbody>
                                <tr v-for="song in grouped[currentStage - 1].songs" :key="song.song_id || song.id"
                                    class="clickable-row" @click="$router.push(`/song/${song.song_id || song.id}`)">
                                    <td class="text-center">{{ song.track_index }}</td>
                                    <td class="truncate">{{ song.title_display }}</td>
                                    <td class="truncate">{{ song.work_display }}</td>
                                    <td>{{ song.producer }}</td>
                                    <td class="text-center">{{ formatDuration(song.duration_sec) }}</td>
                                </tr>
                            </tbody>
                        </table>

                        <p v-else class="text-secondary mt-3">尚無資料</p>

                    </div>
                </div>

            </div>
        </div>
    </div>
</template>

<style scoped>
.event-bg {
    background: #1a1a1a;
    min-height: 100vh;
}

/* 主要卡片 */
.panel-dark {
    background: #222;
    color: #eee;
    border-radius: 10px;
    border: 1px solid #333;
    padding: 20px;
    box-shadow: 0 0 15px rgba(0, 0, 0, 0.3);
}

.panel-title {
    font-size: 1.1rem;
    color: #dcdcdc;
    margin-bottom: 15px;
    border-bottom: 1px solid #444;
    padding-bottom: 6px;
}

/* 顏色標籤（你原來的） */
.event-spring {
    border-left: 4px solid #4da3ff !important;
    /* 藍色：上學期 */
}

.event-fall {
    border-left: 4px solid #ff9b4d !important;
    /* 橘色：下學期 */
}

.event-other {
    border-left: 4px solid #888 !important;
    /* 灰色：其他 */
}

/* 活動列表 */
.event-item {
    background: transparent;
    color: #ccc;
    cursor: pointer;
    padding: 12px;
    border: 1px solid #333;
}

.event-item:hover {
    background: #333;
}

.event-item.active {
    background: #0d6efd;
    color: #fff;
}

/* 活動日期 */
.event-title-row {
    font-size: 1.2rem;
    color: #e6e6e6;
    margin-bottom: 15px;
    display: flex;
    align-items: baseline;
    gap: 6px;
}

.event-title {
    font-weight: 600;
}

.event-title-date {
    color: #bbb;
    font-size: 1rem;
}

/* 曲名過長處理 */
.truncate {
    max-width: 260px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* 可點擊列 */
.clickable-row {
    cursor: pointer;
    transition: background 0.15s ease;
}

.clickable-row:hover {
    background: #333 !important;
}

/* 場次標籤 */
.stage-label {
    color: #eee;
    font-size: 1.1rem;
}
</style>
