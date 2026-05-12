import axios from 'axios'
import { showToast } from 'vant'
import router from '../router'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  response => response.data,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      router.push('/login')
      showToast('请重新登录')
    }
    return Promise.reject(error)
  }
)

export const authApi = {
  login: (data) => api.post('/auth/login', data),
  getMe: () => api.get('/auth/me'),
  register: (data) => api.post('/auth/register', data)
}

export const recordsApi = {
  getProducts: (category) => api.get('/records/products', { params: { category } }),
  getProductItems: (productId) => api.get(`/records/products/${productId}/items`),
  createRecords: (data) => api.post('/records/', data),
  getMyRecords: (params) => api.get('/records/my', { params }),
  getMySummary: (params) => api.get('/records/my/summary', { params })
}

export const otherWorkApi = {
  getWorkTypes: () => api.get('/other-work/work-types'),
  create: (data) => api.post('/other-work/', data),
  getMy: (params) => api.get('/other-work/my', { params })
}

export const statsApi = {
  getMonthly: (params) => api.get('/stats/monthly', { params }),
  getTrend: (params) => api.get('/stats/trend', { params }),
  export: (params) => api.get('/stats/export', { params })
}

export const adminApi = {
  getUsers: () => api.get('/admin/users'),
  createUser: (data) => api.post('/admin/users', data),
  updateUser: (id, data) => api.put(`/admin/users/${id}`, data),
  deleteUser: (id) => api.delete(`/admin/users/${id}`),
  getProducts: (params) => api.get('/admin/products', { params }),
  createProduct: (data) => api.post('/admin/products', data),
  updateProduct: (id, data) => api.put(`/admin/products/${id}`, data),
  deleteProduct: (id) => api.delete(`/admin/products/${id}`),
  importProducts: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/admin/products/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  createItem: (productId, data) => api.post(`/admin/products/${productId}/items`, data),
  importItemsExcel: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/admin/items/import-excel', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
}

// ===== 新统一记录 API (v2) =====
export const workRecordApi = {
  create: (data) => api.post('/work-records/batch', data),
  getMy: (params) => api.get('/work-records/my', { params }),
  getMySummary: (params) => api.get('/work-records/my/summary', { params })
}

export const workStatsApi = {
  getMonthly: (params) => api.get('/work-stats/monthly', { params }),
  export: (params) => api.get('/work-stats/export', { params })
}

export default api
