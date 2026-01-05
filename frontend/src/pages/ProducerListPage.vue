<template>
    <div class="container">

        <h1 class="title">製作者一覽</h1>

        <!-- 🔎 篩選與排序 -->
        <div class="filters">
            <select v-model="schoolFilter" class="filter-select">
                <option value="">全部學校</option>
                <option value="TKU">淡江 TKU</option>
                <option value="NCU">中央 NCU</option>
                <option value="OTHER">其他</option>
            </select>

            <select v-model="sortType" class="filter-select">
                <option value="count">依歌曲數（多→少）</option>
                <option value="name">依名稱（A→Z）</option>
            </select>
        </div>

        <!-- 列表 -->
        <div class="list">
            <div class="producer-row" v-for="p in pagedProducers" :key="p.id" @click="goProducer(p.id)">
                <div class="name">{{ p.name }}（{{ p.school }}）</div>
                <div class="count">{{ p.song_count }} 首</div>
            </div>
        </div>

        <!-- 📄 分頁 -->
        <nav aria-label="Page navigation" class="mt-4 d-flex justify-content-center">
            <ul class="pagination pagination-dark">

                <!-- 上一頁 -->
                <li class="page-item" :class="{ disabled: page === 1 }">
                    <a class="page-link" href="#" @click.prevent="goToPage(page - 1)">上一頁</a>
                </li>

                <!-- 頁碼 -->
                <li v-for="p in totalPages" :key="'p-' + p" class="page-item" :class="{ active: p === page }">
                    <a class="page-link" href="#" @click.prevent="goToPage(p)">{{ p }}</a>
                </li>

                <!-- 下一頁 -->
                <li class="page-item" :class="{ disabled: page === totalPages }">
                    <a class="page-link" href="#" @click.prevent="goToPage(page + 1)">下一頁</a>
                </li>

            </ul>
        </nav>

    </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from "vue";
import { useRouter } from "vue-router";
import { getAllProducers } from "../api/producers";

const router = useRouter();
const producers = ref([]);

const schoolFilter = ref("");
const sortType = ref("count"); // 預設用歌曲數排序（多→少）

async function load() {
    producers.value = await getAllProducers();
}

function goProducer(id) {
    router.push(`/producer/${id}`);
}

onMounted(load);

/* ------------------------------------
   Computed：依篩選 + 排序產生結果
------------------------------------ */
const sortedProducers = computed(() => {
    let list = [...producers.value];

    // 1️⃣ 依學校篩選
    if (schoolFilter.value) {
        list = list.filter((p) => p.school === schoolFilter.value);
    }

    // 2️⃣ 排序條件
    if (sortType.value === "name") {
        list.sort((a, b) => a.name.localeCompare(b.name, "ja"));
    } else {
        list.sort((a, b) => b.song_count - a.song_count);
    }

    return list;
});

/* ------------------------------
   分頁設定
------------------------------ */
const page = ref(1);
const pageSize = 20;

const totalPages = computed(() =>
    Math.ceil(sortedProducers.value.length / pageSize)
);

const pagedProducers = computed(() => {
    const start = (page.value - 1) * pageSize;
    return sortedProducers.value.slice(start, start + pageSize);
});

function goToPage(p) {
    if (p < 1 || p > totalPages.value) return;
    page.value = p;
}

/* 當篩選或排序變動 → 自動回到第 1 頁 */
watch([schoolFilter, sortType], () => {
    page.value = 1;
});

</script>

<style scoped>
.container {
    max-width: 1000px;
    margin: auto;
    padding: 20px;
    color: white;
}

.back-btn {
    padding: 8px 14px;
    border-radius: 6px;
    background: #444;
    border: none;
    color: white;
    cursor: pointer;
    margin-bottom: 20px;
}

.title {
    font-size: 2rem;
    margin-bottom: 20px;
    text-align: center;
}

/* 🔎 篩選區 */
.filters {
    display: flex;
    gap: 16px;
    justify-content: center;
    margin-bottom: 20px;
}

.filter-select {
    padding: 8px 12px;
    border-radius: 6px;
    border: 1px solid #555;
    background: #222;
    color: white;
}

/* 列表 */
.list {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.producer-row {
    display: flex;
    justify-content: space-between;
    background: #1f1f1f;
    border: 1px solid #555;
    padding: 14px 18px;
    border-radius: 10px;
    cursor: pointer;
    transition: 0.2s;
}

.producer-row:hover {
    border-color: #888;
    transform: scale(1.02);
}

.name {
    font-size: 1.2rem;
}

.count {
    opacity: 0.8;
}

.pagination-dark .page-link {
    background-color: #222;
    color: #eee;
    border: 1px solid #444;
}

.pagination-dark .page-item.active .page-link {
    background-color: #0d6efd;
    border-color: #0d6efd;
}

.pagination-dark .page-item.disabled .page-link {
    color: #666;
    pointer-events: none;
    background-color: #2a2a2a;
}
</style>
