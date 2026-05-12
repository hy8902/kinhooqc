<template>
  <div class="home-container">
    <van-nav-bar title="化验室工作量登记">
      <template #right>
        <van-icon name="setting-o" size="20" @click="goAdmin" v-if="isAdmin" />
        <van-icon name="logout" size="20" @click="logout" style="margin-left: 12px;" />
      </template>
    </van-nav-bar>
    
    <div class="user-info">
      <span>{{ userName }}</span>
      <span class="role-tag">{{ isAdmin ? '管理员' : '检验员' }}</span>
      <span class="date">{{ currentDate }}</span>
    </div>
    
    <van-grid :column-num="2" class="action-grid">
      <van-grid-item icon="edit" text="检验批次" @click="router.push('/record')" />
      <van-grid-item icon="plus" text="其它工作" @click="router.push('/other-work')" />
    </van-grid>
    
    <van-cell-group title="本月累计">
      <van-cell title="检验批次" :value="`${summary.total_batches || 0} 批`" />
      <van-cell title="检验工时" :value="`${summary.test_hours || 0} h`" />
      <van-cell title="其它工作" :value="`${summary.other_hours || 0} h`" />
      <van-cell title="总计" :value="`${summary.total_hours || 0} h`" is-link to="/my-stats" />
    </van-cell-group>
    
    <van-tabbar v-model="active" route>
      <van-tabbar-item to="/record" icon="edit">批次登记</van-tabbar-item>
      <van-tabbar-item to="/other-work" icon="plus">其它工作</van-tabbar-item>
      <van-tabbar-item to="/my-stats" icon="chart-trending-o">我的统计</van-tabbar-item>
    </van-tabbar>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { recordsApi } from '../api'
import { showFailToast } from 'vant'

const router = useRouter()
const userStore = useUserStore()

const active = ref(0)
const summary = ref({})

const userName = computed(() => userStore.userName)
const isAdmin = computed(() => userStore.isAdmin)

const currentDate = computed(() => {
  const d = new Date()
  return `${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日`
})

const logout = () => {
  userStore.logout()
  router.push('/login')
}

const goAdmin = () => {
  router.push('/admin/users')
}

onMounted(async () => {
  try {
    summary.value = await recordsApi.getMySummary({})
  } catch (e) {
    showFailToast('获取数据失败')
  }
})
</script>

<style scoped>
.home-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 60px;
}
.user-info {
  padding: 16px;
  background: white;
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
}
.role-tag {
  background: #1989fa;
  color: white;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}
.date {
  color: #969799;
  margin-left: auto;
}
.action-grid {
  margin: 16px 0;
}
</style>
