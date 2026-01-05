<script setup>
import { ref, computed, onMounted, watch } from "vue";
import { getAllWorks, getWorkDetail, updateWorkTags } from "../api/works.js";
import { getWorkTags } from "../api/tags.js";

import WorkTagModal from "../components/WorkTagModal.vue";

const works = ref([]);

// 搜尋關鍵字
const searchKeyword = ref("");

// 先 filter，再進行分頁
const filteredWorks = computed(() => {
    if (!searchKeyword.value.trim()) return works.value;
    const k = searchKeyword.value.trim().toLowerCase();
    return works.value.filter(w => w.series.toLowerCase().includes(k));
});

// 分頁資料
const page = ref(1);
const pageSize = 20;

const pagedWorks = computed(() =>
    filteredWorks.value.slice((page.value - 1) * pageSize, page.value * pageSize)
);

// 搜尋後自動跳回第1頁
watch(searchKeyword, () => {
    page.value = 1;
});

// 總頁數
const totalPages = computed(() => Math.ceil(filteredWorks.value.length / pageSize));

const visiblePages = computed(() => {
    const pages = [];
    const total = totalPages.value;
    const current = page.value;

    if (total <= 7) {
        for (let i = 1; i <= total; i++) pages.push(i);
        return pages;
    }

    pages.push(1);
    if (current > 4) pages.push("…");

    const start = Math.max(2, current - 2);
    const end = Math.min(total - 1, current + 2);

    for (let i = start; i <= end; i++) pages.push(i);

    if (current < total - 3) pages.push("…");

    pages.push(total);
    return pages;
});

function goToPage(p) {
    if (p === "…") return;
    if (p < 1 || p > totalPages.value) return;
    page.value = p;
}

async function loadAll() {
    const w = await getAllWorks();
    works.value = w;
}

async function openTagModal(work) {
    currentWork.value = await getWorkDetail(work.id);
    localTags.value = [...currentWork.value.tags];
    showModal.value = true;
}

async function saveTags(tagIds) {
    await updateWorkTags(currentWork.value.id, tagIds);
    showModal.value = false;

    const updated = await getWorkDetail(currentWork.value.id);

    const i = works.value.findIndex(w => w.id === updated.id);
    if (i !== -1) {
        works.value[i].tag_count = updated.tags.length;
    }

    works.value.sort((a, b) => {
        if (a.tag_count !== b.tag_count) return a.tag_count - b.tag_count;
        return a.series.localeCompare(b.series);
    });
}

const showModal = ref(false);
const currentWork = ref(null);
const localTags = ref([]);
const allWorkTags = ref([]);

async function loadTags() {
    allWorkTags.value = await getWorkTags();
}

onMounted(async () => {
    await loadTags();
    await loadAll();
});
</script>

<template>
    <div class="container py-4">

        <!-- 右上角搜尋欄 -->
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h3>作品標籤管理</h3>

            <div class="input-group" style="max-width: 260px;">
                <input type="text" class="form-control form-control-sm bg-dark text-light" placeholder="搜尋系列名稱..."
                    v-model="searchKeyword" />
                <span class="input-group-text bg-secondary text-light">
                    <i class="bi bi-search"></i>
                </span>
            </div>
        </div>

        <table class="table table-dark table-hover align-middle table-fixed">
            <thead>
                <tr>
                    <th class="col-series">系列名稱</th>
                    <th class="col-tags">標籤</th>
                    <th class="col-count">標籤數</th>
                    <th class="col-action">操作</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="w in pagedWorks" :key="w.id">
                    <td>{{ w.series }}</td>
                    <td>
                        <span v-for="tag in w.tag_names" :key="tag" class="badge bg-primary me-1">
                            {{ tag }}
                        </span>

                        <!-- 無標籤時顯示提示 -->
                        <span v-if="w.tag_count === 0" class="text-muted small">
                            無
                        </span>
                    </td>
                    <td>{{ w.tag_count }}</td>
                    <td class="text-end">
                        <button class="btn btn-sm btn-secondary" @click="openTagModal(w)">
                            編輯標籤
                        </button>
                    </td>
                </tr>

                <!-- 無搜尋結果 -->
                <tr v-if="pagedWorks.length === 0">
                    <td colspan="3" class="text-center text-muted py-4">
                        找不到符合「{{ searchKeyword }}」的作品
                    </td>
                </tr>
            </tbody>
        </table>

        <!-- 分頁 -->
        <nav aria-label="Page navigation" class="mt-4 d-flex justify-content-center">
            <ul class="pagination pagination-dark">

                <!-- 上一頁 -->
                <li class="page-item" :class="{ disabled: page === 1 }">
                    <a class="page-link" href="#" @click.prevent="goToPage(page - 1)">
                        上一頁
                    </a>
                </li>

                <!-- 動態頁碼 + 省略號 -->
                <li v-for="p in visiblePages" :key="p + '-key'" class="page-item"
                    :class="{ active: p === page, disabled: p === '…' }">

                    <a class="page-link" href="#" @click.prevent="goToPage(p)">
                        {{ p }}
                    </a>
                </li>

                <!-- 下一頁 -->
                <li class="page-item" :class="{ disabled: page === totalPages }">
                    <a class="page-link" href="#" @click.prevent="goToPage(page + 1)">
                        下一頁
                    </a>
                </li>

            </ul>
        </nav>

        <!-- Modal -->
        <WorkTagModal :show="showModal" :selected="localTags" :workTags="allWorkTags" @close="showModal = false"
            @save="saveTags" />
    </div>
</template>

<style>
table.table-dark thead th {
    background-color: #222;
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

.table-fixed {
    table-layout: fixed;
    width: 100%;
}

.col-series {
    width: 45%;
}

.col-tags {
    width: 40%;
    white-space: normal !important;
    word-wrap: break-word;
}

.col-count {
    width: 5%;
    text-align: center;
}

.col-action {
    width: 10%;
    text-align: right;
}
</style>
