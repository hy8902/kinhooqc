<template>
  <div class="admin-layout">
    <van-nav-bar title="⚙️ 系统管理" left-arrow @click-left="router.push('/')" />
    
    <!-- 子导航标签 -->
    <div class="sub-nav">
      <router-link to="/pc/admin/users" class="sub-nav-item" active-class="active">👤 用户管理</router-link>
      <router-link to="/pc/admin/products" class="sub-nav-item" active-class="active">📦 品名管理</router-link>
    </div>
    
    <router-view />
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
const router = useRouter()
</script>

<style scoped>
.admin-layout { min-height: 100vh; background: #f5f5f5; }
.sub-nav {
  display: flex;
  background: white;
  border-bottom: 1px solid #e8e8e8;
  position: sticky;
  top: 0;
  z-index: 10;
}
.sub-nav-item {
  flex: 1;
  text-align: center;
  padding: 12px 8px;
  font-size: 14px;
  color: #666;
  text-decoration: none;
  border-bottom: 2px solid transparent;
  transition: all 0.2s;
}
.sub-nav-item:hover { color: #1890ff; background: #f0f8ff; }
.sub-nav-item.active { color: #1890ff; border-bottom-color: #1890ff; font-weight: 500; }
</style>
