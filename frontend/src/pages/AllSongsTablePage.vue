<script setup>
import { ref, computed, onMounted, watch, nextTick } from "vue";
import { useRouter } from "vue-router";
import { getAllSongsTable, searchSongs } from "../api/songs.js";
import { formatDuration } from "../utils/time.js";
import { truncateText } from "../utils/text.js";
import { applySort } from "../utils/sorting.js";
import PaginationBar from "../components/PaginationBar.vue";
import { buildPagination } from "../utils/pagination.js";
import { createDarkDataTable } from "../utils/datatable.js";

const tableRef = ref(null);
const router = useRouter();
let dt = null;

// 搜尋
const keyword = ref("");

// 分頁
const page = ref(1);
const size = ref(30);

// 資料
const allRows = ref([]);
const originalRows = ref([]);
const totalElements = ref(0);

// 排序
const sortKey = ref(null);
const sortDir = ref(null);

// 當前頁資料
function getPagedRows() {
    const start = (page.value - 1) * size.value;
    return allRows.value.slice(start, start + size.value);
}

// 分頁資訊
const pageInfo = computed(() =>
    buildPagination({
        page: page.value,
        size: size.value,
        totalElements: totalElements.value,
    })
);

// ----------------------------------------
// 分頁按鈕事件
// ----------------------------------------
function changePage(newPage) {
    page.value = newPage;
    refreshTable();
}

// ----------------------------------------
// 排序
// ----------------------------------------
function handleSort(key) {
    if (key === "duration") key = "duration_sec";

    if (sortKey.value !== key) {
        sortKey.value = key;
        sortDir.value = "asc";
    } else {
        if (sortDir.value === "asc") sortDir.value = "desc";
        else if (sortDir.value === "desc") {
            sortKey.value = null;
            sortDir.value = null;
            allRows.value = [...originalRows.value];
            refreshTable();
            return;
        } else sortDir.value = "asc";
    }

    allRows.value = applySort(allRows.value, sortKey.value, sortDir.value);
    refreshTable();
}

// ----------------------------------------
// DataTable refresh
// ----------------------------------------
function refreshTable() {
    nextTick(() => {
        const rows = getPagedRows();

        dt.clear();
        dt.rows.add(
            rows.map((r) => ({
                id: r.id,
                title: truncateText(r.title, 25),
                full_work_name: truncateText(r.full_work_name, 25),
                producer: r.producer,
                duration: formatDuration(r.duration_sec),
                duration_sec: r.duration_sec,
                year: r.year ?? "—",
                last_used: r.last_used ?? "—",
                usage_count: r.usage_count
            }))
        );

        dt.draw();
        updateHeaderUI();
    });
}


// ----------------------------------------
// 初始化 DataTable（只做一次）
// ----------------------------------------
function initTable() {
    dt = createDarkDataTable(tableRef.value, {
        paging: false,
        searching: false,
        ordering: false,
        autoWidth: false,
        info: false,
        data: [],
        columns: [
            { title: "歌名", data: "title", width: "240px" },
            { title: "作品名", data: "full_work_name", width: "250px" },
            { title: "作者", data: "producer", width: "70px", className: "text-center" },
            { title: "時間", data: "duration", width: "40px", className: "text-center" },
            { title: "年代", data: "year", width: "40px", className: "text-center" },
            { title: "上次使用", data: "last_used", width: "60px", className: "text-center" },
            { title: "使用次數", data: "usage_count", width: "55px", className: "text-center" }
        ],
        createdRow(row, data) {
            row.classList.add("clickable-row");
            row.addEventListener("click", () => router.push(`/song/${data.id}`));
        }
    });

    dt.on("click", "thead th", function () {
        const index = dt.column(this).index();
        const col = dt.settings()[0].aoColumns[index];
        handleSort(col.mData);
    });

    updateHeaderUI();
}

// ----------------------------------------
// 更新表頭 UI
// ----------------------------------------
function updateHeaderUI() {
    const headers = tableRef.value.querySelectorAll("thead th");
    const arrowUp = " ▲";
    const arrowDown = " ▼";
    const arrowNone = " ⬍";

    headers.forEach((th, idx) => {
        const col = dt.settings()[0].aoColumns[idx];
        const key = col.mData;

        const label = th.innerText.replace(/ ▲| ▼| ⬍/g, "");
        th.classList.remove("sorted-col");

        if (sortKey.value === key) {
            th.classList.add("sorted-col");

            if (sortDir.value === "asc") th.innerText = label + arrowUp;
            else if (sortDir.value === "desc") th.innerText = label + arrowDown;
            else th.innerText = label + arrowNone;
        } else {
            th.innerText = label + arrowNone;
        }
    });
}

// ----------------------------------------
// 搜尋 & 載入資料
// ----------------------------------------
async function loadSongs() {
    const rows = await getAllSongsTable();
    allRows.value = rows;
    originalRows.value = [...rows];
    totalElements.value = rows.length;
    refreshTable();
}

function handleSearchClick() {
    if (!keyword.value.trim()) {
        loadSongs();
        return;
    }

    searchSongs(keyword.value).then(rows => {
        allRows.value = rows;
        originalRows.value = [...rows];
        totalElements.value = rows.length;
        page.value = 1;
        sortKey.value = null;
        sortDir.value = null;
        refreshTable();
    });
}

watch(keyword, async (val) => {
    page.value = 1;

    if (!val.trim()) {
        await loadSongs();
        return;
    }

    const rows = await searchSongs(val);
    allRows.value = rows;
    originalRows.value = [...rows];
    totalElements.value = rows.length;

    sortKey.value = null;
    sortDir.value = null;

    refreshTable();
});

onMounted(async () => {
    await loadSongs();
    initTable();
});
</script>

<template>
    <div class="container-fluid py-4 all-songs-bg">
        <h2 class="text-light text-center mb-4">歌曲一覽</h2>

        <div class="table-wrapper mx-auto">

            <!-- 搜尋框靠右 -->
            <div class="d-flex justify-content-end mb-2">
                <div class="input-group" style="max-width: 350px;">
                    <input v-model="keyword" @keyup.enter="handleSearchClick" type="text" class="form-control"
                        placeholder="搜尋歌名 / 作品名" />

                    <button v-if="keyword" class="btn btn-outline-secondary" @click="keyword = ''">
                        <i class="bi bi-x-lg"></i>
                    </button>

                    <button class="btn btn-primary" @click="handleSearchClick">
                        <i class="bi bi-search"></i>
                    </button>
                </div>
            </div>

            <!-- 表格 -->
            <table ref="tableRef" class="table table-dark table-striped table-bordered" style="width:100%"></table>

            <!-- 分頁 -->
            <PaginationBar v-if="pageInfo.totalPages > 1" :page="pageInfo.page" :totalPages="pageInfo.totalPages"
                @change="changePage" />
        </div>
    </div>
</template>

<style scoped>
.all-songs-bg {
    background: #1a1a1a;
    min-height: 100vh;
}

.table-wrapper {
    max-width: 1450px;
}

table.dataTable th,
table.dataTable td {
    width: auto !important;
}

.sorted-col {
    color: #4da3ff !important;
    font-weight: bold !important;
    background-color: rgba(80, 80, 80, 0.3) !important;
}
</style>