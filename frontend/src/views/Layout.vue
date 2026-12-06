<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="logo">
        <div class="logo-icon">AI</div>
        <span>AI链习室</span>
      </div>
      <el-menu
        :default-active="route.path"
        router
        background-color="#22304f"
        text-color="#c8d3ea"
        active-text-color="#ffffff"
      >
        <el-menu-item index="/dashboard">
          <el-icon><DataBoard /></el-icon><span>首页概览</span>
        </el-menu-item>

        <template v-if="store.isTeacher">
          <div class="menu-group">教学管理</div>
          <el-menu-item index="/questions"><el-icon><Document /></el-icon><span>题目管理</span></el-menu-item>
          <el-menu-item index="/categories"><el-icon><FolderTree /></el-icon><span>知识点分类</span></el-menu-item>
          <el-menu-item index="/papers"><el-icon><Files /></el-icon><span>试卷管理</span></el-menu-item>
          <el-menu-item index="/exam-manage"><el-icon><EditPen /></el-icon><span>考试管理</span></el-menu-item>
          <el-menu-item index="/users"><el-icon><User /></el-icon><span>用户管理</span></el-menu-item>
          <el-menu-item index="/banners"><el-icon><Picture /></el-icon><span>轮播图管理</span></el-menu-item>
        </template>

        <template v-if="store.isStudent">
          <div class="menu-group">学习中心</div>
          <el-menu-item index="/practice"><el-icon><Reading /></el-icon><span>在线刷题</span></el-menu-item>
          <el-menu-item index="/my-exams"><el-icon><EditPen /></el-icon><span>我的考试</span></el-menu-item>
          <el-menu-item index="/wrong-book"><el-icon><Warning /></el-icon><span>错题本</span></el-menu-item>
        </template>

        <div class="menu-group">数据分析</div>
        <el-menu-item index="/analytics"><el-icon><TrendCharts /></el-icon><span>统计分析</span></el-menu-item>
        <el-menu-item index="/ranking"><el-icon><Trophy /></el-icon><span>考试排行榜</span></el-menu-item>

        <div class="menu-group">系统</div>
        <el-menu-item index="/profile"><el-icon><Setting /></el-icon><span>个人中心</span></el-menu-item>
      </el-menu>
    </el-aside>

    <el-container class="main-wrap">
      <el-header class="header">
        <div class="breadcrumb">
          <el-icon><House /></el-icon>
          <span>{{ route.meta.title || '首页' }}</span>
        </div>
        <div class="header-right">
          <el-tag :type="store.isTeacher ? 'warning' : 'primary'" size="small" effect="dark">
            {{ store.isTeacher ? '老师端' : '学生端' }}
          </el-tag>
          <el-dropdown @command="onCommand">
            <span class="user-info">
              <el-avatar :size="32" class="avatar">{{ store.displayName.charAt(0) }}</el-avatar>
              <span class="name">{{ store.displayName }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const store = useUserStore()

async function onCommand(cmd) {
  if (cmd === 'profile') router.push('/profile')
  if (cmd === 'logout') {
    await ElMessageBox.confirm('确定退出登录吗？', '提示', { type: 'warning' })
    await store.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.layout { height: 100vh; }
.aside { background: #22304f; overflow-y: auto; }
.logo {
  height: 64px; display: flex; align-items: center; gap: 12px; padding: 0 20px;
  color: #fff; font-size: 18px; font-weight: 700;
  border-bottom: 1px solid rgba(255,255,255,.08);
}
.logo-icon {
  width: 34px; height: 34px; border-radius: 8px;
  background: linear-gradient(135deg, #5b7ede, #7b6fe0);
  display: flex; align-items: center; justify-content: center; font-size: 14px;
}
.el-menu { border-right: none; }
.menu-group { color: #667899; font-size: 11px; padding: 16px 20px 6px; letter-spacing: 1px; }
.main-wrap { background: #f0f4fb; }
.header {
  background: #fff; height: 64px; display: flex; align-items: center;
  justify-content: space-between; padding: 0 24px;
  box-shadow: 0 1px 6px rgba(0,0,0,.04);
}
.breadcrumb { display: flex; align-items: center; gap: 8px; color: #606266; font-size: 15px; }
.header-right { display: flex; align-items: center; gap: 16px; }
.user-info { display: flex; align-items: center; gap: 8px; cursor: pointer; }
.avatar { background: linear-gradient(135deg, #5b7ede, #7b6fe0); }
.name { font-size: 14px; }
.main { padding: 20px; overflow-y: auto; }
</style>
