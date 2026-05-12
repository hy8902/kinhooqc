<template>
  <div class="pc-dashboard">
    <div class="stat-cards">
      <div class="stat-card">
        <div class="stat-label">检验批次</div>
        <div class="stat-value">{{ summary.total_batches || 0 }}</div>
        <div class="stat-unit">批</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">其它工作</div>
        <div class="stat-value">{{ otherCount || 0 }}</div>
        <div class="stat-unit">项</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">本月工时</div>
        <div class="stat-value">{{ summary.total_hours || 0 }}</div>
        <div class="stat-unit">小时</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">本月统计人数</div>
        <div class="stat-value">{{ userCount || '-' }}</div>
        <div class="stat-unit">人</div>
      </div>
    </div>

    <div class="quick-entry">
      <h3>📝 今日快捷登记</h3>
      <div class="entry-row header-row">
        <span class="col-product">检品</span>
        <span class="col-item">检验项目</span>
        <span class="col-batch">批次数量</span>
        <span class="col-action"></span>
      </div>
      <div class="entry-row" v-for="(row, i) in quickRows" :key="i">
        <select class="col-product" v-model="row.productId" @change="loadItems(i)">
          <option value="">- 选择检品 -</option>
          <option v-for="p in products" :key="p.id" :value="p.id">{{ p.name }}</option>
        </select>
        <select class="col-item" v-model="row.itemId">
          <option value="">- 选择项目 -</option>
          <option v-for="ti in row.testItems" :key="ti.id" :value="ti.id">{{ ti.item_name }}</option>
        </select>
        <input class="col-batch" type="number" v-model.number="row.batchCount" placeholder="数量" min="1" />
        <button class="btn-remove" @click="quickRows.splice(i, 1)">✕</button>
      </div>
      <div class="entry-actions">
        <button class="btn-add" @click="addRow">+ 添加一行</button>
        <span class="preview">预估工时: <strong>{{ previewHours }}</strong> 小时</span>
        <button class="btn-submit" @click="quickSubmit">提交</button>
      </div>
    </div>

    <div class="trend-section">
      <h3>📈 月度工时趋势</h3>
      <div class="bar-chart" v-if="trend.length > 0">
        <div v-for="(t, i) in trend" :key="i" class="bar-item">
          <div class="bar" :style="{ height: barHeight(t.total_hours) + '%' }">
            <span class="bar-value">{{ t.total_hours.toFixed(1) }}</span>
          </div>
          <div class="bar-label">{{ t.label }}</div>
        </div>
      </div>
      <div v-else class="empty-hint">暂无趋势数据</div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { recordsApi, statsApi, workRecordApi } from '../../api'
import { showSuccessToast, showFailToast } from 'vant'
import PinyinSearch from '../../components/PinyinSearch.vue'

const summary = ref({})
const otherCount = ref(0)
const userCount = ref(0)
const products = ref([])
const trend = ref([])
const quickRows = ref([])

const addRow = () => quickRows.value.push({ productId: '', itemId: '', batchCount: 1, testItems: [] })

const onQuickProductSelect = (i, productId) => {
  quickRows.value[i].productId = productId
  loadItems(i)
}

const loadItems = async (index) => {
  const row = quickRows.value[index]
  if (!row.productId) return
  try { row.testItems = await recordsApi.getProductItems(row.productId) } catch { row.testItems = [] }
}

const previewHours = computed(() => {
  let total = 0
  for (const row of quickRows.value) {
    if (row.itemId && row.productId) {
      const ti = row.testItems.find(t => t.id === row.itemId)
      if (ti) total += (ti.fixed_time + (row.batchCount || 1) * ti.unit_time) / 60
    }
  }
  return total.toFixed(1)
})

const barHeight = (h) => {
  const max = Math.max(...trend.value.map(t => t.total_hours), 1)
  return (h / max) * 100
}

const quickSubmit = async () => {
  const records = []
  for (const row of quickRows.value) {
    if (row.productId && row.itemId) {
      records.push({ product_id: row.productId, test_item_id: row.itemId, batch_count: row.batchCount || 1 })
    }
  }
  if (!records.length) { showFailToast('请至少填写一项'); return }
  try { await workRecordApi.create({ records }); showSuccessToast('提交成功'); quickRows.value = []; addRow(); loadData() }
  catch (e) { showFailToast('提交失败') }
}

const loadData = async () => {
  try { summary.value = await recordsApi.getMySummary({}) } catch {}
  try { trend.value = await statsApi.getTrend({ months: 6 }) } catch {}
  try { products.value = await recordsApi.getProducts() } catch {}
}

onMounted(() => { loadData(); addRow() })
</script>

<style scoped>
.pc-dashboard { max-width: 1200px; }
.stat-cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }
.stat-card { background: white; border-radius: 8px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
.stat-label { color: #666; font-size: 14px; }
.stat-value { font-size: 36px; font-weight: 700; color: #1890ff; margin: 8px 0; }
.stat-unit { color: #999; font-size: 12px; }

.quick-entry { background: white; border-radius: 8px; padding: 24px; margin-bottom: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
.quick-entry h3 { margin: 0 0 16px; font-size: 16px; }
.header-row { color: #999; font-size: 13px; margin-bottom: 8px; }
.entry-row { display: flex; gap: 12px; margin-bottom: 8px; align-items: center; }
.col-product { flex: 2; }
.col-item { flex: 2; }
.col-batch { flex: 1; }
.entry-row select { padding: 8px; border: 1px solid #d9d9d9; border-radius: 4px; font-size: 14px; }
.entry-row input { padding: 8px; border: 1px solid #d9d9d9; border-radius: 4px; width: 80px; }
.btn-remove { background: none; border: none; color: #ff4d4f; cursor: pointer; font-size: 18px; padding: 4px; }
.entry-actions { display: flex; align-items: center; gap: 12px; margin-top: 12px; padding-top: 12px; border-top: 1px solid #f0f0f0; }
.btn-add { padding: 6px 16px; background: white; border: 1px dashed #1890ff; color: #1890ff; border-radius: 4px; cursor: pointer; }
.btn-add:hover { background: #e6f7ff; }
.preview { color: #666; font-size: 13px; margin-left: auto; }
.btn-submit { padding: 8px 24px; background: #1890ff; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 14px; }
.btn-submit:hover { background: #40a9ff; }

.trend-section { background: white; border-radius: 8px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
.trend-section h3 { margin: 0 0 16px; font-size: 16px; }
.bar-chart { display: flex; align-items: flex-end; gap: 20px; height: 220px; padding-top: 20px; }
.bar-item { flex: 1; display: flex; flex-direction: column; align-items: center; height: 100%; }
.bar { width: 40px; background: linear-gradient(to top, #1890ff, #40a9ff); border-radius: 4px 4px 0 0; transition: height 0.3s; min-height: 4px; position: relative; display: flex; align-items: flex-start; justify-content: center; }
.bar-value { font-size: 11px; color: white; margin-top: 4px; }
.bar-label { margin-top: 8px; font-size: 12px; color: #666; }
.empty-hint { color: #999; text-align: center; padding: 40px; }
</style>
