<script setup>
import { ref, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { getSeriesSongs } from "../api/series.js";
import { formatDuration } from "../utils/time.js";

const route = useRoute();
const router = useRouter();

const songs = ref([]);
const workName = ref("");
const loading = ref(true);

function truncate(str, len = 25) {
    if (!str) return "";
    return str.length > len ? str.slice(0, len) + "…" : str;
}

async function loadSeriesSongs() {
    const workId = route.params.work_id;

    const res = await getSeriesSongs(workId);

    songs.value = res.songs;

    // ⭐ 正確：根據 target_work_id 找對應作品名稱
    const mainWork = res.songs.find(s => s.work_id === res.target_work_id);

    if (mainWork) {
        workName.value = mainWork.work_name;
    } else if (res.songs.length > 0) {
        workName.value = res.songs[0].work_name;
    }

    loading.value = false;
}

onMounted(loadSeriesSongs);
</script>

<template>
    <div class="series-bg py-5">

        <div class="container">

            <!-- 標題 -->
            <h2 class="text-center text-light mb-4">
                {{ workName }} 相關歌曲
            </h2>

            <!-- 卡片區 -->
            <div class="row g-3">
                <div class="col-md-4" v-for="song in songs" :key="song.id">
                    <div class="song-card" @click="router.push(`/song/${song.id}`)">
                        <h5 class="song-title">
                            {{ truncate(song.title) }}
                        </h5>

                        <p class="info-line">
                            <span class="label">作品：</span>
                            <span class="value">{{ song.full_work_name }}</span>
                        </p>

                        <p class="info-line">
                            <span class="label">製作者：</span>
                            <span class="value">{{ song.producer }}</span>
                        </p>

                        <p class="info-line">
                            <span class="label">最近使用：</span>
                            <span class="value">{{ song.last_used || "—" }}</span>
                        </p>

                        <p class="info-line">
                            <span class="label">使用次數：</span>
                            <span class="value">{{ song.usage_count }}</span>
                        </p>

                    </div>
                </div>
            </div>

        </div>

    </div>
</template>

<style scoped>
.series-bg {
    background: #1a1a1a;
    min-height: 100vh;
}

/* 卡片 */
.song-card {
    background: #222;
    color: #eee;
    border-radius: 10px;
    padding: 18px;
    border: 1px solid #333;
    transition: 0.15s;
    cursor: pointer;
}

.song-card:hover {
    background: #2e2e2e;
    transform: translateY(-2px);
}

/* 標題 */
.song-title {
    font-size: 1.1rem;
    color: #fff;
    margin-bottom: 12px;
}

/* label 排版 */
.info-line {
    margin: 4px 0;
}

.label {
    color: #aaa;
}

.value {
    color: #fff;
}
</style>
