<template>
  <div class="work-table">
    <div class="toolbar">
      <h2>📋 工作量登记</h2>
      <span class="today">{{ todayStr }}</span>
    </div>

    <div class="table-wrapper">
      <table class="data-table">
        <thead>
          <tr>
            <th style="width: 90px">类型</th>
            <th style="width: 200px">品名</th>
            <th style="width: 200px">检验项目</th>
            <th style="width: 100px">批次数量</th>
            <th style="width: 100px">用时(h)</th>
            <th style="min-width: 120px">备注</th>
            <th style="width: 40px"></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, i) in rows" :key="i">
            <!-- 类型 -->
            <td>
              <select v-model="row.recordType" @change="onTypeChange(i)" class="type-select">
                <option value="test">检验</option>
                <option value="monitor">监控</option>
                <option value="other">其它</option>
              </select>
            </td>
            <!-- 品名 -->
            <td>
              <PinyinSearch v-if="row.recordType === 'test'" :items="products" :modelValue="row.productId" @update:modelValue="val => onProductSelect(i, val)" />
              <input v-else v-model="row.productName" placeholder="输入品名" class="cell-input" />
            </td>
            <!-- 项目 -->
            <td>
              <select v-if="row.recordType === 'test' && row.testItems.length > 0" v-model="row.itemName" class="cell-select">
                <option value="">- 选择项目 -</option>
                <option v-for="ti in row.testItems" :key="ti.id" :value="ti.item_name">{{ ti.item_name }}</option>
              </select>
              <input v-else v-model="row.itemName" placeholder="输入项目" class="cell-input" />
            </td>
            <!-- 批次 -->
            <td>
              <input v-if="row.recordType !== 'other'" type="number" v-model.number="row.batchCount" min="0" class="cell-input center" />
            </td>
            <!-- 用时 -->
            <td>
              <input type="number" v-model.number="row.workHours" step="0.5" min="0" class="cell-input center" />
            </td>
            <!-- 备注 -->
            <td>
              <input v-model="row.description" placeholder="备注" class="cell-input" />
            </td>
            <!-- 删除 -->
            <td>
              <button class="btn-del" @click="removeRow(i)" v-if="rows.length > 1">✕</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="bottom-bar">
      <button class="btn-add-row" @click="addRow">+ 添加行</button>
      <div class="summary-bar">
        <span>共 <strong>{{ rows.length }}</strong> 项</span>
        <span>检验 <strong>{{ summary.testCount }}</strong> 项 / <strong>{{ summary.testBatches }}</strong> 批</span>
        <span>监控 <strong>{{ summary.monitorCount }}</strong> 项</span>
        <span>其它 <strong>{{ summary.otherCount }}</strong> 项</span>
        <span>总工时 <strong class="total-hours">{{ summary.totalHours.toFixed(2) }}</strong> h</span>
        <button class="btn-submit" @click="onSubmit" :disabled="submitting">{{ submitting ? '提交中...' : '提交' }}</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { showSuccessToast, showFailToast } from 'vant'
import { workRecordApi, recordsApi } from '../../api'
import PinyinSearch from '../../components/PinyinSearch.vue'

const rows = ref([])
const products = ref([])
const submitting = ref(false)

const todayStr = new Date().toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' })

const summary = computed(() => {
  let testCount = 0, testBatches = 0, monitorCount = 0, otherCount = 0, totalHours = 0
  for (const r of rows.value) {
    if (r.recordType === 'test') { testCount++; testBatches += r.batchCount || 0 }
    else if (r.recordType === 'monitor') monitorCount++
    else otherCount++
    totalHours += r.workHours || 0
  }
  return { testCount, testBatches, monitorCount, otherCount, totalHours }
})

const createRow = () => ({
  recordType: 'test',
  productId: '',
  productName: '',
  itemName: '',
  batchCount: 1,
  workHours: 0,
  description: '',
  testItems: []
})

const addRow = () => rows.value.push(createRow())
const removeRow = (i) => rows.value.splice(i, 1)

