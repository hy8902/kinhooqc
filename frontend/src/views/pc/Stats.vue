<template>
  <div class="pc-stats">
    <div class="stats-header">
      <h2>📊 工时统计报表</h2>
      <div class="header-actions">
        <select v-model="year" class="month-select">
          <option v-for="y in [2024, 2025, 2026, 2027]" :key="y" :value="y">{{ y }}年</option>
        </select>
        <select v-model="month" class="month-select">
          <option v-for="m in 12" :key="m" :value="m">{{ m }}月</option>
        </select>
        <button class="btn-export" @click="exportData">📥 导出 CSV</button>
      </div>
    </div>

    <div class="stats-table-wrapper">
      <table class="stats-table">
        <thead>
          <tr>
            <th>排名</th>
            <th>姓名</th>
            <th>部门</th>
            <th>检验批次</th>
            <th>检验工时</th>
            <th>检验效率</th>
            <th>监控项</th>
            <th>监控工时</th>
            <th>其它项</th>
            <th>其它工时</th>
            <th>总工时</th>
            <th>工作天数</th>
            <th>日均</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="s in stats" :key="s.user_id">
            <td class="rank">{{ s.rank }}</td>
            <td><strong>{{ s.user_name }}</strong></td>
            <td>{{ s.department || '-' }}</td>
            <td>{{ s.test_batches }}</td>
            <td>{{ s.test_hours }}</td>
            <td><span class="eff">{{ s.test_efficiency }}</span></td>
            <td>{{ s.monitor_count }}</td>
            <td>{{ s.monitor_hours }}</td>
            <td>{{ s.other_count }}</td>
            <td>{{ s.other_hours }}</td>
            <td><strong>{{ s.total_hours }}</strong></td>
            <td>{{ s.work_days }}天</td>
            <td>{{ s.daily_avg }}</td>
          </tr>
          <tr v-if="stats.length === 0">
            <td colspan="13" class="empty">暂无统计数据</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="charts-row">
      <div class="chart-card">
        <h3>📈 月度趋势</h3>
        <div class="bar-chart" v-if="trend.length > 0">
          <div v-for="(t, i) in trend" :key="i" class="bar-item">
            <div class="bar bar-blue" :style="{ height: barHeight(t.total_hours) + '%' }">
              <span class="bar-value">{{ t.total_hours.toFixed(1) }}</span>
            </div>
            <div class="bar-label">{{ t.label.slice(-2) }}</div>
          </div>
        </div>
        <div v-else class="empty">暂无趋势数据</div>
      </div>

      <div class="chart-card">
        <h3>⬇️ 空缺提醒</h3>
        <div v-if="inactiveUsers.length > 0" class="inactive-list">
          <div v-for="u in inactiveUsers" :key="u.user_id" class="inactive-item">
            <span>{{ u.user_name }}</span>
            <span class="inactive-hours">本月 0h</span>
          </div>
        </div>
        <div v-else class="empty">本月所有人员均已登记</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { showFailToast } from 'vant'
import { workStatsApi } from '../../api'

const year = ref(new Date().getFullYear())
const month = ref(new Date().getMonth() + 1)
const stats = ref([])
const trend = ref([])

const inactiveUsers = ref([])

const barHeight = (h) => {
  const max = Math.max(...trend.value.map(t => t.total_hours), 1)
  return (h / max) * 100
}

const loadStats = async () => {
  try { stats.value = await workStatsApi.getMonthly({ year: year.value, month: month.value }) } catch { showFailToast('获取统计数据失败') }
  inactiveUsers.value = stats.value.filter(s => s.total_hours === 0)
}

const loadTrend = async () => {
  try { trend.value = await statsApi.getTrend({ months: 12 }) } catch {}
}

const exportData = () => {
  window.open(`/api/work-stats/export?year=${year.value}&month=${month.value}`)
}

watch([year, month], loadStats)

onMounted(() => { loadStats(); loadTrend() })
</script>

<style scoped>
.pc-stats { max-width: 1200px; }
.stats-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.stats-header h2 { margin: 0; font-size: 20px; }
.header-actions { display: flex; gap: 8px; align-items: center; }
.month-select { padding: 8px; border: 1px solid #d9d9d9; border-radius: 4px; font-size: 14px; }
.btn-export { padding: 8px 20px; background: #52c41a; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 14px; }
.btn-export:hover { background: #73d13d; }

.stats-table-wrapper { background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 24px; }
.stats-table { width: 100%; border-collapse: collapse; }
.stats-table th, .stats-table td { padding: 12px 16px; text-align: left; border-bottom: 1px solid #f0f0f0; font-size: 14px; }
.stats-table th { background: #fafafa; font-weight: 500; color: #666; }
.stats-table tbody tr:hover { background: #e6f7ff; }
.rank { font-weight: 600; color: #1890ff; }
.eff { color: #52c41a; font-weight: 500; }
.empty { color: #999; text-align: center; padding: 32px; }

.charts-row { display: flex; gap: 24px; }
.chart-card { flex: 1; background: white; border-radius: 8px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
.chart-card h3 { margin: 0 0 16px; font-size: 15px; }

.bar-chart { display: flex; align-items: flex-end; gap: 12px; height: 200px; padding-top: 16px; }
.bar-item { flex: 1; display: flex; flex-direction: column; align-items: center; height: 100%; }
.bar { width: 32px; border-radius: 4px 4px 0 0; min-height: 4px; transition: height 0.3s; position: relative; display: flex; align-items: flex-start; justify-content: center; }
.bar-blue { background: linear-gradient(to top, #1890ff, #40a9ff); }
.bar-value { font-size: 10px; color: white; margin-top: 3px; }
.bar-label { margin-top: 6px; font-size: 11px; color: #666; }

.inactive-list { }
.inactive-item { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #f0f0f0; font-size: 14px; }
.inactive-item:last-child { border-bottom: none; }
.inactive-hours { color: #ff4d4f; font-weight: 500; }
</style>
