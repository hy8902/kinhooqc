<template>
  <div class="record-container">
    <van-nav-bar title="检验批次登记" left-arrow @click-left="router.push('/')" />
    
    <div v-for="(item, index) in productList" :key="index" class="product-card">
      <van-cell-group inset>
        <van-field label="检品类型" :value="item.category" readonly />
        <van-field label="品名" is-link :value="item.productName" placeholder="请选择检品" @click="showProductPicker(index)" />
      </van-cell-group>
      
      <van-cell-group inset title="检验项目">
        <van-checkbox-group v-model="item.selectedItems">
          <van-cell-group>
            <van-cell v-for="ti in item.testItems" :key="ti.id" clickable @click="toggleItem(index, ti.id)">
              <template #title>
                <van-checkbox :name="ti.id" @click.stop>{{ ti.item_name }}</van-checkbox>
              </template>
              <template #right-icon>
                <van-field v-if="item.selectedItems.includes(ti.id)" type="number" v-model="item.batchCounts[ti.id]" placeholder="批次" style="width: 80px;" @click.stop />
              </template>
            </van-cell>
          </van-cell-group>
        </van-checkbox-group>
      </van-cell-group>
      
      <div class="card-actions">
        <van-button size="small" type="danger" @click="removeProduct(index)">删除</van-button>
      </div>
    </div>
    
    <div class="add-product">
      <van-button icon="plus" type="primary" block @click="addProduct">添加检品</van-button>
    </div>
    
    <van-submit-bar :disabled="!canSubmit" button-text="确认提交" @submit="onSubmit" />
    
    <van-popup v-model:show="showPicker" position="bottom">
      <van-picker :columns="productColumns" @confirm="onProductConfirm" @cancel="showPicker = false" />
    </van-popup>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showSuccessToast, showFailToast } from 'vant'
import { recordsApi } from '../api'

const router = useRouter()
const productList = ref([])
const products = ref([])
const showPicker = ref(false)
const currentEditIndex = ref(-1)

const productColumns = computed(() => products.value.map(p => ({ text: p.name, value: p.id })))
const canSubmit = computed(() => productList.value.some(p => p.selectedItems.length > 0))

const addProduct = () => {
  productList.value.push({ category: '原料', productId: null, productName: '', testItems: [], selectedItems: [], batchCounts: {} })
}

const removeProduct = (index) => productList.value.splice(index, 1)

const showProductPicker = async (index) => {
  currentEditIndex.value = index
  if (products.value.length === 0) {
    try { products.value = await recordsApi.getProducts() } catch (e) { showFailToast('获取检品列表失败'); return }
  }
  showPicker.value = true
}

const onProductConfirm = async ({ selectedValues }) => {
  const product = products.value.find(p => p.id === selectedValues[0])
  const index = currentEditIndex.value
  productList.value[index].productId = product.id
  productList.value[index].productName = product.name
  productList.value[index].category = product.category
  try { productList.value[index].testItems = await recordsApi.getProductItems(product.id) } catch (e) { showFailToast('获取检验项目失败') }
  showPicker.value = false
}

const toggleItem = (index, itemId) => {
  const list = productList.value[index]
  const idx = list.selectedItems.indexOf(itemId)
  if (idx > -1) { list.selectedItems.splice(idx, 1); delete list.batchCounts[itemId] }
  else { list.selectedItems.push(itemId); list.batchCounts[itemId] = 1 }
}

const onSubmit = async () => {
  const records = []
  for (const p of productList.value) {
    if (!p.productId) continue
    for (const itemId of p.selectedItems) {
      records.push({ product_id: p.productId, test_item_id: itemId, batch_count: parseInt(p.batchCounts[itemId]) || 1 })
    }
  }
  if (records.length === 0) { showFailToast('请至少选择一项'); return }
  try { await recordsApi.createRecords({ records }); showSuccessToast('提交成功'); router.push('/') } catch (e) { showFailToast(e.response?.data?.detail || '提交失败') }
}

onMounted(() => { if (productList.value.length === 0) addProduct() })
</script>

<style scoped>
.record-container { min-height: 100vh; background: #f5f5f5; padding-bottom: 70px; }
.product-card { margin: 16px 0; }
.card-actions { padding: 12px 16px; text-align: right; }
.add-product { padding: 16px; }
</style>
