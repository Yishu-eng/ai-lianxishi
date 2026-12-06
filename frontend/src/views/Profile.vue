<template>
  <div>
    <div class="gradient-header">
      <div style="display:flex;align-items:center;gap:16px">
        <el-avatar :size="64" class="avatar">{{ store.displayName.charAt(0) }}</el-avatar>
        <div>
          <h2 style="margin:0 0 4px">{{ store.displayName }}</h2>
          <p style="margin:0;opacity:.85">{{ store.isTeacher?'老师账号':'学生账号' }} · {{ store.user?.username }}</p>
        </div>
      </div>
    </div>
    <div class="page-card" style="max-width:600px">
      <h3 class="page-title">个人信息</h3>
      <el-descriptions :column="1" border>
        <el-descriptions-item label="账号">{{ store.user?.username }}</el-descriptions-item>
        <el-descriptions-item label="姓名">{{ store.user?.realName }}</el-descriptions-item>
        <el-descriptions-item label="角色">
          <el-tag :type="store.isTeacher?'warning':'primary'">{{ store.isTeacher?'老师':'学生' }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="学号/工号">{{ store.user?.studentNo || '-' }}</el-descriptions-item>
        <el-descriptions-item label="班级/部门">{{ store.user?.className || '-' }}</el-descriptions-item>
      </el-descriptions>
    </div>
  </div>
</template>

<script setup>
import { useUserStore } from '../stores/user'
const store=useUserStore()
</script>

<style scoped>.avatar{background:rgba(255,255,255,.25);font-size:26px}</style>
