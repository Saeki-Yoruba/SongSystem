<script setup>
import { ref, onMounted } from "vue";
import { useRoute } from "vue-router";

import { getWorkDetail, updateWorkTags } from "../api/works.js";
import { getWorkTags } from "../api/tags.js";

import WorkTagModal from "../components/WorkTagModal.vue";

const route = useRoute();

const work = ref(null);
const allWorkTags = ref([]);

// Modal 狀態
const showModal = ref(false);
const localTags = ref([]);

async function loadWork() {
    const id = route.params.id;
    work.value = await getWorkDetail(id);

    // 預設 localTags
    localTags.value = [...work.value.tags];
}

async function loadTags() {
    allWorkTags.value = await getWorkTags();
}

function openModal() {
    localTags.value = [...work.value.tags];
    showModal.value = true;
}

async function saveTags(newTagIds) {
    const id = route.params.id;

    await updateWorkTags(id, newTagIds);
    showModal.value = false;

    await loadWork(); // refresh
}

onMounted(() => {
    loadWork();
    loadTags();
});
</script>

<template>
    <div class="container py-4" v-if="work">
        <h3 class="mb-3">{{ work.series }}</h3>

        <p>
            <strong>目前標籤：</strong>
            <span v-if="work.tags_detail.length === 0">無</span>
            <span v-for="t in work.tags_detail" :key="t.id" class="badge bg-primary me-1">
                {{ t.name }}
            </span>
        </p>

        <button class="btn btn-secondary" @click="openModal">
            編輯標籤
        </button>

        <WorkTagModal :show="showModal" :workTags="allWorkTags" :selected="localTags" @close="showModal = false"
            @save="saveTags" />
    </div>
</template>
