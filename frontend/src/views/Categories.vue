<template>
  <div>
    <div class="page-card">
      <h3 class="page-title">知识点分类管理</h3>
      <div class="toolbar">
        <el-button type="primary" @click="openCreate">新增分类</el-button>
      </div>
      <el-table :data="flat" stripe size="small" row-key="id" default-expand-all
        :tree-props="{children:'children'}">
        <el-table-column prop="name" label="分类名称" />
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="parentId" label="父级ID" width="90" />
        <el-table-column label="层级" width="80">
          <template #default="{ row }">{{ row.parentId === 0 ? '一级' : '二级' }}</template>
        </el-table-column>
        <el-table-column label="操作" width="140" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="openEdit(row)">编辑</el-button>
            <el-popconfirm title="确认删除？" @confirm="remove(row.id)">
              <template #reference><el-button type="danger" link size="small">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </div>
    <el-dialog v-model="dialog" :title="editingId ? '编辑分类' : '新增分类'" width="450px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="分类名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="父分类">
          <el-select v-model="form.parentId" style="width:100%" clearable placeholder="不填为一级分类">
            <el-option v-for="c in roots" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog=false">取消</el-button><el-button type="primary" @click="save">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { categoryTree, createCategory, updateCategory, deleteCategory } from '../api'

const tree=ref([]), dialog=ref(false), editingId=ref(null)
const form=reactive({name:'',parentId:0})
const roots=computed(()=>tree.value)
const flat=computed(()=>tree.value)
async function load(){ tree.value=(await categoryTree()).data||[] }
function openCreate(){ Object.assign(form,{name:'',parentId:0}); editingId.value=null; dialog.value=true }
function openEdit(row){ Object.assign(form,{name:row.name,parentId:row.parentId||0}); editingId.value=row.id; dialog.value=true }
async function save(){
  if(!form.name) return ElMessage.warning('请输入名称')
  if(editingId.value){ await updateCategory(editingId.value, form); ElMessage.success('已修改') }
  else { await createCategory(form); ElMessage.success('已新增') }
  dialog.value=false; load()
}
async function remove(id){ await deleteCategory(id); ElMessage.success('已删除'); load() }
onMounted(load)
</script>
