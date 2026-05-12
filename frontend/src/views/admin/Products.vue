<template>
  <div class="products-page">
    <!-- 分类筛选标签 -->
    <van-tabs v-model:active="activeCat" @change="onCategoryChange" animated>
      <van-tab title="全部" name="" />
      <van-tab v-for="c in categories" :key="c" :title="c" :name="c" />
    </van-tabs>

    <!-- 搜索栏（支持拼音首字母） -->
    <div class="search-bar">
      <van-search
        v-model="keyword"
        :placeholder="`搜索${activeCat || '全部'}检品（支持拼音首字母）`"
        @search="onSearch"
        clearable
      />
    </div>

    <!-- 统计标签 -->
    <div class="stat-bar" v-if="filteredProducts.length > 0">
      共 <strong>{{ filteredProducts.length }}</strong> 个检品
      <span class="stat-counts" v-if="activeCat">
        <span v-for="c in categoryCounts" :key="c.name">
          {{ c.name }}: {{ c.count }}
        </span>
      </span>
    </div>

    <!-- 检品列表（卡片式） -->
    <van-list>
      <van-cell
        v-for="p in filteredProducts"
        :key="p.id"
        :title="p.name"
        :label="p.code ? `编码: ${p.code}` : undefined"
        icon="label-o"
      >
        <template #right-icon>
          <van-tag :type="tagType(p.category)">{{ p.category }}</van-tag>
        </template>
        <template #extra>
          <van-icon name="edit" size="16" color="#1890ff" style="margin-left: 8px;" @click="editProduct(p)" />
          <van-icon name="delete" size="16" color="#ee0a24" style="margin-left: 8px;" @click="deleteProduct(p)" />
        </template>
      </van-cell>
    </van-list>

    <!-- 操作按钮 -->
    <div class="action-buttons">
      <van-button type="primary" icon="plus" block @click="showAdd = true">添加检品</van-button>
      <van-button icon="upgrade" block style="margin-top: 8px;" @click="showImport = true">批量导入</van-button>
    </div>

    <!-- 添加检品弹窗 -->
    <van-popup v-model:show="showAdd" position="bottom" style="height: 85%;">
      <van-nav-bar :title="editTarget ? '编辑检品' : '添加检品'" left-arrow @click-left="showAdd = false" />
      <van-form @submit="onSubmit" style="padding: 16px;">
        <van-field v-model="form.name" label="品名" placeholder="输入品名" :rules="[{ required: true, message: '品名不能为空' }]" />
        <van-field v-model="form.code" label="编码" placeholder="物料编码（可选）" />
        <van-field name="category" label="分类">
          <template #input>
            <van-picker
              :columns="categories"
              :default-index="categories.indexOf(form.category) || 0"
              @confirm="e => form.category = e.selectedValues[0]"
            />
          </template>
        </van-field>
        <div style="margin-top: 24px;">
          <van-button type="primary" block native-type="submit">保存</van-button>
        </div>
      </van-form>
    </van-popup>

    <!-- 导入数据弹窗 -->
    <van-popup v-model:show="showImport" position="bottom" style="height: 50%;">
      <van-nav-bar title="批量导入" left-arrow @click-left="showImport = false" />
      <van-tabs style="padding-top: 12px;">
        <van-tab title="导入检品(CSV)">
          <van-cell-group inset style="margin-top: 16px;">
            <van-field label="选择 CSV 文件">
              <template #input><input type="file" accept=".csv" @change="onFileSelect" /></template>
            </van-field>
            <van-cell><van-button type="primary" size="small" @click="importCsv">上传</van-button></van-cell>
          </van-cell-group>
        </van-tab>
        <van-tab title="导入工时(Excel)">
          <van-cell-group inset style="margin-top: 16px;">
            <van-field label="选择 Excel 文件">
              <template #input><input type="file" accept=".xlsx,.xls" @change="onExcelSelect" /></template>
            </van-field>
            <van-cell><van-button type="primary" size="small" @click="importExcel">上传</van-button></van-cell>
          </van-cell-group>
        </van-tab>
      </van-tabs>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { showSuccessToast, showFailToast } from 'vant'
import { adminApi } from '../../api'
import { pinyin } from 'pinyin-pro'

const products = ref([])
const keyword = ref('')
const activeCat = ref('')
const showAdd = ref(false)
const showImport = ref(false)
const editTarget = ref(null)
const selectedFile = ref(null)
const selectedExcel = ref(null)

