<template>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark px-3">
        <div class="container-fluid">

            <!-- Brand -->
            <router-link to="/" class="navbar-brand">首頁</router-link>

            <!-- Toggle button (手機版漢堡選單) -->
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>

            <!-- Menu items -->
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav ms-auto">

                    <li class="nav-item">
                        <router-link to="/recommend" class="nav-link">歌曲推薦</router-link>
                    </li>

                    <li class="nav-item">
                        <router-link to="/songs" class="nav-link">歌曲一覽</router-link>
                    </li>

                    <li class="nav-item">
                        <router-link to="/producers" class="nav-link">作者一覽</router-link>
                    </li>

                    <li class="nav-item">
                        <router-link to="/events" class="nav-link">活動一覽</router-link>
                    </li>

                    <li class="nav-item">
                        <router-link to="/tags" class="nav-link">標籤一覽</router-link>
                    </li>

                    <li class="nav-item">
                        <router-link to="/works" class="nav-link">作品標籤管理</router-link>
                    </li>

                </ul>
            </div>

        </div>
    </nav>
</template>

<script setup>
</script>

<style scoped>
.nav-link.router-link-active {
    color: #fff;
    font-weight: 600;
}
</style>
