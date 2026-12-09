<template>
  <div>
    <div class="gradient-header">
      <h2 style="margin:0 0 6px">在线刷题</h2>
      <p style="margin:0;opacity:.85">按知识点练习，巩固所学，查漏补缺</p>
    </div>
    <div class="page-card">
      <div class="toolbar">
        <el-select v-model="categoryId" placeholder="选择知识点" clearable style="width:220px" @change="load">
          <el-option v-for="c in flatCats" :key="c.id" :label="c.label" :value="c.id" />
        </el-select>
        <el-select v-model="difficulty" placeholder="难度" clearable style="width:120px" @change="load">
          <el-option label="简单" :value="1" /><el-option label="中等" :value="2" /><el-option label="困难" :value="3" />
        </el-select>
        <el-button @click="load">换一批</el-button>
      </div>

      <div v-for="(q,i) in questions" :key="q.id" class="question-card">
        <div class="q-head">
          <span class="q-no">{{ i+1 }}</span>
          <el-tag size="small" type="info">{{ q.knowledgeName || '综合' }}</el-tag>
          <el-tag size="small" :type="['success','warning','danger'][(q.difficulty||1)-1]">{{ ['简单','中等','困难'][(q.difficulty||1)-1] }}</el-tag>
          <span class="q-score">{{ q.score }} 分</span>
        </div>
        <div class="q-title">{{ q.title }}</div>
        <div v-if="q.type !== 4" class="q-options">
          <div v-for="opt in parseOptions(q.optionsJson)" :key="opt.key"
            class="q-option" :class="{picked:answers[q.id]===opt.key, right:showAnswer&&opt.key===q.answer}"
            @click="pick(q,opt.key)">
            <span class="opt-key">{{ opt.key }}</span>{{ opt.text }}
          </div>
        </div>
        <el-input v-else v-model="answers[q.id]" type="textarea" :rows="2" placeholder="请输入你的答案" />
        <div v-if="showAnswer" class="q-analysis">
          <strong>正确答案：</strong><span class="right-text">{{ q.answer }}</span>
          <div v-if="q.analysis"><strong>解析：</strong>{{ q.analysis }}</div>
        </div>
      </div>

      <div v-if="!questions.length" class="empty-tip">暂无题目，换个筛选条件试试</div>
      <div style="text-align:center;margin-top:16px" v-if="questions.length">
        <el-button type="primary" @click="showAnswer=!showAnswer">{{ showAnswer?'隐藏答案':'提交并查看答案' }}</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { questionList, categoryTree } from '../api'

const questions=ref([]), tree=ref([]), categoryId=ref(null), difficulty=ref(null), showAnswer=ref(false)
const answers=reactive({})
const flatCats=computed(()=>{const o=[];const w=(ns,p)=>ns.forEach(n=>{o.push({id:n.id,label:p+n.name});w(n.children||[],p+n.name+' / ')});w(tree.value,'');return o})
function parseOptions(json){ try{return JSON.parse(json||'[]')}catch(e){return []} }
function pick(q,key){ if(!showAnswer.value) answers[q.id]=key }
async function load(){
  const params={pageSize:10}
  if(categoryId.value) params.categoryId=categoryId.value
  if(difficulty.value) params.difficulty=difficulty.value
  const r=await questionList(params)
  questions.value=(r.data.records||[]).map(q=>({...q,knowledgeName:flatCats.value.find(c=>c.id===q.categoryId)?.label}))
  showAnswer.value=false
  Object.keys(answers).forEach(k=>delete answers[k])
}
const route = useRoute()
onMounted(async()=>{
  tree.value=(await categoryTree()).data||[]
  const knowledge = route.query.knowledge
  const difficultyQuery = route.query.difficulty
  if (knowledge) {
    const hit = flatCats.value.find(c => c.label === knowledge || c.label.endsWith(' / ' + knowledge))
    if (hit) categoryId.value = hit.id
  }
  if (difficultyQuery) difficulty.value = Number(difficultyQuery)
  await load()
})
</script>

<style scoped>
.question-card{border:1px solid #e4e9f2;border-radius:10px;padding:16px;margin-bottom:12px}
.q-head{display:flex;align-items:center;gap:8px;margin-bottom:10px}
.q-no{background:#5b7ede;color:#fff;width:24px;height:24px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:12px}
.q-score{margin-left:auto;color:#e8963a;font-weight:600}
.q-title{font-size:15px;line-height:1.6;margin-bottom:12px}
.q-options{display:flex;flex-direction:column;gap:8px}
.q-option{padding:8px 12px;border:1px solid #dcdfe6;border-radius:8px;cursor:pointer;transition:all .2s}
.q-option:hover{background:#f7f9fe}
.q-option.picked{border-color:#5b7ede;background:#eef2ff}
.q-option.right{border-color:#2fa36b;background:#e8f7f0}
.opt-key{display:inline-block;width:22px;font-weight:700;color:#5b7ede;margin-right:6px}
.q-analysis{margin-top:12px;padding:10px 14px;background:#f7f9fe;border-radius:8px;font-size:13px;color:#606266}
.right-text{color:#2fa36b;font-weight:700}
</style>
