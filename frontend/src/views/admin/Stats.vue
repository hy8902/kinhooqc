<template>
  <div class="stats-page">
    <van-tabs v-model:active="activeTab">
      <van-tab title="月度统计">
        <van-cell-group inset>
          <van-field label="月份" :value="`${year}年${month}月`" readonly is-link @click="showMonthPicker = true" />
        </van-cell-group>
        
        <van-cell-group inset style="margin-top: 16px;">
          <van-cell title="#" value="姓名 / 批次 / 工时" />
          <van-cell v-for="s in stats" :key="s.rank" :title="`#${s.rank}`" :value="`${s.user_name} / ${s.total_batches}批 / ${s.total_hours}h`" />
        </van-cell-group>
        
        <van-button type="primary" block style="margin: 0 16px 16px;" @click="exportData">导出 Excel</van-button>
      </van-tab>
      
      <van-tab title="趋势分析">
        <van-cell-group inset style="margin-top: 16px;">
          <van-cell title="趋势数据加载中..." v-if="trendData.length === 0" />
          <van-cell v-for="t in trendData" :key="t.label" :title="t.label" :value="`${t.total_hours}h / ${t.user_count}人`" />
        </van-cell-group>
      </van-tab>
    </van-tabs>
    
    <van-popup v-model:show="showMonthPicker" position="bottom">
      <van-picker :columns="monthColumns" @confirm="onMonthConfirm" @cancel="showMonthPicker = false" />
    </van-popup>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { showFailToast } from 'vant'
import { statsApi } from '../../api'

const activeTab = ref(0)
const stats = ref([])
const trendData = ref([])
const year = ref(new Date().getFullYear())
const month = ref(new Date().getMonth() + 1)
const showMonthPicker = ref(false)

const monthColumns = computed(() => {
  const years = []
  const currentYear = new Date().getFullYear()
  for (let y = currentYear; y >= currentYear - 2; y--) {
    for (let m = 12; m >= 1; m--) { years.push({ text: `${y}年${m}月`, value: { year: y, month: m } }) }
  }
  return years
})

const onMonthConfirm = ({ selectedValues }) => {
  const val = selectedValues[0].value
  year.value = val.year; month.value = val.month; showMonthPicker.value = false; loadStats()
}

const loadStats = async () => { try { stats.value = await statsApi.getMonthly({ year: year.value, month: month.value }) } catch (e) { showFailToast('获取统计数据失败') } }
const loadTrend = async () => { try { trendData.value = await statsApi.getTrend({ months: 12 }) } catch (e) { showFailToast('获取趋势数据失败') } }
const exportData = () => { window.open(`/api/stats/export?year=${year.value}&month=${month.value}`) }

onMounted(() => { loadStats(); loadTrend() })
</script>

<style scoped>
.stats-page { padding-bottom: 60px; }
</style>
