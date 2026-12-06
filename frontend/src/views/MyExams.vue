<template>
  <div>
    <div class="gradient-header">
      <h2 style="margin:0 0 6px">我的考试</h2>
      <p style="margin:0;opacity:.85">查看考试记录与成绩，参加待完成的考试</p>
    </div>
    <div class="page-card">
      <div class="toolbar">
        <el-input v-model="studentName" placeholder="输入你的姓名查看记录" style="width:240px" />
        <el-button type="primary" @click="load">查询我的记录</el-button>
      </div>
      <el-table :data="rows" stripe size="small">
        <el-table-column prop="id" label="编号" width="70" />
        <el-table-column prop="examName" label="考试名称" />
        <el-table-column prop="totalScore" label="得分" width="90" align="center">
          <template #default="{ row }"><span :class="{'score-ok':row.totalScore>=60}">{{ row.totalScore }}</span></template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status===1?'success':'warning'" size="small">{{ row.status===1?'已交卷':'进行中' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="startTime" label="开始时间" width="170" />
        <el-table-column prop="submitTime" label="交卷时间" width="170" />
      </el-table>
      <el-empty v-if="!rows.length" description="输入姓名查询你的考试记录" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '../stores/user'
import { examRecords } from '../api'

const store=useUserStore()
const studentName=ref(store.displayName), rows=ref([])
async function load(){ if(!studentName.value) return; const r=await examRecords({studentName:studentName.value,pageSize:50}); rows.value=r.data.records||[] }
onMounted(load)
</script>

<style scoped>.score-ok{color:#2fa36b;font-weight:700}</style>
