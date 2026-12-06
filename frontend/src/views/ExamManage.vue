<template>
  <div>
    <div class="page-card">
      <h3 class="page-title">考试管理</h3>
      <div class="toolbar">
        <el-input v-model="query.studentName" placeholder="考生姓名" clearable style="width:180px" />
        <el-select v-model="query.status" placeholder="考试状态" clearable style="width:130px">
          <el-option label="进行中" :value="0" /><el-option label="已交卷" :value="1" />
        </el-select>
        <el-button type="primary" @click="load">查询</el-button>
        <el-button @click="reset">重置</el-button>
      </div>
      <el-table :data="rows" stripe size="small">
        <el-table-column prop="id" label="编号" width="70" />
        <el-table-column prop="studentName" label="考生姓名" width="120" />
        <el-table-column prop="examName" label="考试名称" show-overflow-tooltip />
        <el-table-column prop="totalScore" label="得分" width="90" align="center">
          <template #default="{ row }"><span :class="{'score-ok': row.totalScore>=60}">{{ row.totalScore }}</span></template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status===1?'success':'warning'" size="small">{{ row.status===1?'已交卷':'进行中' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="startTime" label="开始时间" width="170" />
        <el-table-column prop="submitTime" label="结束时间" width="170" />
        <el-table-column label="操作" width="80" align="center">
          <template #default="{ row }"><el-button type="primary" link size="small" @click="view(row.id)">查看</el-button></template>
        </el-table-column>
      </el-table>
      <el-pagination style="margin-top:16px;justify-content:flex-end" layout="total, prev, pager, next"
        :total="total" v-model:current-page="query.pageNum" :page-size="10" @current-change="load" />
    </div>

    <el-dialog v-model="dialog" title="考试记录详情" width="600px">
      <el-descriptions :column="2" border v-if="current">
        <el-descriptions-item label="考生">{{ current.studentName }}</el-descriptions-item>
        <el-descriptions-item label="考试">{{ current.examName }}</el-descriptions-item>
        <el-descriptions-item label="总分">{{ current.totalScore }}</el-descriptions-item>
        <el-descriptions-item label="客观分">{{ current.objectiveScore }}</el-descriptions-item>
        <el-descriptions-item label="主观分">{{ current.subjectiveScore }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ current.status===1?'已交卷':'进行中' }}</el-descriptions-item>
        <el-descriptions-item label="开始时间" :span="2">{{ current.startTime }}</el-descriptions-item>
        <el-descriptions-item label="AI点评" :span="2">{{ current.aiComment || '暂无' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { examRecords, examRecord } from '../api'

const rows=ref([]), total=ref(0), dialog=ref(false), current=ref(null)
const query=reactive({ studentName:'', status:null, pageNum:1 })
async function load(){ const r=await examRecords({...query}); rows.value=r.data.records; total.value=r.data.total }
function reset(){ Object.assign(query,{studentName:'',status:null,pageNum:1}); load() }
async function view(id){ const r=await examRecord(id); current.value=r.data; dialog.value=true }
onMounted(load)
</script>

<style scoped>
.score-ok { color:#2fa36b; font-weight:700; }
</style>
