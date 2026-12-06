import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes = [
  { path: '/', redirect: '/dashboard' },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { public: true }
  },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    children: [
      { path: 'dashboard', name: 'Dashboard', component: () => import('../views/Dashboard.vue'), meta: { title: '首页概览' } },

      // 学生端
      { path: 'practice', name: 'Practice', component: () => import('../views/Practice.vue'), meta: { title: '在线刷题', role: 'student' } },
      { path: 'my-exams', name: 'MyExams', component: () => import('../views/MyExams.vue'), meta: { title: '我的考试', role: 'student' } },
      { path: 'wrong-book', name: 'WrongBook', component: () => import('../views/WrongBook.vue'), meta: { title: '错题本', role: 'student' } },

      // 老师端
      { path: 'questions', name: 'Questions', component: () => import('../views/Questions.vue'), meta: { title: '题目管理', role: 'teacher' } },
      { path: 'papers', name: 'Papers', component: () => import('../views/Papers.vue'), meta: { title: '试卷管理', role: 'teacher' } },
      { path: 'exam-manage', name: 'ExamManage', component: () => import('../views/ExamManage.vue'), meta: { title: '考试管理', role: 'teacher' } },
      { path: 'categories', name: 'Categories', component: () => import('../views/Categories.vue'), meta: { title: '知识点分类', role: 'teacher' } },
      { path: 'users', name: 'Users', component: () => import('../views/Users.vue'), meta: { title: '用户管理', role: 'teacher' } },
      { path: 'banners', name: 'Banners', component: () => import('../views/Banners.vue'), meta: { title: '轮播图管理', role: 'teacher' } },

      // 公共：统计分析
      { path: 'analytics', name: 'Analytics', component: () => import('../views/Analytics.vue'), meta: { title: '统计分析' } },
      { path: 'ranking', name: 'Ranking', component: () => import('../views/Ranking.vue'), meta: { title: '考试排行榜' } },
      { path: 'profile', name: 'Profile', component: () => import('../views/Profile.vue'), meta: { title: '个人中心' } }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from, next) => {
  const store = useUserStore()
  if (to.meta.public) return next()
  if (!store.isLogin) {
    await store.restore()
    if (!store.isLogin) return next({ path: '/login', query: { redirect: to.fullPath } })
  }
  // 角色校验
  const need = to.meta.role
  if (need && need !== store.user?.role) {
    return next({ path: '/dashboard' })
  }
  next()
})

export default router
