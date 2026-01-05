<script setup>
const props = defineProps({
    page: Number,
    totalPages: Number,
});

const emit = defineEmits(["change"]);

function go(p) {
    if (p >= 1 && p <= props.totalPages) emit("change", p);
}

function createPageList() {
    const pages = [];
    const { page, totalPages } = props;

    // 小於等於 7 頁 → 全顯示
    if (totalPages <= 7) {
        for (let p = 1; p <= totalPages; p++) pages.push(p);
        return pages;
    }

    // 固定要顯示的頁碼區間
    const start = Math.max(2, page - 3);
    const end = Math.min(totalPages - 1, page + 3);

    // 首頁
    pages.push(1);

    // 前省略（若 start > 2）
    if (start > 2) pages.push("...");

    // 中間可點頁碼
    for (let p = start; p <= end; p++) {
        pages.push(p);
    }

    // 後省略
    if (end < totalPages - 1) pages.push("...");

    // 末頁
    pages.push(totalPages);

    return pages;
}
</script>

<template>
    <nav class="pagination-wrapper">
        <ul class="pagination dark-pagination">
            <!-- Prev -->
            <li class="page-item" :class="{ disabled: page === 1 }" @click="go(page - 1)">
                <span class="page-link">‹</span>
            </li>

            <!-- 頁碼 + 省略 -->
            <li v-for="p in createPageList()" :key="p + '-pg'" class="page-item"
                :class="{ active: p === page, disabled: p === '...' }" @click="p !== '...' && go(p)">
                <span class="page-link">{{ p }}</span>
            </li>

            <!-- Next -->
            <li class="page-item" :class="{ disabled: page === totalPages }" @click="go(page + 1)">
                <span class="page-link">›</span>
            </li>
        </ul>
    </nav>
</template>

<style scoped>
.pagination-wrapper {
    display: flex;
    justify-content: center;
    margin-top: 20px;
}

.dark-pagination .page-item .page-link {
    background: #2a2a2a;
    border: 1px solid #444;
    color: #ccc;
    padding: 6px 12px;
    cursor: pointer;
}

.dark-pagination .page-item.active .page-link {
    background: #0d6efd;
    border-color: #0d6efd;
    color: white;
}

.dark-pagination .page-item.disabled .page-link {
    opacity: 0.4;
    cursor: default;
}
</style>
