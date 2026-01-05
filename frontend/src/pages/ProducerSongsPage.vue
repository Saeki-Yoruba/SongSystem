<template>
    <div class="container">
        <h1 class="title">{{ producerName }}（{{ school }}）的歌曲</h1>
        <p class="count">共 {{ songs.length }} 首歌</p>

        <!-- 🎯 三欄歌曲 -->
        <div class="grid">
            <SongCard v-for="s in pagedSongs" :key="s.id" :song="s" :showProducer="false" />
        </div>

        <!-- 🎯 分頁條（30 首以上才顯示） -->
        <div v-if="songs.length > perPage" class="pagination mt-4 text-center">
            <button class="page-btn" :disabled="page === 1" @click="page--">
                上一頁
            </button>

            <span class="page-info">
                第 {{ page }} / {{ totalPages }} 頁
            </span>

            <button class="page-btn" :disabled="page === totalPages" @click="page++">
                下一頁
            </button>
        </div>
    </div>
</template>


<script setup>
import { ref, onMounted, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import SongCard from "../components/SongCard.vue";
import { getSongsByProducer, getProducerInfo } from "../api/producers";

const route = useRoute();
const router = useRouter();

const songs = ref([]);
const producerName = ref("");
const school = ref("");

/* ⭐ 分頁設定 */
const page = ref(1);
const perPage = 21;

const totalPages = computed(() =>
    Math.ceil(songs.value.length / perPage)
);

const pagedSongs = computed(() => {
    if (songs.value.length <= perPage) return songs.value;

    const start = (page.value - 1) * perPage;
    return songs.value.slice(start, start + perPage);
});

async function load() {
    const id = route.params.id;

    const info = await getProducerInfo(id);
    producerName.value = info.name;
    school.value = info.school;

    const list = await getSongsByProducer(id);

    list.sort((a, b) => a.title.localeCompare(b.title, "ja")); // 歌名排序
    songs.value = list;

    page.value = 1; // 重設至第一頁
}

onMounted(load);
</script>


<style scoped>
.container {
    max-width: 1300px;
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
    margin-bottom: 10px;
}

.title {
    font-size: 2rem;
    margin-bottom: 4px;
}

.count {
    margin-bottom: 20px;
    opacity: 0.7;
}

/* 三欄歌曲卡片 */
.grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 24px;
}

/* ⭐ 分頁樣式 */
.pagination {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 16px;
}

.page-btn {
    padding: 6px 14px;
    background: #333;
    border: 1px solid #666;
    color: white;
    border-radius: 6px;
    cursor: pointer;
}

.page-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
}

.page-info {
    color: #ccc;
}
</style>
