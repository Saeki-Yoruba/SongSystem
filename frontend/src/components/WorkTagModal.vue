<script setup>
import { ref, watch } from "vue";

const props = defineProps({
    show: Boolean,
    workTags: Array,     // 所有可選標籤
    selected: Array      // 目前選中的 tag id
});

const emit = defineEmits(["close", "save"]);

const localSelected = ref([]);

// 父層更新 → 更新 local
watch(
    () => props.selected,
    (v) => {
        localSelected.value = [...v];
    },
    { immediate: true }
);

function toggleTag(id) {
    if (localSelected.value.includes(id)) {
        localSelected.value = localSelected.value.filter(t => t !== id);
    } else {
        localSelected.value.push(id);
    }
}

function save() {
    emit("save", localSelected.value);
}
</script>

<template>
    <div v-if="show" class="modal-mask">
        <div class="modal-container">
            <h4 class="mb-3">作品標籤</h4>

            <div class="tag-list">
                <label v-for="tag in workTags" :key="tag.id" class="tag-item">
                    <input type="checkbox" :value="tag.id" :checked="localSelected.includes(tag.id)"
                        @change="toggleTag(tag.id)" />
                    <span>{{ tag.name }}</span>
                </label>
            </div>

            <div class="text-end mt-3">
                <button class="btn btn-secondary me-2" @click="$emit('close')">
                    取消
                </button>
                <button class="btn btn-primary" @click="save">
                    儲存
                </button>
            </div>
        </div>
    </div>
</template>

<style>
/* --- Modal 背景遮罩 --- */
.modal-mask {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.55);
    backdrop-filter: blur(4px);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 2000;
}

/* --- Modal 主體 --- */
.modal-container {
    width: 600px;
    background: #1f1f1f;
    /* 深色面板 */
    color: #e9e9e9;
    padding: 24px;
    border-radius: 14px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.06);
}

/* 標題 */
.modal-container h4 {
    color: #ffffff;
    font-weight: 600;
    letter-spacing: 0.5px;
}

/* 標籤區塊 */
.tag-list {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px 18px;
    max-height: 500px;
    overflow-y: auto;
    padding-right: 8px;
}

/* 滾動條微調 */
.tag-list::-webkit-scrollbar {
    width: 6px;
}

.tag-list::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.2);
    border-radius: 3px;
}

/* checkbox */
.tag-item input[type="checkbox"] {
    width: 17px;
    height: 17px;
    margin-right: 6px;
    accent-color: #0d6efd;
}

/* label row */
.tag-item {
    display: flex;
    align-items: center;
    font-size: 15px;
    cursor: pointer;
    user-select: none;
}

.tag-item:hover span {
    color: #ffffff;
}

/* 按鈕區 */
.modal-container .btn {
    padding: 6px 14px;
}
</style>
