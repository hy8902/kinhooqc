<template>
  <!-- 登录页始终全屏(不套 DesktopLayout) -->
  <router-view v-if="isLoginPage || isMobile" />
  <DesktopLayout v-else />
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import DesktopLayout from './layouts/DesktopLayout.vue'

const route = useRoute()
const isMobile = ref(window.innerWidth < 768)
const isLoginPage = computed(() => route.path === '/login')

const onResize = () => { isMobile.value = window.innerWidth < 768 }
onMounted(() => window.addEventListener('resize', onResize))
onUnmounted(() => window.removeEventListener('resize', onResize))
</script>

<style>
body {
  margin: 0;
  padding: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: #f0f2f5;
}
</style>
