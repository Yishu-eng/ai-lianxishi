import { defineStore } from 'pinia'
import { login as apiLogin, logout as apiLogout, getMe } from '../api'

export const useUserStore = defineStore('user', {
  state: () => ({
    user: JSON.parse(localStorage.getItem('user') || 'null'),
    token: localStorage.getItem('token') || ''
  }),
  getters: {
    isLogin: s => !!s.token,
    isTeacher: s => s.user?.role === 'teacher',
    isStudent: s => s.user?.role === 'student',
    displayName: s => s.user?.realName || s.user?.username || '未登录'
  },
  actions: {
    async login(username, password) {
      const res = await apiLogin({ username, password })
      this.user = res.data
      this.token = res.data.token
      localStorage.setItem('token', this.token)
      localStorage.setItem('user', JSON.stringify(this.user))
      return res.data
    },
    async restore() {
      if (!this.token) return null
      try {
        const res = await getMe()
        if (res.data) {
          this.user = res.data
          localStorage.setItem('user', JSON.stringify(this.user))
        }
        return this.user
      } catch (e) {
        this.clear()
        return null
      }
    },
    async logout() {
      try { await apiLogout() } catch (e) { /* 忽略 */ }
      this.clear()
    },
    clear() {
      this.user = null
      this.token = ''
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
  }
})
