<template>
  <div class="login-wrap">
    <div class="login-left">
      <div class="brand">
        <div class="logo">AI</div>
        <h1>AI 链习室</h1>
        <p>智能刷题与在线考试系统</p>
      </div>
      <div class="features">
        <div><span>✦</span> 海量题库 · 分类练习</div>
        <div><span>✦</span> 智能组卷 · 自动判卷</div>
        <div><span>✦</span> 学情分析 · 知识点掌握</div>
      </div>
    </div>
    <div class="login-right">
      <div class="login-card">
        <h2>欢迎登录</h2>
        <p class="sub">请输入账号和密码</p>
        <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @keyup.enter="onLogin">
          <el-form-item label="账号" prop="username">
            <el-input v-model="form.username" placeholder="请输入账号" size="large" prefix-icon="User" />
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input v-model="form.password" type="password" placeholder="请输入密码" size="large" prefix-icon="Lock" show-password />
          </el-form-item>
          <el-button type="primary" size="large" class="btn" :loading="loading" @click="onLogin">登 录</el-button>
        </el-form>
        <div class="demo-accounts">
          <div class="demo-title">演示账号（密码均为 123456）</div>
          <div class="demo-row" @click="fill('teacher')">
            <el-tag type="warning">老师端</el-tag><span>teacher / 123456</span>
          </div>
          <div class="demo-row" @click="fill('student')">
            <el-tag type="primary">学生端</el-tag><span>student / 123456</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const store = useUserStore()
const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

function fill(u) {
  form.username = u
  form.password = '123456'
}

async function onLogin() {
  await formRef.value.validate(async valid => {
    if (!valid) return
    loading.value = true
    try {
      const user = await store.login(form.username, form.password)
      ElMessage.success('欢迎回来，' + user.realName)
      router.push(route.query.redirect || '/dashboard')
    } catch (e) {
      // 错误已在拦截器显示
    } finally {
      loading.value = false
    }
  })
}
</script>

<style scoped>
.login-wrap { display: flex; height: 100vh; }
.login-left {
  flex: 1;
  background: linear-gradient(135deg, #4b6cb7 0%, #7b6fe0 100%);
  color: #fff;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 0 12%;
}
.brand .logo {
  width: 64px; height: 64px; border-radius: 16px;
  background: rgba(255,255,255,.2); display: flex; align-items: center;
  justify-content: center; font-size: 28px; font-weight: 800; margin-bottom: 20px;
}
.brand h1 { font-size: 42px; margin: 0 0 8px; }
.brand p { font-size: 18px; opacity: .85; margin: 0 0 48px; }
.features div { font-size: 16px; margin: 16px 0; opacity: .92; }
.features span { margin-right: 10px; }
.login-right { flex: 1; display: flex; align-items: center; justify-content: center; background: #f0f4fb; }
.login-card { width: 400px; background: #fff; padding: 40px; border-radius: 16px; box-shadow: 0 8px 32px rgba(74,108,183,.15); }
.login-card h2 { margin: 0 0 6px; font-size: 26px; color: #2c3e70; }
.sub { color: #909399; margin: 0 0 28px; }
.btn { width: 100%; margin-top: 8px; }
.demo-accounts { margin-top: 24px; padding-top: 20px; border-top: 1px dashed #dcdfe6; }
.demo-title { font-size: 13px; color: #909399; margin-bottom: 12px; }
.demo-row { display: flex; align-items: center; gap: 12px; padding: 8px 12px; border-radius: 8px; cursor: pointer; font-size: 13px; color: #606266; }
.demo-row:hover { background: #f0f4fb; }
</style>
