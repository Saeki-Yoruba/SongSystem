<script setup>
import { ref, onMounted, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { getAllTags, getSongsByTag } from "../api/tags.js";

const route = useRoute();
const router = useRouter();

const tagId = route.params.tag_id;

const tagName = ref("標籤");
const songs = ref([]);
const loading = ref(true);

// 分頁
const currentPage = ref(1);
const perPage = 15;

// 依照作品名稱排序
const sortedSongs = computed(() => {
    return [...songs.value].sort((a, b) =>
        a.full_work_name.localeCompare(b.full_work_name)
    );
});

const totalPages = computed(() =>
    Math.ceil(sortedSongs.value.length / perPage)
);

const pagedSongs = computed(() => {
    const start = (currentPage.value - 1) * perPage;
    return sortedSongs.value.slice(start, start + perPage);
});

function nextPage() {
    if (currentPage.value < totalPages.value) {
        currentPage.value++;
    }
}

function prevPage() {
    if (currentPage.value > 1) {
        currentPage.value--;
    }
}

async function loadData() {
    loading.value = true;

    const tags = await getAllTags();
    const found = tags.find(t => t.id == tagId);
    if (found) tagName.value = found.name;

    songs.value = await getSongsByTag(tagId);

    currentPage.value = 1;
    loading.value = false;
}

onMounted(loadData);
</script>

<template>
    <div class="tag-songs-bg py-5">
        <div class="container-narrow">
            <h2 class="text-center text-light mb-4">標籤：{{ tagName }}</h2>

            <div v-if="loading" class="text-center text-light">讀取中...</div>

            <div v-else>
                <table class="table table-dark table-hover align-middle">
                    <thead>
                        <tr>
                            <th>歌曲名</th>
                            <th class="work-col">作品名稱</th>
                            <th>製作者</th>
                            <th class="text-end">時長</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-for="s in pagedSongs" :key="s.song_id">
                            <td class="clickable" @click="router.push(`/song/${s.song_id}`)">
                                {{ s.title }}
                            </td>

                            <td class="text-info clickable work-col" @click="router.push(`/series/${s.work_id}`)">
                                {{ s.full_work_name }}
                            </td>

                            <td class="text-info clickable" @click="router.push(`/producer/${s.producer_id}`)">
                                {{ s.producer }}
                            </td>

                            <td class="text-end">
                                {{ Math.floor(s.duration_sec / 60) }}:
                                {{ (s.duration_sec % 60).toString().padStart(2, '0') }}
                            </td>
                        </tr>
                    </tbody>
                </table>

                <!-- 分頁 -->
                <div class="pagination-wrap text-center mt-3">
                    <button class="btn btn-outline-light me-2" :disabled="currentPage === 1" @click="prevPage">
                        « 上一頁
                    </button>

                    <span class="text-light mx-2">
                        第 {{ currentPage }} / {{ totalPages }} 頁
                    </span>

                    <button class="btn btn-outline-light ms-2" :disabled="currentPage === totalPages" @click="nextPage">
                        下一頁 »
                    </button>
                </div>
            </div>

        </div>
    </div>
</template>

<style scoped>
.tag-songs-bg {
    background: #1a1a1a;
    min-height: 100vh;
}

.container-narrow {
    max-width: 900px;
    margin: 0 auto;
}

.work-col {
    max-width: 200px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.clickable {
    cursor: pointer;
}

.clickable:hover {
    text-decoration: underline;
}

.pagination-wrap button:disabled {
    opacity: 0.4;
    cursor: not-allowed;
}
</style>
