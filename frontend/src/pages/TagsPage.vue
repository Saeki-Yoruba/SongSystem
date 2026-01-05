<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { getSongTags, getWorkTags } from "../api/tags.js";

const router = useRouter();

const songTags = ref([]);
const workTags = ref([]);
const loading = ref(true);

async function loadTags() {
    loading.value = true;

    const songs = await getSongTags();
    const works = await getWorkTags();

    // 排序：名字升冪
    songTags.value = songs.sort((a, b) => a.name.localeCompare(b.name));
    workTags.value = works.sort((a, b) => a.name.localeCompare(b.name));

    loading.value = false;
}

onMounted(loadTags);
</script>

<template>
    <div class="tags-bg py-5">
        <div class="container-narrow">

            <h2 class="text-center text-light mb-4">標籤一覽</h2>

            <!-- Loading -->
            <div v-if="loading" class="text-center text-light">讀取中...</div>

            <div v-else>
                <!-- Work Tags -->
                <h4 class="text-light mt-4">作品標籤（Work）</h4>
                <div class="tag-section">
                    <div class="tag-list">
                        <span v-for="t in workTags" :key="t.id" class="tag-badge badge-work"
                            @click="router.push(`/tags/${t.id}/songs`)">
                            {{ t.name }}
                        </span>
                    </div>
                </div>

                <!-- Song Tags -->
                <h4 class="text-light mt-5">歌曲標籤（Song）</h4>
                <div class="tag-section">
                    <div class="tag-list">
                        <span v-for="t in songTags" :key="t.id" class="tag-badge badge-song"
                            @click="router.push(`/tags/${t.id}/songs`)">
                            {{ t.name }}
                        </span>
                    </div>
                </div>
            </div>

        </div>
    </div>
</template>

<style scoped>
.container-narrow {
    max-width: 900px;
    margin: 0 auto;
    text-align: center;
}

.tags-bg {
    background: #1a1a1a;
    min-height: 100vh;
}

/* 區塊只框住 tag，不框標題 */
.tag-section {
    border: 1px solid rgba(255, 255, 255, 0.15);
    padding: 24px 28px;
    border-radius: 12px;
    margin: 12px auto 35px auto;
    max-width: 860px;
    background: rgba(255, 255, 255, 0.03);
    backdrop-filter: blur(3px);
}

/* badge 排列 */
.tag-list {
    display: flex;
    flex-wrap: wrap;
    gap: 12px 16px;
}

/* Work 柔和藍 */
.badge-work {
    background-color: rgba(30, 144, 255, 0.18);
    border: 1px solid rgba(30, 144, 255, 0.32);
    color: #c9ddff;
}

/* Song 柔和紅 */
.badge-song {
    background-color: rgba(255, 107, 129, 0.18);
    border: 1px solid rgba(255, 107, 129, 0.32);
    color: #ffd0d7;
}

/* 通用 badge */
.tag-badge {
    padding: 6px 16px;
    border-radius: 12px;
    font-size: 0.95rem;
    cursor: pointer;
    transition: 0.15s ease;
}

.tag-badge:hover {
    background-color: rgba(255, 255, 255, 0.18);
    border-color: rgba(255, 255, 255, 0.4);
}
</style>
