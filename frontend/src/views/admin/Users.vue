<template>
  <div class="users-page">
    <!-- 统计栏 -->
    <div class="stat-bar">
      <span>共 <strong>{{ users.length }}</strong> 人
        · 管理员 <strong class="admin-count">{{ adminCount }}</strong>
        · 检验员 <strong class="inspector-count">{{ inspectorCount }}</strong>
      </span>
    </div>

    <!-- 搜索 -->
    <van-search v-model="keyword" placeholder="搜索姓名、用户名" clearable />

    <!-- 用户列表 -->
    <van-cell-group inset>
      <van-list>
        <van-cell
          v-for="user in filteredUsers"
          :key="user.id"
        >
          <template #title>
            <span class="user-name">{{ user.real_name }}</span>
            <van-tag :type="user.role === 'admin' ? 'danger' : 'primary'" size="small" style="margin-left: 8px;">
              {{ user.role === 'admin' ? '管理员' : '检验员' }}
            </van-tag>
          </template>
          <template #label>
            <span class="user-info">{{ user.department }} · {{ user.username }}</span>
          </template>
          <template #right-icon>
            <van-icon name="edit" size="16" color="#1890ff" style="margin-left: 8px;" @click="editUser(user)" />
            <van-icon name="delete" size="16" color="#ee0a24" style="margin-left: 8px;" @click="deleteUser(user)" />
          </template>
        </van-cell>
        <van-cell v-if="filteredUsers.length === 0">
          <template #title><span style="color:#999;">无匹配用户</span></template>
        </van-cell>
      </van-list>
    </van-cell-group>

    <van-button type="primary" icon="plus" block style="margin: 16px;" @click="showAdd = true">添加用户</van-button>

    <!-- 添加/编辑用户弹窗 -->
    <van-popup v-model:show="showAdd" position="bottom" style="height: 85%;">
      <van-nav-bar :title="editTarget ? '编辑用户' : '添加用户'" left-arrow @click-left="showAdd = false" />
      <van-form @submit="onSubmit" style="padding: 16px;">
        <van-field v-model="form.username" label="用户名" placeholder="登录用户名" :rules="[{ required: true, message: '请输入用户名' }]" :disabled="!!editTarget" />
        <van-field v-model="form.password" :type="editTarget ? 'text' : 'password'" :label="editTarget ? '新密码（留空不修改）' : '密码'" placeholder="密码" :rules="editTarget ? [] : [{ required: true, message: '请输入密码' }]" />
        <van-field v-model="form.real_name" label="姓名" placeholder="真实姓名" :rules="[{ required: true, message: '请输入姓名' }]" />
        <van-field name="role" label="角色">
          <template #input>
            <van-radio-group v-model="form.role" direction="horizontal">
              <van-radio name="inspector">检验员</van-radio>
              <van-radio name="admin">管理员</van-radio>
            </van-radio-group>
          </template>
        </van-field>
        <van-field v-model="form.department" label="部门" placeholder="如 QC、QA" />
        <van-button type="primary" block native-type="submit" style="margin-top: 24px;">
          {{ editTarget ? '保存修改' : '添加用户' }}
        </van-button>
      </van-form>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { showSuccessToast, showFailToast } from 'vant'
import { adminApi } from '../../api'

const users = ref([])
const keyword = ref('')
const showAdd = ref(false)
const editTarget = ref(null)
const form = ref({ username: '', password: '', real_name: '', role: 'inspector', department: 'QC' })

const adminCount = computed(() => users.value.filter(u => u.role === 'admin').length)
const inspectorCount = computed(() => users.value.filter(u => u.role === 'inspector').length)

const filteredUsers = computed(() => {
  const q = keyword.value.trim().toLowerCase()
  if (!q) return users.value
  return users.value.filter(u =>
    u.real_name.toLowerCase().includes(q) ||
    u.username.toLowerCase().includes(q) ||
    u.department.toLowerCase().includes(q)
  )
})

const editUser = (user) => {
  editTarget.value = user
  form.value = { username: user.username, password: '', real_name: user.real_name, role: user.role, department: user.department }
  showAdd.value = true
}

const onSubmit = async () => {
  try {
    if (editTarget.value) {
      const updateData = { ...form.value }
      if (!updateData.password) delete updateData.password
      await adminApi.updateUser(editTarget.value.id, updateData)
      showSuccessToast('修改成功')
    } else {
      await adminApi.createUser(form.value)
      showSuccessToast('添加成功')
    }
    showAdd.value = false
    editTarget.value = null
    loadUsers()
  } catch (e) { showFailToast(e.response?.data?.detail || '操作失败') }
}

const deleteUser = async (user) => {
  if (user.id === 1) { showFailToast('不能删除超级管理员'); return }
  const confirm = window.confirm(`确认删除用户「${user.real_name}」？`)
  if (!confirm) return
  try {
    await adminApi.deleteUser(user.id)
    showSuccessToast('删除成功')
    loadUsers()
  } catch (e) { showFailToast('删除失败') }
}

const loadUsers = async () => { try { users.value = await adminApi.getUsers() } catch (e) { showFailToast('获取用户列表失败') } }

onMounted(loadUsers)
</script>

<style scoped>
.users-page { padding-bottom: 80px; }
.stat-bar { padding: 12px 16px; font-size: 14px; color: #666; }
.stat-bar strong { color: #333; }
.admin-count { color: #ee0a24; }
.inspector-count { color: #1989fa; }
.user-name { font-weight: 500; font-size: 15px; }
.user-info { color: #999; font-size: 12px; }
</style>
