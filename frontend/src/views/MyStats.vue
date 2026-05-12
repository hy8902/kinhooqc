<template>
  <div class="stats-container">
    <van-nav-bar title="我的工时统计" left-arrow @click-left="router.push('/')" />
    
    <van-tabs v-model:active="activeTab">
      <van-tab title="月度汇总">
        <van-cell-group inset>
          <van-cell title="检验批次" :value="`${summary.total_batches || 0} 批`" />
          <van-cell title="检验工时" :value="`${summary.test_hours || 0} h`" />
          <van-cell title="其它工作" :value="`${summary.other_hours || 0} h`" />
          <van-cell title="总计" :value="`${summary.total_hours || 0} h`" />
        </van-cell-group>
      </van-tab>
      
      <van-tab title="记录明细">
        <van-list>
          <van-cell v-for="record in records" :key="record.id" :title="`${record.product_name} - ${record.test_item_name}`" :value="`${record.batch_count}批`" :label="`工时: ${record.work_hours}h`" />
        </van-list>
      </van-tab>
    </van-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showFailToast } from 'vant'
import { recordsApi } from '../api'

const router = useRouter()
const activeTab = ref(0)
const summary = ref({})
const records = ref([])

onMounted(async () => {
  try {
    const today = new Date()
    summary.value = await recordsApi.getMySummary({ year: today.getFullYear(), month: today.getMonth() + 1 })
    const startDate = new Date(today.getFullYear(), today.getMonth(), 1).toISOString().split('T')[0]
    records.value = await recordsApi.getMyRecords({ start_date: startDate })
  } catch (e) { showFailToast('获取数据失败') }
})
</script>

<style scoped>
.stats-container { min-height: 100vh; background: #f5f5f5; }
</style>
