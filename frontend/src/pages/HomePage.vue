<template>
    <div class="container py-5 text-center text-light">

        <!-- 標題 -->
        <h1 class="fw-bold mb-2">
            🎵 歌曲資料庫
        </h1>
        <p class="text-secondary mb-5">
            快速查詢、維護、統計與推薦歌曲
        </p>

        <!-- 功能卡片 -->
        <div class="row g-4 justify-content-center">

            <div class="col-12 col-sm-6 col-lg-3">
                <div class="card h-100 bg-dark border-secondary shadow-sm hover-card" @click="nav('/recommend')">
                    <div class="card-body">
                        <div class="fs-1 mb-2">✨</div>
                        <h5 class="fw-bold">推薦演算法</h5>
                        <p class="text-secondary small">
                            依條件自動推薦歌曲。
                        </p>
                    </div>
                </div>
            </div>

            <div class="col-12 col-sm-6 col-lg-3">
                <div class="card h-100 bg-dark border-secondary shadow-sm hover-card" @click="nav('/producers')">
                    <div class="card-body">
                        <div class="fs-1 mb-2">🧑</div>
                        <h5 class="fw-bold">作者列表</h5>
                        <p class="text-secondary small">
                            瀏覽所有作者與其作品。
                        </p>
                    </div>
                </div>
            </div>

            <div class="col-12 col-sm-6 col-lg-3">
                <div class="card h-100 bg-dark border-secondary shadow-sm hover-card" @click="nav('/events')">
                    <div class="card-body">
                        <div class="fs-1 mb-2">📅</div>
                        <h5 class="fw-bold">活動紀錄</h5>
                        <p class="text-secondary small">
                            歷屆歌謠祭活動與曲目列表。
                        </p>
                    </div>
                </div>
            </div>

            <div class="col-12 col-sm-6 col-lg-3">
                <div class="card h-100 bg-dark border-secondary shadow-sm hover-card" @click="nav('/tags')">
                    <div class="card-body">
                        <div class="fs-1 mb-2">🏷️</div>
                        <h5 class="fw-bold">標籤頁面</h5>
                        <p class="text-secondary small">
                            歌曲與作品標籤分類。
                        </p>
                    </div>
                </div>
            </div>

        </div>

        <!-- 大型主按鈕 -->
        <div class="mt-5">
            <button class="btn btn-primary btn-lg px-4 shadow-sm" @click="nav('/songs')">
                📄 查看所有歌曲（DataTable 全列表）
            </button>
        </div>
    </div>
</template>

<script setup>
import { useRouter } from "vue-router";
const router = useRouter();

function nav(path) {
    router.push(path);
}
</script>

<style scoped>
/* 卡片 hover 效果（Bootstrap 友善） */
.hover-card {
    transition: 0.25s;
    cursor: pointer;
}

.hover-card:hover {
    transform: translateY(-6px);
    background-color: #2b2b2b !important;
    border-color: #666 !important;
}
</style>