const onTypeChange = (i) => {
  const row = rows.value[i]
  row.productId = ''
  row.productName = ''
  row.itemName = ''
  row.batchCount = row.recordType === 'other' ? 0 : 1
  row.testItems = []
  if (!row.workHours) row.workHours = 0
}

const onProductSelect = async (i, productId) => {
  const row = rows.value[i]
  row.productId = productId
  if (!productId) { row.testItems = []; row.itemName = ''; return }
  try { row.testItems = await recordsApi.getProductItems(productId) } catch { row.testItems = [] }
  row.itemName = ''
}



const onSubmit = async () => {
  const records = []
  for (const r of rows.value) {
    if (r.recordType === 'test' && (!r.productId || !r.itemName)) continue
    if ((r.recordType === 'monitor' || r.recordType === 'other') && !r.itemName) continue

    records.push({
      record_type: r.recordType,
      product_id: r.productId || null,
      product_name: r.productName || null,
      item_name: r.itemName,
      batch_count: r.batchCount || 0,
      work_hours: r.workHours || 0,
      description: r.description || null
    })
  }

  if (!records.length) { showFailToast('请至少填写一项'); return }

  submitting.value = true
  try {
    await workRecordApi.create({ records })
    showSuccessToast(`提交成功，共 ${records.length} 项`)
    rows.value = [createRow()]
  } catch (e) {
    showFailToast(e.response?.data?.detail || '提交失败')
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  try { products.value = await recordsApi.getProducts() } catch {}
  if (rows.value.length === 0) rows.value.push(createRow())
})
</script>

<style scoped>
.work-table { max-width: 1200px; font-size: 14px; }
.toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.toolbar h2 { margin: 0; font-size: 20px; }
.today { color: #999; font-size: 14px; }
.table-wrapper { background: white; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); overflow-x: auto; }
.data-table { width: 100%; border-collapse: collapse; border-radius: 8px; overflow: hidden; }
.data-table th { background: #fafafa; padding: 10px 12px; text-align: left; font-weight: 500; color: #666; border-bottom: 2px solid #e8e8e8; font-size: 13px; white-space: nowrap; }
.data-table td { padding: 6px 8px; border-bottom: 1px solid #f0f0f0; vertical-align: middle; }
.data-table td { padding: 6px 8px; border-bottom: 1px solid #f0f0f0; vertical-align: middle; }
.data-table tbody tr:hover { background: #fafbff; }
.type-select { padding: 6px 8px; border: 1px solid #d9d9d9; border-radius: 4px; font-size: 13px; width: 100%; }
.cell-select { padding: 6px 8px; border: 1px solid #d9d9d9; border-radius: 4px; font-size: 13px; width: 100%; }
.cell-input { padding: 6px 8px; border: 1px solid #d9d9d9; border-radius: 4px; font-size: 13px; width: calc(100% - 16px); }
.cell-input.center { text-align: center; }
.auto-hours { display: block; text-align: center; color: #52c41a; font-weight: 500; padding: 6px; }
.tag-auto { display: inline-block; padding: 2px 8px; background: #f6ffed; color: #52c41a; border-radius: 4px; font-size: 12px; }
.tag-manual { display: inline-block; padding: 2px 8px; background: #fff7e6; color: #fa8c16; border-radius: 4px; font-size: 12px; }
.btn-del { background: none; border: none; color: #ff4d4f; cursor: pointer; font-size: 16px; padding: 4px 8px; }
.bottom-bar { display: flex; align-items: center; gap: 16px; margin-top: 12px; padding: 12px 0; }
.btn-add-row { padding: 8px 20px; background: white; border: 1px dashed #1890ff; color: #1890ff; border-radius: 4px; cursor: pointer; font-size: 14px; }
.btn-add-row:hover { background: #e6f7ff; }
.summary-bar { display: flex; align-items: center; gap: 16px; margin-left: auto; color: #666; font-size: 13px; }
.summary-bar strong { color: #333; }
.total-hours { color: #1890ff; font-size: 16px; }
.btn-submit { padding: 10px 32px; background: #1890ff; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 14px; }
.btn-submit:hover:not(:disabled) { background: #40a9ff; }
.btn-submit:disabled { opacity: 0.6; cursor: not-allowed; }
</style>
