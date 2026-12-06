<template>
  <div>
    <div class="page-card">
      <h3 class="page-title">题目管理</h3>
      <div class="toolbar">
        <el-input v-model="query.keyword" placeholder="搜索题干关键词" clearable style="width:240px" />
        <el-select v-model="query.categoryId" placeholder="知识点分类" clearable style="width:180px">
          <el-option v-for="c in flatCategories" :key="c.id" :label="c.label" :value="c.id" />
        </el-select>
        <el-select v-model="query.type" placeholder="题型" clearable style="width:120px">
          <el-option label="单选题" :value="1" /><el-option label="多选题" :value="2" />
          <el-option label="判断题" :value="3" /><el-option label="简答题" :value="4" />
        </el-select>
        <el-select v-model="query.difficulty" placeholder="难度" clearable style="width:120px">
          <el-option label="简单" :value="1" /><el-option label="中等" :value="2" /><el-option label="困难" :value="3" />
        </el-select>
        <el-button type="primary" @click="load">查询</el-button>
        <el-button @click="reset">重置</el-button>
        <el-button type="success" @click="openCreate">新增题目</el-button>
      </div>

      <el-table :data="rows" stripe v-loading="loading" size="small">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="title" label="题干" show-overflow-tooltip />
        <el-table-column label="题型" width="90">
          <template #default="{ row }">{{ typeName(row.type) }}</template>
        </el-table-column>
        <el-table-column label="难度" width="80">
          <template #default="{ row }">
            <el-tag :type="['success','warning','danger'][row.difficulty-1]" size="small">{{ ['简单','中等','困难'][row.difficulty-1] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="score" label="分值" width="70" align="center" />
        <el-table-column label="答案" width="80" align="center">
          <template #default="{ row }"><span class="answer">{{ row.answer }}</span></template>
        </el-table-column>
        <el-table-column label="操作" width="140" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="openEdit(row)">编辑</el-button>
            <el-popconfirm title="确认删除该题目？" @confirm="remove(row.id)">
              <template #reference><el-button type="danger" link size="small">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination style="margin-top:16px;justify-content:flex-end" layout="total, sizes, prev, pager, next"
        :total="total" v-model:current-page="query.pageNum" v-model:page-size="query.pageSize"
        :page-sizes="[5,10,20]" @current-change="load" @size-change="load" />
    </div>

    <el-dialog v-model="dialog" :title="editingId ? '编辑题目' : '新增题目'" width="600px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="题干"><el-input v-model="form.title" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.categoryId" style="width:100%">
            <el-option v-for="c in flatCategories" :key="c.id" :label="c.label" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="题型">
          <el-select v-model="form.type" style="width:100%">
            <el-option label="单选题" :value="1" /><el-option label="多选题" :value="2" />
            <el-option label="判断题" :value="3" /><el-option label="简答题" :value="4" />
          </el-select>
        </el-form-item>
        <el-form-item label="难度">
          <el-radio-group v-model="form.difficulty">
            <el-radio :value="1">简单</el-radio><el-radio :value="2">中等</el-radio><el-radio :value="3">困难</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="选项JSON">
          <el-input v-model="form.optionsJson" placeholder='[{"key":"A","text":"选项A"}]' />
        </el-form-item>
        <el-form-item label="答案"><el-input v-model="form.answer" /></el-form-item>
        <el-form-item label="解析"><el-input v-model="form.analysis" /></el-form-item>
        <el-form-item label="分值"><el-input-number v-model="form.score" :min="1" :max="100" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog=false">取消</el-button>
        <el-button type="primary" @click="save">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { questionList, createQuestion, updateQuestion, deleteQuestion, categoryTree } from '../api'

const loading = ref(false), rows = ref([]), total = ref(0), dialog = ref(false), editingId = ref(null)
const query = reactive({ keyword:'', categoryId:null, type:null, difficulty:null, pageNum:1, pageSize:10 })
const tree = ref([])
const form = reactive({ title:'', categoryId:null, type:1, difficulty:1, optionsJson:'[{"key":"A","text":"选项A"},{"key":"B","text":"选项B"}]', answer:'A', analysis:'', score:5 })

const flatCategories = computed(() => {
  const out = []
  const walk = (nodes, prefix) => nodes.forEach(n => {
    out.push({ id:n.id, label: prefix + n.name })
    walk(n.children || [], prefix + n.name + ' / ')
  })
  walk(tree.value, '')
  return out
})

const typeName = t => ({1:'单选题',2:'多选题',3:'判断题',4:'简答题'}[t] || '未知')

async function load() {
  loading.value = true
  try {
    const params = { ...query }
    Object.keys(params).forEach(k => (params[k] === null || params[k] === '') && delete params[k])
    const res = await questionList(params)
    rows.value = res.data.records
    total.value = res.data.total
  } finally { loading.value = false }
}
function reset() { Object.assign(query, { keyword:'', categoryId:null, type:null, difficulty:null, pageNum:1 }); load() }
async function remove(id) { await deleteQuestion(id); ElMessage.success('已删除'); load() }
function resetForm() {
  Object.assign(form, { title:'', categoryId:null, type:1, difficulty:1,
    optionsJson:'[{"key":"A","text":"选项A"},{"key":"B","text":"选项B"}]', answer:'A', analysis:'', score:5 })
}
function openCreate() { resetForm(); editingId.value = null; dialog.value = true }
function openEdit(row) {
  editingId.value = row.id
  Object.assign(form, {
    title: row.title, categoryId: row.categoryId, type: row.type, difficulty: row.difficulty,
    optionsJson: row.optionsJson || '', answer: row.answer, analysis: row.analysis || '', score: row.score
  })
  dialog.value = true
}
async function save() {
  if (!form.title || !form.categoryId) return ElMessage.warning('请填题干和分类')
  if (editingId.value) {
    await updateQuestion(editingId.value, form)
    ElMessage.success('修改成功')
  } else {
    await createQuestion(form)
    ElMessage.success('新增成功')
  }
  dialog.value = false; load()
}
onMounted(async () => {
  const res = await categoryTree()
  tree.value = res.data || []
  await load()
})
</script>

<style scoped>
.answer { color:#e0526a; font-weight:700; }
</style>
