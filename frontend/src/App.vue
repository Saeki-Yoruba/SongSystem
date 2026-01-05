<template>
  <div id="app">
    <Navbar />
    <router-view />
  </div>
</template>

<script setup>
import Navbar from "./components/Navbar.vue";
</script>

<style>
body {
  margin: 0;
  background-color: #1a1a1a;
  color: white;
  font-family: "Noto Sans JP", sans-serif;
}
</style>
