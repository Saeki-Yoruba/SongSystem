<template>
    <div class="modal fade" tabindex="-1" ref="modalRef">
        <div class="modal-dialog modal-lg modal-dialog-centered">
            <div class="modal-content modal-dark">

                <!-- Header -->
                <div class="modal-header">
                    <h5 class="modal-title">編輯歌曲</h5>
                    <button class="btn-close btn-close-white" @click="close"></button>
                </div>

                <!-- Body -->
                <div class="modal-body">

                    <!-- 年份 -->
                    <div class="mb-3">
                        <label class="form-label text-light">年份</label>
                        <input type="number" class="form-control form-control-dark" v-model="local.year" />
                    </div>

                    <!-- 影片連結 -->
                    <div class="mb-3">
                        <label class="form-label text-light">影片連結</label>
                        <input class="form-control form-control-dark" v-model="local.link" />
                    </div>

                    <!-- 備註 -->
                    <div class="mb-3">
                        <label class="form-label text-light">備註</label>
                        <textarea class="form-control form-control-dark" rows="2" v-model="local.note"></textarea>
                    </div>

                    <!-- 歌手搜尋 -->
                    <div class="mb-3">
                        <label class="form-label text-light">歌手</label>

                        <!-- 搜尋框 -->
                        <input class="form-control form-control-dark mb-2" placeholder="搜尋歌手（忽略大小寫）..."
                            v-model="singerSearch" />

                        <!-- Dropdown (Bootstrap list-group) -->
                        <div class="list-group singer-list" v-if="filteredSingers.length">
                            <button v-for="s in filteredSingers" :key="s.id" type="button"
                                class="list-group-item list-group-item-action list-group-item-dark"
                                @click="addSinger(s)">
                                {{ s.name }}
                            </button>
                        </div>

                        <!-- 已選歌手 -->
                        <div class="mt-2">
                            <span v-for="s in local.singers_detail" :key="s.id"
                                class="badge bg-primary me-2 d-inline-flex align-items-center">
                                {{ s.name }}
                                <button class="btn btn-sm btn-close btn-close-white ms-2"
                                    @click="removeSinger(s.id)"></button>
                            </span>
                        </div>
                    </div>

                    <!-- Tags -->
                    <div class="mb-3">
                        <label class="form-label text-light">標籤（歌曲 Tag）</label>

                        <div class="row row-cols-5 g-2">
                            <div v-for="t in tags" :key="t.id" class="col">
                                <div class="form-check">
                                    <input class="form-check-input" type="checkbox" :value="t.id" v-model="local.tags"
                                        :id="'tag-' + t.id" />
                                    <label class="form-check-label ms-1" :class="tagColor(t)" :for="'tag-' + t.id">
                                        {{ t.name }}
                                    </label>
                                </div>
                            </div>
                        </div>
                    </div>

                </div>

                <!-- Footer -->
                <div class="modal-footer">
                    <button class="btn btn-secondary" @click="close">取消</button>
                    <button class="btn btn-primary" @click="saveEdit">儲存變更</button>
                </div>

            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, watch, onMounted, nextTick, computed } from "vue";
import { Modal } from "bootstrap";
import { updateSong } from "../api/songs.js";
import { getAllSingers } from "../api/singers.js";
import { getSongTags } from "../api/tags.js";
import { showToast } from "../utils/toast.js";

const props = defineProps({
    show: Boolean,
    song: Object
});
const emit = defineEmits(["update:show", "updated"]);

const modalRef = ref(null);
let modalInstance = null;

/* ------------------------------------------
   Local editable song copy
------------------------------------------ */
const local = ref({
    note: "",
    link: "",
    year: "",
    singers: [],
    singers_detail: [],
    tags: []
});

watch(
    () => props.song,
    (s) => {
        if (!s) return;
        local.value = {
            note: s.note || "",
            link: s.link || "",
            year: s.year || null,
            singers: [...(s.singers || [])],
            singers_detail: [...(s.singers_detail || [])],
            tags: (s.tags || []).map(t => Number(t))
        };
    },
    { immediate: true }
);

/* ------------------------------------------
   Modal show/hide — controlled by parent (v-model)
------------------------------------------ */
watch(
    () => props.show,
    async (val) => {
        await nextTick();
        if (!modalInstance) return;
        val ? modalInstance.show() : modalInstance.hide();
    }
);

onMounted(() => {
    modalInstance = new Modal(modalRef.value);
});

/* ------------------------------------------
   Save
------------------------------------------ */
async function saveEdit() {
    try {
        await updateSong(props.song.id, {
            note: local.value.note,
            link: local.value.link,
            year: local.value.year,
            singers: local.value.singers,
            tags: local.value.tags
        });

        close();
        showToast("歌曲更新成功！");
        emit("updated");

    } catch (err) {
        showToast("更新失敗", "error");
    }
}

/* ------------------------------------------
   Close Modal
------------------------------------------ */
function close() {
    emit("update:show", false);
}

/* ------------------------------------------
   Singers
------------------------------------------ */
const singers = ref([]);
const tags = ref([]);

(async () => {
    singers.value = await getAllSingers();
    tags.value = await getSongTags();

    tags.value.sort((a, b) => {
        // energy 由高到低
        if (a.energy !== b.energy) {
            return b.energy - a.energy;
        }

        // energy 一樣 → 依名稱排序
        return a.name.localeCompare(b.name);
    });
})();


const singerSearch = ref("");

/* 忽略大小寫搜尋 */
const filteredSingers = computed(() => {
    if (!singerSearch.value) return singers.value;

    const q = singerSearch.value.toLowerCase();

    return singers.value.filter(s =>
        s.name.toLowerCase().includes(q)
    );
});

function addSinger(s) {
    if (!local.value.singers.includes(s.id)) {
        local.value.singers.push(s.id);
        local.value.singers_detail.push(s);
    }
}

function removeSinger(id) {
    local.value.singers = local.value.singers.filter(x => x !== id);
    local.value.singers_detail = local.value.singers_detail.filter(x => x.id !== id);
}

/* tag 顯示顏色調整 */
function tagColor(t) {
    if (t.energy > 0) return "tag-orange";
    if (t.energy < 0) return "tag-blue";
    return "tag-white";
}
</script>

<style scoped>
/* 深色 modal */
.modal-dark {
    background: #232323;
    color: #fff;
    border: 1px solid #444;
}

/* 深色 input */
.form-control-dark {
    background: #333;
    color: #fff;
    border: 1px solid #555;
}

.form-control-dark:focus {
    background: #3c3c3c;
    border-color: #0d6efd;
    color: #fff;
}

.form-check-input {
    accent-color: #0d6efd !important;
    background-color: #1f1f1f !important;
    border-color: #777 !important;
}

.form-check-input:checked {
    background-color: #0d6efd !important;
    border-color: #0d6efd !important;
}

/* 歌手 list */
.singer-list {
    max-height: 180px;
    overflow-y: auto;
}

/* tag 顯示顏色調整 */
.tag-orange {
    color: #ff7113 !important;
}

.tag-white {
    color: #ffffff !important;
}

.tag-blue {
    color: #64b5f6 !important;
}

/* Bootstrap dark list items */
.list-group-item-dark {
    background: #2a2a2a;
    color: #eee;
    border: 1px solid #444;
}

.list-group-item-dark:hover {
    background: #3a3a3a;
}

/* 調整關閉按鈕在 badge 裡更明顯 */
.btn-close-white {
    filter: invert(1);
    width: 0.7em;
    height: 0.7em;
}
</style>
