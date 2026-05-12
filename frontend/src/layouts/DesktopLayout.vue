<template>
  <div class="desktop-layout">
    <header class="top-bar">
      <div class="logo">QC 化验室工作量管理系统</div>
      <div class="user-area">
        <span class="user-name">{{ userName }}</span>
        <span class="role-badge">{{ isAdmin ? '管理员' : '检验员' }}</span>
        <button class="logout-btn" @click="logout">登出</button>
      </div>
    </header>
    <div class="layout-body">
      <nav class="sidebar">
        <router-link to="/pc" class="nav-item" active-class="active">📋 首页</router-link>
        <router-link to="/pc/work-record" class="nav-item" active-class="active">📝 工作量登记</router-link>
        <router-link to="/pc/stats" class="nav-item" active-class="active">📊 统计报表</router-link>
        <!-- 系统管理（展开子菜单） -->
        <div v-if="isAdmin" class="nav-group">
          <div class="nav-group-title" @click="adminExpanded = !adminExpanded">⚙️ 系统管理 <span class="arrow">{{ adminExpanded ? '▼' : '▶' }}</span></div>
          <div v-show="adminExpanded">
            <router-link to="/pc/admin/users" class="nav-item nav-sub" active-class="active">👤 用户管理</router-link>
            <router-link to="/pc/admin/products" class="nav-item nav-sub" active-class="active">📦 品名管理</router-link>
          </div>
        </div>
      </nav>
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

const userName = computed(() => userStore.userName)
const isAdmin = computed(() => userStore.isAdmin)
const adminExpanded = ref(true)

const logout = () => { userStore.logout(); router.push('/login') }
</script>

<style scoped>
.desktop-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #f0f2f5;
}
.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 56px;
  background: #001529;
  color: white;
  flex-shrink: 0;
}
.logo { font-size: 18px; font-weight: 600; }
.user-area { display: flex; align-items: center; gap: 12px; font-size: 14px; }
.role-badge { background: #1890ff; padding: 2px 8px; border-radius: 4px; font-size: 12px; }
.logout-btn {
  background: transparent; border: 1px solid rgba(255,255,255,0.3);
  color: white; padding: 4px 12px; border-radius: 4px; cursor: pointer;
}
.logout-btn:hover { background: rgba(255,255,255,0.1); }
.layout-body { display: flex; flex: 1; overflow: hidden; }
.sidebar {
  width: 200px; background: white;
  border-right: 1px solid #e8e8e8; padding: 8px 0; flex-shrink: 0;
  overflow-y: auto;
}
.nav-item {
  display: block; padding: 12px 24px; color: #333;
  text-decoration: none; font-size: 14px; transition: all 0.2s;
}
.nav-item:hover { background: #e6f7ff; color: #1890ff; }
.nav-item.active { background: #1890ff; color: white; font-weight: 500; }
.nav-admin { border-top: 1px solid #e8e8e8; margin-top: 8px; padding-top: 16px; }
.nav-group { border-top: 1px solid #e8e8e8; margin-top: 8px; }
.nav-group-title {
  display: block; padding: 12px 24px; color: #333;
  font-size: 14px; cursor: pointer; user-select: none;
}
.nav-group-title:hover { background: #e6f7ff; color: #1890ff; }
.nav-group-title .arrow { float: right; font-size: 10px; color: #999; }
.nav-sub { padding: 10px 24px 10px 44px !important; font-size: 13px !important; }
.content { flex: 1; padding: 24px; overflow-y: auto; }
</style>
