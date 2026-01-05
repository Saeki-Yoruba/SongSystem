<template>
    <div class="card" @click="goDetail">
        <h3 class="title">{{ song_name }}</h3>

        <p><strong>作品：</strong> {{ work_name }} </p>

        <!-- showProducer = true 時才顯示作者 -->
        <p v-if="showProducer">
            <strong>製作者：</strong>{{ song.producer }}（{{ song.school }}）
        </p>

        <p><strong>時長：</strong>{{ duration }}</p>

        <p v-if="song.last_used">
            <strong>上次使用：</strong>{{ song.last_used }}
        </p>
        <p v-else>
            <strong>上次使用：</strong>無紀錄
        </p>
    </div>
</template>

<script setup>
import { computed } from "vue";
import { useRouter } from "vue-router";
import { formatDuration } from "../utils/time.js";
import { truncateText } from "../utils/text.js"

const props = defineProps({
    song: Object,
    showProducer: { type: Boolean, default: true }
});

const router = useRouter();

const song_name = truncateText(props.song.title, 16)
const work_name = truncateText(props.song.full_work_name, 17)
const duration = computed(() => formatDuration(props.song.duration_sec));

function goDetail() {
    router.push(`/song/${props.song.id}`);
}
</script>

<style scoped>
.card {
    background-color: #1f1f1f;
    border: 1px solid #555;
    padding: 18px;
    border-radius: 10px;
    cursor: pointer;
    transition: 0.2s;
}

.card:hover {
    transform: scale(1.02);
    border-color: #888;
}

.title {
    margin-bottom: 10px;
    font-size: 1.3rem;
}
</style>
