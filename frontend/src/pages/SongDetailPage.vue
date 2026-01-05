<script setup>
import { ref, onMounted, computed, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { getSongDetail } from "../api/songs.js";
import { formatDuration } from "../utils/time.js";
import EditSongModal from "../components/EditSongModal.vue";

const route = useRoute();
const router = useRouter();

const song = ref(null);
const loading = ref(true);

const singersComma = computed(() =>
    (song.value?.singers_detail || []).map(s => s.name).join("、")
);

const sortedTags = computed(() => {
    if (!song.value?.tags_detail) return [];

    return [...song.value.tags_detail]
        .sort((a, b) => {
            // 先依 type 分組：song → work
            if (a.type === "song" && b.type === "work") return -1;
            if (a.type === "work" && b.type === "song") return 1;

            // 再依名稱排序
            return a.name.localeCompare(b.name, "ja");
        });
});

const prevId = computed(() => {
    const id = Number(route.params.id);
    return id > 1 ? id - 1 : null;
});

const nextId = computed(() => {
    const id = Number(route.params.id);
    return id + 1;
});

const lastUsedDisplay = computed(() => {
    const d = song.value?.last_used;
    if (!d) return "—";
    return d === "2017-01-01" ? "不可考" : d;
});

const firstUsedDisplay = computed(() => {
    const d = song.value?.first_used;
    if (!d) return "—";
    return d === "2017-01-01" ? "不可考" : d;
});

async function loadSong() {
    const id = route.params.id;
    const res = await getSongDetail(id);
    song.value = res;
    loading.value = false;
}

const showEdit = ref(false);

onMounted(loadSong);

watch(
    () => route.params.id,
    () => {
        loadSong();
    }
);
</script>

<template>
    <div class="song-bg py-5">
        <div class="container" v-if="song">
            <h2 class="text-center text-light mb-4">{{ song.title }}</h2>

            <!-- 卡片 -->
            <div class="song-card mx-auto">

                <div class="row">
                    <!-- 基本資訊 -->
                    <div class="col-md-6 pb-3 border-end border-secondary">
                        <h5 class="section-title">基本資訊</h5>

                        <p v-if="song?.year">
                            <span class="label">歌曲年份：</span>
                            <span class="value">{{ song?.year }}</span>
                        </p>

                        <p>
                            <span class="label">作品名：</span>
                            <span class="value clickable" @click="router.push(`/series/${song?.work_id}`)">
                                {{ song.full_work_name }}
                            </span>
                        </p>

                        <p>
                            <span class="label">製作者：</span>
                            <span class="value clickable" @click="router.push(`/producer/${song?.producer_id}`)">
                                {{ song?.producer }}
                            </span>
                        </p>

                        <p v-if="singersComma">
                            <span class="label">歌手：</span>
                            <span class="value">{{ singersComma }}</span>
                        </p>

                        <p>
                            <span class="label">時長：</span>
                            <span class="value">{{ formatDuration(song?.duration_sec || 0) }}</span>
                        </p>

                        <p v-if="song?.link">
                            <span class="label">影片連結：</span>
                            <a :href="song.link" target="_blank" class="value song-link">
                                點我前往
                            </a>
                        </p>

                        <p v-if="song?.note">
                            <span class="label">備註：</span>
                            <span class="value">{{ song?.note }}</span>
                        </p>
                    </div>

                    <!-- 使用紀錄 -->
                    <div class="col-md-6 pb-3 ps-4">
                        <h5 class="section-title">使用紀錄</h5>

                        <p>
                            <span class="label">使用次數：</span>
                            <span class="value">{{ song?.usage_count }}</span>
                        </p>

                        <p>
                            <span class="label">上次使用：</span>
                            <span class="value">{{ lastUsedDisplay }}</span>
                        </p>

                        <p>
                            <span class="label">初次出現：</span>
                            <span class="value">{{ firstUsedDisplay }}</span>
                        </p>

                        <p v-if="sortedTags.length">
                            <span class="label">歌曲標籤：</span>
                            <span class="value">
                                <span v-for="t in sortedTags" :key="t.id" class="badge me-1" :class="{
                                    'bg-info text-dark': t.type === 'work',
                                    'bg-danger': t.type === 'song'
                                }">
                                    {{ t.name }}
                                </span>
                            </span>
                        </p>
                    </div>
                </div>

            </div>

            <div class="d-flex justify-content-center align-items-center mt-4 gap-3">

                <!-- 上一首 -->
                <button class="btn btn-secondary" :disabled="!prevId" @click="prevId && router.push(`/song/${prevId}`)">
                    ← 上一首
                </button>

                <!-- 編輯 -->
                <button class="btn btn-outline-light" @click="showEdit = true">
                    編輯
                </button>

                <!-- 下一首 -->
                <button class="btn btn-secondary" @click="router.push(`/song/${nextId}`)">
                    下一首 →
                </button>

            </div>

            <!-- Modal Component -->
            <EditSongModal v-model:show="showEdit" :song="song" :key="song.id" @updated="loadSong" />

        </div>

    </div>
</template>

<style scoped>
.song-bg {
    background: #1a1a1a;
    min-height: 100vh;
}

/* 卡片 */
.song-card {
    background: #222;
    color: #eee;
    border-radius: 12px;
    padding: 30px;
    max-width: 1000px;
    box-shadow: 0 0 15px rgba(0, 0, 0, 0.4);
}

/* 標題 */
.section-title {
    color: #d9d9d9;
    margin-bottom: 12px;
    border-bottom: 1px solid #444;
    padding-bottom: 6px;
}

/* Label value */
.label {
    color: #aaa;
    font-weight: 500;
}

.value {
    color: #fff;
}

/* clickable fields */
.clickable {
    cursor: pointer;
    color: #4da3ff;
}

.clickable:hover {
    text-decoration: underline;
}

/* 外部連結 */
.song-link {
    color: #4da3ff;
}

.song-link:hover {
    text-decoration: underline;
}

/* 標籤 */
.badge {
    padding: 6px 10px;
    font-size: 0.85rem;
    border-radius: 6px;
}

.bg-info {
    background-color: #3386df !important;
}

.bg-danger {
    background-color: #bb180c !important;
}
</style>
