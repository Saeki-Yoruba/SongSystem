<template>
    <div class="container py-4">

        <h2 class="text-white mb-3">歌曲推薦系統</h2>

        <!-- 查詢表單 -->
        <div class="card mb-4">
            <div class="card-body bg-dark text-light">

                <div class="row g-3">

                    <!-- 第幾場 -->
                    <div class="col-md-3">
                        <label class="form-label">第幾場?</label>
                        <select v-model="roundIndex" class="form-select">
                            <option value="1">第 1 場</option>
                            <option value="2">第 2 場</option>
                            <option value="3">第 3 場</option>
                        </select>
                    </div>

                    <!-- 第幾首 -->
                    <div class="col-md-3">
                        <label class="form-label">哪部分?</label>
                        <select v-model="traceIndex" class="form-select">
                            <option value="1">前半</option>
                            <option value="11">中間</option>
                            <option value="21">結尾</option>
                        </select>
                    </div>

                    <!-- 能量調整 -->
                    <div class="col-md-2">
                        <label class="form-label">氣氛調整</label>
                        <select v-model="sceneTargetEnergy" class="form-select">
                            <option :value="null">不指定</option>
                            <option :value="2">提升能量（High）</option>
                            <option :value="0">中性（Neutral）</option>
                            <option :value="-2">降低能量（Low）</option>
                        </select>
                    </div>

                    <!-- 年代選單 -->
                    <div class="col-md-2">
                        <label class="form-label">年代區間</label>
                        <select v-model="yearGroup" class="form-select">
                            <option v-for="opt in yearOptions" :key="opt.value" :value="opt.value">
                                {{ opt.label }}
                            </option>
                        </select>
                    </div>

                    <!-- 最大秒數 -->
                    <div class="col-md-2">
                        <label class="form-label">最大秒數</label>
                        <input type="number" v-model.number="maxSec" min="30" class="form-control" />
                    </div>

                </div>

                <div class="text-end mt-3">
                    <button class="btn btn-primary" @click="fetchRecommendations" :disabled="loading">
                        <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                        查詢推薦
                    </button>
                </div>
            </div>
        </div>

        <!-- 推薦結果 -->
        <div class="card bg-dark text-light" v-if="results.length > 0">
            <div class="card-body">

                <h5 class="mb-3">推薦結果（前 {{ results.length }} 首）</h5>

                <table class="table table-dark table-hover align-middle">
                    <thead>
                        <tr>
                            <th>分數</th>
                            <th>歌名</th>
                            <th>作品</th>
                            <th>製作者</th>
                            <th>歌曲長度</th>
                            <th></th>
                        </tr>
                    </thead>

                    <tbody>
                        <tr v-for="song in results" :key="song.song_id">
                            <td>
                                <span class="badge bg-info text-dark">
                                    {{ song.score.toFixed(1) }}
                                </span>
                            </td>
                            <td>{{ song.title }}</td>
                            <td>{{ song.full_work_name }}</td>
                            <td>{{ song.producer }}</td>
                            <td>{{ formatDuration(song.duration_sec) }}</td>
                            <td>
                                <RouterLink :to="`/song/${song.song_id}`" class="btn-detail">
                                    看詳細 →
                                </RouterLink>
                            </td>
                        </tr>
                    </tbody>
                </table>

            </div>
        </div>

        <div v-else-if="!loading" class="alert card bg-dark text-light">
            無推薦結果
        </div>

    </div>
</template>


<script setup>
import { ref } from "vue";
import { getRecommendations } from "../api/recommend.js";
import { formatDuration } from "../utils/time.js";

const roundIndex = ref(1);
const traceIndex = ref(1);
const maxSec = ref(500);

const yearOptions = [
    { label: "不指定", value: null },
    { label: "2021–2025", value: 2021 },
    { label: "2016–2020", value: 2016 },
    { label: "2011–2015", value: 2011 },
    { label: "2006–2010", value: 2006 },
    { label: "2005 以前", value: 2005 },
];

const yearGroup = ref(null);

// scene 能量目標
const sceneTargetEnergy = ref(null);

const results = ref([]);
const loading = ref(false);

async function fetchRecommendations() {
    loading.value = true;
    results.value = [];

    try {
        const res = await getRecommendations({
            round_index: roundIndex.value,
            trace_index: traceIndex.value,
            max_sec: maxSec.value,
            year_group: yearGroup.value,
            scene_target_energy: sceneTargetEnergy.value,
        });

        results.value = res.data;
    } catch (err) {
        console.error(err);
        alert("查詢失敗");
    } finally {
        loading.value = false;
    }
}
</script>


<style scoped>
.btn-detail {
    color: #9fc5ff;
    text-decoration: none;
    padding: 4px 8px;
    transition: 0.2s ease;
    font-weight: 500;
}

.btn-detail:hover {
    color: #ffffff;
    text-decoration: underline;
}
</style>