const categories = ['原料', '辅料', '内包材', '外包材', '中间品', '成品', '外购产品', '制药用水', '工作对照品']

const form = ref({ name: '', code: '', category: '原料' })

// 拼音缓存
const pinyinCache = computed(() => {
  const cache = {}
  for (const p of products.value) {
    try {
      const initial = pinyin(p.name, { pattern: 'first', type: 'string' }).replace(/\s+/g, '').toLowerCase()
      const full = pinyin(p.name, { toneType: 'none', type: 'string' }).toLowerCase()
      cache[p.id] = { initial, full }
    } catch { cache[p.id] = { initial: '', full: '' } }
  }
  return cache
})

// 分类计数
const categoryCounts = computed(() => {
  const counts = {}
  for (const p of products.value) {
    counts[p.category] = (counts[p.category] || 0) + 1
  }
  return Object.entries(counts).map(([name, count]) => ({ name, count }))
})

// 过滤后的产品列表
const filteredProducts = computed(() => {
  let list = products.value
  if (activeCat.value) {
    list = list.filter(p => p.category === activeCat.value)
  }
  const q = keyword.value.trim().toLowerCase()
  if (!q) return list

  return list.filter(p => {
    // 品名匹配
    if (p.name.toLowerCase().includes(q)) return true
    // 编码匹配
    if (p.code && p.code.toLowerCase().includes(q)) return true
    // 拼音匹配
    const py = pinyinCache.value[p.id]
    if (py) {
      if (py.initial.includes(q)) return true
      if (py.full.includes(q)) return true
      const parts = q.split(/[\s,，]/).filter(Boolean)
      if (parts.length > 1 && parts.every(part => py.initial.includes(part))) return true
    }
    return false
  })
})

const tagType = (cat) => {
  const map = { '原料': '', '辅料': 'success', '内包材': 'warning', '外包材': 'warning', '中间品': 'primary', '成品': 'danger', '外购产品': '', '制药用水': 'info', '工作对照品': 'info' }
  return map[cat] || ''
}

const onCategoryChange = () => { keyword.value = '' }
const onSearch = () => {}

const editProduct = (p) => {
  editTarget.value = p
  form.value = { name: p.name, code: p.code || '', category: p.category }
  showAdd.value = true
}

const onSubmit = async () => {
  try {
    if (editTarget.value) {
      // 编辑模式：先删除旧记录再创建新记录
      await adminApi.updateProduct(editTarget.value.id, form.value)
      showSuccessToast('修改成功')
    } else {
      await adminApi.createProduct(form.value)
      showSuccessToast('添加成功')
    }
    showAdd.value = false
    editTarget.value = null
    loadProducts()
  } catch (e) { showFailToast(e.response?.data?.detail || '操作失败') }
}

const deleteProduct = async (p) => {
  const confirm = window.confirm(`确认删除「${p.name}」？`)
  if (!confirm) return
  try {
    await adminApi.deleteProduct(p.id)
    showSuccessToast('删除成功')
    loadProducts()
  } catch (e) { showFailToast('删除失败') }
}

const loadProducts = async () => {
  try { products.value = await adminApi.getProducts({}) } catch (e) { showFailToast('获取检品列表失败') }
}

const onFileSelect = (e) => { selectedFile.value = e.target.files[0] }
const onExcelSelect = (e) => { selectedExcel.value = e.target.files[0] }

const importCsv = async () => {
  if (!selectedFile.value) { showFailToast('请选择文件'); return }
  try { const res = await adminApi.importProducts(selectedFile.value); showSuccessToast(res.message); showImport.value = false; loadProducts() }
  catch (e) { showFailToast('导入失败') }
}

const importExcel = async () => {
  if (!selectedExcel.value) { showFailToast('请选择文件'); return }
  try { const res = await adminApi.importItemsExcel(selectedExcel.value); showSuccessToast(res.message); showImport.value = false }
  catch (e) { showFailToast('导入失败') }
}

onMounted(loadProducts)
</script>

<style scoped>
.products-page { padding-bottom: 100px; }
.search-bar { position: sticky; top: 0; z-index: 10; background: #f5f5f5; }
.stat-bar { padding: 8px 16px; font-size: 13px; color: #666; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.stat-bar strong { color: #333; }
.stat-counts { display: flex; gap: 8px; font-size: 12px; color: #999; }
.action-buttons { padding: 16px; }
</style>
