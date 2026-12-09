<template>
  <div>
    <div class="gradient-header">
      <h2 style="margin:0 0 6px">错题本</h2>
      <p style="margin:0;opacity:.85">集中攻克错题，把薄弱知识点变成强项</p>
    </div>

    <el-row :gutter="12" class="summary-row">
      <el-col :span="6">
        <div class="summary-card total"><div class="num">{{ summary.total }}</div><div class="label">历史错题</div></div>
      </el-col>
      <el-col :span="6">
        <div class="summary-card danger"><div class="num">{{ summary.unmastered }}</div><div class="label">尚未掌握</div></div>
      </el-col>
      <el-col :span="6">
        <div class="summary-card success"><div class="num">{{ summary.mastered }}</div><div class="label">已经掌握</div></div>
      </el-col>
      <el-col :span="6">
        <div class="summary-card info"><div class="num">{{ summary.knowledgeCount }}</div><div class="label">涉及知识点</div></div>
      </el-col>
    </el-row>

    <el-row :gutter="16">
      <el-col :span="12">
        <div class="page-card">
          <h3 class="page-title">错题知识点分布</h3>
          <div ref="chartRef" class="chart-box" style="height:280px"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="page-card">
          <h3 class="page-title">知识点掌握情况</h3>
          <el-table :data="mastery" stripe size="small" height="280">
            <el-table-column prop="knowledge" label="知识点" />
            <el-table-column prop="total" label="作答" width="70" align="center" />
            <el-table-column prop="wrong" label="答错" width="70" align="center" />
            <el-table-column label="掌握度" width="150">
              <template #default="{ row }">
                <el-progress :percentage="row.mastery||0" :color="(row.mastery||0)>=60?'#2fa36b':'#e0526a'" />
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
    </el-row>

    <div class="page-card">
      <div class="toolbar">
        <el-select v-model="filters.knowledge" placeholder="全部知识点" clearable style="width:180px" @change="reload">
          <el-option v-for="k in knowledgeOptions" :key="k" :label="k" :value="k" />
        </el-select>
        <el-select v-model="filters.status" style="width:140px" @change="reload">
          <el-option label="全部状态" value="all" />
          <el-option label="尚未掌握" value="unmastered" />
          <el-option label="已经掌握" value="mastered" />
        </el-select>
        <el-select v-model="filters.difficulty" placeholder="全部难度" clearable style="width:130px" @change="reload">
          <el-option label="简单" :value="1" /><el-option label="中等" :value="2" /><el-option label="困难" :value="3" />
        </el-select>
        <el-input v-model="filters.keyword" placeholder="搜索题干" clearable style="width:220px" @keyup.enter="reload" />
        <el-button type="primary" @click="reload">查询</el-button>
        <el-button @click="reset">重置</el-button>
      </div>

      <el-table :data="rows" stripe size="small" v-loading="loading">
        <el-table-column type="expand">
          <template #default="{ row }">
            <div class="expand-box">
              <div><strong>我的答案：</strong>{{ row.studentAnswer || '（未作答）' }}</div>
              <div><strong>正确答案：</strong><span class="right-text">{{ row.correctAnswer }}</span></div>
              <div v-if="row.analysis"><strong>解析：</strong>{{ row.analysis }}</div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="题目" min-width="280" show-overflow-tooltip />
        <el-table-column prop="knowledge" label="知识点" width="130" />
        <el-table-column label="难度" width="80" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="['success','warning','danger'][(row.difficulty||1)-1]">
              {{ ['简单','中等','困难'][(row.difficulty||1)-1] }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="wrongCount" label="错误次数" width="90" align="center" />
        <el-table-column label="掌握状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="row.lastCorrect === 1 ? 'success' : 'danger'">
              {{ row.lastCorrect === 1 ? '已掌握' : '未掌握' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="lastAnswerTime" label="最近作答" width="130" align="center" />
        <el-table-column label="操作" width="120" align="center" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="practice(row)">专项练习</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pager">
        <el-pagination background layout="total, prev, pager, next" :total="total"
          :page-size="pageSize" v-model:current-page="pageNum" @current-change="load" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import {
  wrongBookQuestions, wrongBookSummary, wrongBookDistribution,
  statKnowledgeMastery, categoryTree
} from '../api'

const router = useRouter()
const chartRef = ref()
const rows = ref([]), mastery = ref([]), summary = ref({ total:0, unmastered:0, mastered:0, knowledgeCount:0 })
const total = ref(0), pageNum = ref(1), pageSize = ref(8), loading = ref(false)
const knowledgeOptions = ref([])
const filters = reactive({ knowledge:'', status:'all', difficulty:null, keyword:'' })
let chart = null

function flatLeaf(nodes, out = []) {
  nodes.forEach(n => {
    if (n.children && n.children.length) flatLeaf(n.children, out)
    else out.push(n.name)
  })
  return out
}

async function load() {
  loading.value = true
  try {
    const r = await wrongBookQuestions({
      pageNum: pageNum.value, pageSize: pageSize.value,
      knowledge: filters.knowledge || undefined,
      status: filters.status,
      difficulty: filters.difficulty || undefined,
      keyword: filters.keyword || undefined
    })
    rows.value = r.data?.records || []
    total.value = r.data?.total || 0
  } finally { loading.value = false }
}

function reload() { pageNum.value = 1; load() }
function reset() {
  filters.knowledge = ''; filters.status = 'all'; filters.difficulty = null; filters.keyword = ''
  reload()
}
function practice(row) {
  router.push({ path: '/practice', query: { knowledge: row.knowledge, difficulty: row.difficulty } })
}

onMounted(async () => {
  const [sum, dist, m, tree] = await Promise.all([
    wrongBookSummary(), wrongBookDistribution(), statKnowledgeMastery(), categoryTree()
  ])
  summary.value = sum.data || summary.value
  mastery.value = (m.data || []).filter(x => x.knowledge)
  knowledgeOptions.value = flatLeaf(tree.data || [])
  await nextTick()
  chart = echarts.init(chartRef.value)
  chart.setOption({
    tooltip: { trigger:'item', formatter: p => p.name ? `${p.name}: ${p.value} 道错题 (${p.percent}%)` : '' },
    legend: { type:'scroll', orient:'vertical', right:0, top:'center', textStyle:{ fontSize:11 } },
    series: [{ type:'pie', radius:['40%','70%'], center:['35%','50%'],
      data:(dist.data || []).filter(x => x.name && x.value > 0).map(x => ({ name:x.name, value:x.value })),
      label:{ formatter:'{b}\n{c}', fontSize:11 },
      itemStyle:{ borderRadius:6, borderColor:'#fff', borderWidth:2 } }],
    color:['#e0526a','#e8963a','#7b6fe0','#5b7ede','#2fa36b','#3aa7b5']
  })
  window.addEventListener('resize', () => chart && chart.resize())
  await load()
})
</script>

<style scoped>
.summary-row { margin-top: 16px; }
.summary-card { border-radius: 12px; padding: 18px 20px; color: #fff; }
.summary-card.total { background: linear-gradient(135deg,#5b7ede,#7b6fe0); }
.summary-card.danger { background: linear-gradient(135deg,#e0526a,#e8963a); }
.summary-card.success { background: linear-gradient(135deg,#2fa36b,#3aa7b5); }
.summary-card.info { background: linear-gradient(135deg,#3aa7b5,#5b7ede); }
.summary-card .num { font-size: 30px; font-weight: 700; line-height: 1.2; }
.summary-card .label { font-size: 13px; opacity: .9; margin-top: 4px; }
.chart-box { width: 100%; }
.expand-box { background:#f7f9fe; border-radius:8px; padding:12px 16px; line-height:1.9; font-size:13px; }
.right-text { color:#2fa36b; font-weight:700; }
.pager { display:flex; justify-content:flex-end; margin-top:14px; }
</style>
