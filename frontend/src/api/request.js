import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '../router'

const request = axios.create({
  baseURL: '/api',
  timeout: 15000
})

request.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = 'Bearer ' + token
  return config
})

request.interceptors.response.use(
  res => {
    const data = res.data
    if (data && data.code === 200) return data
    if (res.status === 401 || (data && data.code === 401)) {
      ElMessage.error(data?.message || '请先登录')
      localStorage.removeItem('token')
      router.push('/login')
      return Promise.reject(data)
    }
    ElMessage.error(data?.message || '请求失败')
    return Promise.reject(data)
  },
  err => {
    ElMessage.error(err.response?.data?.message || '网络异常')
    return Promise.reject(err)
  }
)

export default request
