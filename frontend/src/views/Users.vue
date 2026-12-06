<template>
  <div>
    <div class="page-card">
      <h3 class="page-title">用户管理</h3>
      <el-table :data="rows" stripe size="small">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="username" label="账号" />
        <el-table-column prop="realName" label="姓名" />
        <el-table-column label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="row.role==='teacher'?'warning':'primary'" size="small">{{ row.role==='teacher'?'老师':'学生' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="studentNo" label="学号/工号" />
        <el-table-column prop="className" label="班级/部门" />
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status===1?'success':'danger'" size="small">{{ row.status===1?'启用':'禁用' }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
      <div class="hint">💡 演示账号：teacher / student，密码均为 123456。用户数据通过后端 seed 脚本初始化。</div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { userList } from '../api'

const rows=ref([])
onMounted(async()=>{ const r=await userList(); rows.value=r.data||[] })
</script>

<style scoped>
.hint { color:#909399; font-size:13px; margin-top:16px; }
</style>
