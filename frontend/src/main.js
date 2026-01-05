import { createApp } from "vue";
import App from "./App.vue";
import { createRouter, createWebHistory } from "vue-router";

import "bootstrap/dist/css/bootstrap.min.css";
import "bootstrap/dist/js/bootstrap.bundle.min.js";

import "datatables.net-bs5/css/dataTables.bootstrap5.min.css";
import "./assets/global-dark.css";
import "./assets/datatable-dark.css";

import HomePage from "./pages/HomePage.vue";
import RecommendPage from "./pages/RecommendPage.vue";
import SongDetailPage from "./pages/SongDetailPage.vue";
import ProducerSongsPage from "./pages/ProducerSongsPage.vue";
import ProducerListPage from "./pages/ProducerListPage.vue";
import AllSongsTablePage from "./pages/AllSongsTablePage.vue";
import EventListPage from "./pages/EventListPage.vue";
import SeriesSongsPage from "./pages/SeriesSongsPage.vue";
import WorkTagManagePage from "./pages/WorkTagManagePage.vue";
import TagSongs from "./pages/TagSongs.vue";
import TagsPage from "./pages/TagsPage.vue";

const routes = [
    { path: "/", component: HomePage },
    { path: "/recommend", component: RecommendPage },
    { path: "/song/:id", component: SongDetailPage },
    { path: "/producers", component: ProducerListPage },
    { path: "/producer/:id", component: ProducerSongsPage },
    { path: "/songs", component: AllSongsTablePage },
    { path: "/events", component: EventListPage },
    { path: "/series/:work_id", component: SeriesSongsPage },
    { path: "/works", component: WorkTagManagePage },
    { path: "/tags", component: TagsPage },
    { path: "/tags/:tag_id/songs", component: TagSongs }
];

const router = createRouter({
    history: createWebHistory(),
    routes,
});

createApp(App).use(router).mount("#app");
