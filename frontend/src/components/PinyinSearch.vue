<template>
  <div class="pinyin-search" ref="container">
    <input
      v-model="inputText"
      :placeholder="placeholder"
      class="search-input"
      @input="onInput"
      @keydown="onKeydown"
      @focus="onFocus"
      @blur="onBlur"
      ref="inputRef"
    />
    <input type="hidden" :value="selectedId" />
    <!-- 用 Teleport 渲染到 body，避免被 td 裁剪 -->
    <Teleport to="body">
      <ul v-if="showDropdown" class="dropdown-fixed" :style="dropdownStyle">
        <li
          v-for="(item, i) in filtered"
          :key="item.id"
          :class="{ active: i === highlightIndex }"
          @mousedown.prevent="selectItem(item)"
          @mouseenter="highlightIndex = i"
        >
          <span class="item-name">{{ item.name }}</span>
          <span class="item-code">{{ item.code || '' }}</span>
          <span class="item-cat">{{ item.category }}</span>
        </li>
        <li v-if="inputText && filtered.length === 0" class="no-result">无匹配结果</li>
      </ul>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { pinyin } from 'pinyin-pro'

const props = defineProps({
  items: { type: Array, default: () => [] },
  modelValue: { type: [String, Number], default: null },
  placeholder: { type: String, default: '输入品名（支持拼音首字母检索）' }
})

const emit = defineEmits(['update:modelValue', 'change'])

const inputText = ref('')
const selectedId = ref(props.modelValue)
const showDropdown = ref(false)
const highlightIndex = ref(-1)
const container = ref(null)
const inputRef = ref(null)
const dropdownStyle = ref({})

// 计算下拉框位置（基于 input 元素）
const updateDropdownPosition = () => {
  if (!inputRef.value || !showDropdown.value) return
  const rect = inputRef.value.getBoundingClientRect()
  dropdownStyle.value = {
    position: 'fixed',
    top: (rect.bottom + window.scrollY) + 'px',
    left: (rect.left + window.scrollX) + 'px',
    width: Math.max(rect.width, 300) + 'px',
    maxHeight: '300px',
    overflowY: 'auto',
    background: 'white',
    border: '1px solid #e8e8e8',
    borderRadius: '0 0 4px 4px',
    boxShadow: '0 4px 12px rgba(0,0,0,0.12)',
    zIndex: 9999,
    padding: '4px 0',
    listStyle: 'none',
    margin: 0
  }
}

// 为所有品名预计算拼音
const pinyinCache = computed(() => {
  const cache = {}
  for (const item of props.items) {
    try {
      const full = pinyin(item.name, { toneType: 'none', type: 'string' })
      const initial = pinyin(item.name, { pattern: 'first', type: 'string' }).replace(/\s+/g, '')
      cache[item.id] = { full: full.toLowerCase(), initial: initial.toLowerCase() }
    } catch {
      cache[item.id] = { full: '', initial: '' }
    }
  }
  return cache
})

// 过滤结果
const filtered = computed(() => {
  const q = inputText.value.trim().toLowerCase()
  if (!q) return props.items.slice(0, 50)

  const results = []
  for (const item of props.items) {
    const py = pinyinCache.value[item.id]
    if (!py) continue
    if (item.name.toLowerCase().includes(q)) { results.push(item); continue }
    if (py.full.includes(q)) { results.push(item); continue }
    if (py.initial.includes(q)) { results.push(item); continue }
    const parts = q.split(/[\s,，]/).filter(Boolean)
    if (parts.length > 1 && parts.every(p => py.initial.includes(p))) { results.push(item); continue }
    if (item.code && item.code.toLowerCase().includes(q)) { results.push(item); continue }
  }
  return results.slice(0, 100)
})

const onInput = () => {
  showDropdown.value = true
  highlightIndex.value = -1
  updateDropdownPosition()
}

const onFocus = () => {
  showDropdown.value = true
  updateDropdownPosition()
}

const onBlur = () => {
  setTimeout(() => { showDropdown.value = false }, 200)
}

const onKeydown = (e) => {
  if (e.key === 'ArrowDown') {
    e.preventDefault()
    highlightIndex.value = Math.min(highlightIndex.value + 1, filtered.value.length - 1)
    scrollToHighlight()
  } else if (e.key === 'ArrowUp') {
    e.preventDefault()
    highlightIndex.value = Math.max(highlightIndex.value - 1, 0)
    scrollToHighlight()
  } else if (e.key === 'Enter' && highlightIndex.value >= 0) {
    e.preventDefault()
    const item = filtered.value[highlightIndex.value]
    if (item) selectItem(item)
  } else if (e.key === 'Escape') {
    showDropdown.value = false
  }
}

const scrollToHighlight = () => {
  // 后续可加滚动逻辑
}

const selectItem = (item) => {
  selectedId.value = item.id
  inputText.value = item.name
  showDropdown.value = false
  emit('update:modelValue', item.id)
  emit('change', item)
}

// 窗口滚动/缩放时更新位置
const onWindowChange = () => {
  if (showDropdown.value) updateDropdownPosition()
}

onMounted(() => {
  window.addEventListener('scroll', onWindowChange, true)
  window.addEventListener('resize', onWindowChange)
})

onUnmounted(() => {
  window.removeEventListener('scroll', onWindowChange, true)
  window.removeEventListener('resize', onWindowChange)
})

watch(() => props.modelValue, (val) => {
  selectedId.value = val
  if (val) {
    const item = props.items.find(i => i.id === val)
    if (item) inputText.value = item.name
  } else {
    inputText.value = ''
  }
})

watch(() => props.items, (items) => {
  if (selectedId.value && items.length) {
    const item = items.find(i => i.id === selectedId.value)
    if (item) inputText.value = item.name
  }
}, { immediate: true })
</script>

<style scoped>
.pinyin-search {
  position: relative;
  width: 100%;
}
.search-input {
  width: 100%;
  padding: 6px 10px;
  border: 1px solid #d9d9d9;
  border-radius: 4px;
  font-size: 13px;
  box-sizing: border-box;
  transition: border-color 0.2s;
}
.search-input:focus {
  border-color: #1890ff;
  outline: none;
  box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.1);
}
</style>

<!-- 非 scoped 样式用于 Teleport 到 body 的下拉框 -->
<style>
.dropdown-fixed li {
  padding: 8px 12px;
  cursor: pointer;
  display: flex;
  gap: 8px;
  align-items: center;
  font-size: 13px;
}
.dropdown-fixed li:hover,
.dropdown-fixed li.active {
  background: #e6f7ff;
}
.dropdown-fixed .item-name { flex: 1; color: #333; font-weight: 500; }
.dropdown-fixed .item-code { color: #999; font-size: 12px; }
.dropdown-fixed .item-cat { color: #1890ff; font-size: 12px; background: #e6f7ff; padding: 1px 6px; border-radius: 3px; }
.dropdown-fixed .no-result { color: #999; text-align: center; padding: 16px; }
</style>
