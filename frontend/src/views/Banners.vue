<template>
  <div>
    <div class="page-card">
      <h3 class="page-title">轮播图管理</h3>
      <div class="toolbar">
        <el-button type="success" @click="dialog=true">新增轮播图</el-button>
      </div>
      <el-table :data="rows" stripe size="small">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="title" label="标题" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status===0?'success':'info'" size="small">{{ row.status===0?'激活':'禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="imageUrl" label="图片地址" show-overflow-tooltip />
        <el-table-column prop="createTime" label="创建时间" width="170" />
      </el-table>
      <div class="hint">💡 轮播图走 Redis 缓存（key: banner:active），写操作后自动清缓存。</div>
    </div>
    <el-dialog v-model="dialog" title="新增轮播图" width="500px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="标题"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="图片地址"><el-input v-model="form.imageUrl" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog=false">取消</el-button><el-button type="primary" @click="save">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '../api/request'

const rows=ref([]), dialog=ref(false)
const form=reactive({title:'',imageUrl:'',status:0})
async function load(){ const r=await request.get('/banner/list'); rows.value=r.data||[] }
async function save(){ if(!form.title||!form.imageUrl) return ElMessage.warning('请填完整'); await request.post('/banner',form); ElMessage.success('已新增'); dialog.value=false; load() }
onMounted(load)
</script>

<style scoped>.hint{color:#909399;font-size:13px;margin-top:16px}</style>
