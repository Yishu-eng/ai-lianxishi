<template>
  <div>
    <div class="page-card">
      <h3 class="page-title">试卷管理</h3>
      <div class="toolbar">
        <el-button type="primary" @click="openManual">手工组卷</el-button>
        <el-button type="success" @click="openRandom">随机组卷</el-button>
      </div>
      <el-table :data="rows" stripe size="small">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="试卷名称" />
        <el-table-column prop="totalScore" label="总分" width="80" align="center" />
        <el-table-column prop="questionCount" label="题数" width="80" align="center" />
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">{{ row.status === 1 ? '已发布' : '草稿' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="创建时间" width="170" />
        <el-table-column label="操作" width="180" align="center">
          <template #default="{ row }">
            <el-button v-if="row.status === 0" type="primary" link size="small" @click="publish(row.id)">发布</el-button>
            <el-button type="info" link size="small" @click="detail(row.id)">详情</el-button>
            <el-popconfirm title="确认删除？" @confirm="remove(row.id)">
              <template #reference><el-button type="danger" link size="small">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination style="margin-top:16px;justify-content:flex-end" layout="total, prev, pager, next"
        :total="total" v-model:current-page="pageNum" :page-size="10" @current-change="load" />
    </div>

    <el-dialog v-model="manualDialog" title="手工组卷" width="600px">
      <el-form :model="manual" label-width="90px">
        <el-form-item label="试卷名称"><el-input v-model="manual.name" /></el-form-item>
        <el-form-item label="总分"><el-input-number v-model="manual.totalScore" :min="1" /></el-form-item>
        <el-form-item label="选择题目">
          <el-select v-model="selectedIds" multiple filterable style="width:100%" @change="syncItems">
            <el-option v-for="q in allQuestions" :key="q.id" :label="q.title" :value="q.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="每题分值"><el-input-number v-model="perScore" :min="1" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="manualDialog=false">取消</el-button>
        <el-button type="primary" @click="saveManual">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="randomDialog" title="随机组卷" width="500px">
      <el-form :model="random" label-width="90px">
        <el-form-item label="试卷名称"><el-input v-model="random.name" /></el-form-item>
        <el-form-item label="总分"><el-input-number v-model="random.totalScore" :min="1" /></el-form-item>
        <el-form-item label="题目数"><el-input-number v-model="random.count" :min="1" /></el-form-item>
        <el-form-item label="简单题比例"><el-input-number v-model="random.easyRatio" :min="0" /></el-form-item>
        <el-form-item label="中等题比例"><el-input-number v-model="random.mediumRatio" :min="0" /></el-form-item>
        <el-form-item label="困难题比例"><el-input-number v-model="random.hardRatio" :min="0" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="randomDialog=false">取消</el-button>
        <el-button type="primary" @click="saveRandom">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="detailDialog" title="试卷详情" width="700px">
      <el-table :data="detailRows" stripe size="small">
        <el-table-column prop="sortOrder" label="题号" width="60" />
        <el-table-column prop="title" label="题干" show-overflow-tooltip />
        <el-table-column prop="score" label="分值" width="70" />
        <el-table-column prop="answer" label="答案" width="70" />
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { paperList, createManualPaper, createRandomPaper, publishPaper, deletePaper, paperDetail, questionList } from '../api'

const rows=ref([]), total=ref(0), pageNum=ref(1)
const manualDialog=ref(false), randomDialog=ref(false), detailDialog=ref(false)
const allQuestions=ref([]), selectedIds=ref([]), perScore=ref(5), detailRows=ref([])
const manual=reactive({ name:'', totalScore:100, items:[] })
const random=reactive({ name:'', totalScore:100, count:10, easyRatio:5, mediumRatio:3, hardRatio:2 })

async function load(){ const r=await paperList({pageNum:pageNum.value,pageSize:10}); rows.value=r.data.records; total.value=r.data.total }
async function openManual(){ const r=await questionList({pageSize:200}); allQuestions.value=r.data.records; manualDialog.value=true }
function syncItems(){ manual.items=selectedIds.value.map(id=>({questionId:id,score:perScore.value})); manual.totalScore=selectedIds.value.length*perScore.value }
function openRandom(){ randomDialog.value=true }
async function saveManual(){ if(!manual.name||!manual.items.length) return ElMessage.warning('请填名称并选题'); syncItems(); await createManualPaper(manual); ElMessage.success('组卷成功'); manualDialog.value=false; load() }
async function saveRandom(){ await createRandomPaper(random); ElMessage.success('随机组卷成功'); randomDialog.value=false; load() }
async function publish(id){ await publishPaper(id); ElMessage.success('已发布'); load() }
async function remove(id){ await deletePaper(id); ElMessage.success('已删除'); load() }
async function detail(id){ const r=await paperDetail(id); detailRows.value=(r.data.questions||[]).map((q,i)=>({...q,sortOrder:i+1})); detailDialog.value=true }
onMounted(load)
</script>
