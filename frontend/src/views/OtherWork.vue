<template>
  <div class="other-work-container">
    <van-nav-bar title="其它工作登记" left-arrow @click-left="router.push('/')" />
    
    <van-cell-group inset title="工作类型">
      <van-radio-group v-model="form.workTypeId">
        <van-cell-group>
          <van-cell v-for="wt in workTypes" :key="wt.id" clickable @click="form.workTypeId = wt.id; form.customType = ''">
            <template #title><van-radio :name="wt.id">{{ wt.name }}</van-radio></template>
          </van-cell>
          <van-cell clickable @click="form.workTypeId = 'custom'">
            <template #title><van-radio name="custom">其他（自定义）</van-radio></template>
          </van-cell>
        </van-cell-group>
      </van-radio-group>
      <van-field v-if="form.workTypeId === 'custom'" v-model="form.customType" label="自定义类型" placeholder="请输入工作类型" style="margin-top: 10px;" />
    </van-cell-group>
    
    <van-cell-group inset title="工作详情">
      <van-field v-model="form.description" type="textarea" rows="3" placeholder="描述（可选）" />
      <van-field v-model="form.hours" type="number" label="工时（小时）" placeholder="请输入工时" />
    </van-cell-group>
    
    <div style="padding: 16px;">
      <van-button type="primary" block @click="onSubmit" :loading="loading">确认提交</van-button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showSuccessToast, showFailToast } from 'vant'
import { otherWorkApi } from '../api'

const router = useRouter()
const loading = ref(false)
const form = ref({ workTypeId: '', customType: '', description: '', hours: '' })
const workTypes = ref([])

const onSubmit = async () => {
  if (!form.value.workTypeId) { showFailToast('请选择工作类型'); return }
  if (form.value.workTypeId === 'custom' && !form.value.customType) { showFailToast('请输入自定义类型'); return }
  if (!form.value.hours || parseFloat(form.value.hours) <= 0) { showFailToast('请输入有效工时'); return }
  loading.value = true
  try {
    await otherWorkApi.create({ work_type_id: form.value.workTypeId === 'custom' ? null : form.value.workTypeId, work_type_name: form.value.workTypeId === 'custom' ? form.value.customType : null, description: form.value.description || null, hours: parseFloat(form.value.hours) })
    showSuccessToast('提交成功'); router.push('/')
  } catch (e) { showFailToast('提交失败') } finally { loading.value = false }
}

onMounted(async () => { try { workTypes.value = await otherWorkApi.getWorkTypes() } catch (e) { showFailToast('获取工作类型失败') } })
</script>

<style scoped>
.other-work-container { min-height: 100vh; background: #f5f5f5; }
</style>
