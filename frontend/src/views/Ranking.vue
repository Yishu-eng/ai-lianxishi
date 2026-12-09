<template>
  <div>
    <div class="rank-header">
      <div class="crown">🏆</div>
      <h2>考试排行榜</h2>
      <p>挑战自我，勇夺榜首！看看学霸们的成绩吧 ✨</p>
    </div>

    <div class="page-card" v-if="userStore.isStudent">
      <h3 class="page-title">我的战绩</h3>
      <el-row :gutter="12">
        <el-col :span="6"><div class="mine"><div class="num">{{ mine.count }}</div><div class="label">参考次数</div></div></el-col>
        <el-col :span="6"><div class="mine"><div class="num">{{ mine.avg }}</div><div class="label">平均分</div></div></el-col>
        <el-col :span="6"><div class="mine"><div class="num">{{ mine.max }}</div><div class="label">最高分</div></div></el-col>
        <el-col :span="6"><div class="mine"><div class="num">{{ mine.passRate }}%</div><div class="label">及格率</div></div></el-col>
      </el-row>
    </div>

    <div class="page-card">
      <div class="toolbar" style="justify-content:center">
        <el-radio-group v-model="period" @change="load">
          <el-radio-button value="all">总榜</el-radio-button>
          <el-radio-button value="week">本周</el-radio-button>
          <el-radio-button value="month">近30天</el-radio-button>
        </el-radio-group>
        <el-select v-model="limit" style="width:140px" @change="load">
          <el-option label="TOP 10" :value="10" />
          <el-option label="TOP 20" :value="20" />
          <el-option label="TOP 50" :value="50" />
        </el-select>
        <el-button type="danger" @click="load">立即查询</el-button>
      </div>

      <el-table :data="rows" stripe size="small" v-loading="loading">
        <el-table-column label="排名" width="80" align="center">
          <template #default="{ $index }">
            <span v-if="$index < 3" class="medal">{{ ['🥇','🥈','🥉'][$index] }}</span>
            <span v-else>{{ $index + 1 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="考生" min-width="140">
          <template #default="{ row }">
            <div class="who">
              <el-avatar :size="32">{{ (row.name||'未').charAt(0) }}</el-avatar>
              <span>{{ row.name || '匿名考生' }}</span>
              <el-tag v-if="row.name === userStore.displayName" size="small" type="success">我</el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="className" label="班级" width="130" align="center">
          <template #default="{ row }">{{ row.className || '—' }}</template>
        </el-table-column>
        <el-table-column prop="value" label="参考次数" width="100" align="center" />
        <el-table-column prop="maxScore" label="最高分" width="90" align="center" />
        <el-table-column label="平均分" width="110" align="center">
          <template #default="{ row }"><strong class="score">{{ row.avgScore }}</strong></template>
        </el-table-column>
        <el-table-column label="及格率" width="150" align="center">
          <template #default="{ row }">
            <el-progress :percentage="row.passRate || 0" :color="(row.passRate||0) >= 60 ? '#2fa36b' : '#e8963a'" />
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="!rows.length && !loading" description="暂无排行榜数据，快去参加考试吧！" />
    </div>

    <div class="tip">排行榜按平均分排序，同分依次比较最高分、参考次数；支持总榜与近30天榜单。</div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { statRanking, examRecords } from '../api'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const limit = ref(10)
const period = ref('all')
const rows = ref([])
const loading = ref(false)
const mine = ref({ count:0, avg:0, max:0, passRate:0 })

async function loadMine() {
  if (!userStore.isStudent) return
  const r = await examRecords({ studentName: userStore.displayName, pageSize: 200 })
  const list = (r.data?.records || []).filter(x => x.status === 1 || x.status === 2)
  if (!list.length) return
  const scores = list.map(x => x.totalScore || 0)
  mine.value = {
    count: list.length,
    avg: Math.round(scores.reduce((a,b) => a+b, 0) / scores.length),
    max: Math.max(...scores),
    passRate: Math.round(scores.filter(s => s >= 60).length * 100 / scores.length)
  }
}

async function load() {
  loading.value = true
  try {
    const res = await statRanking(limit.value, period.value)
    rows.value = (res.data || []).map(x => ({
      name: x.name || '匿名考生', className: x.className,
      value: x.value, avgScore: x.avgScore, maxScore: x.maxScore, passRate: x.passRate
    }))
  } finally { loading.value = false }
}

onMounted(async () => { await Promise.all([load(), loadMine()]) })
</script>

<style scoped>
.rank-header {
  text-align: center; padding: 28px 0 20px;
  background: linear-gradient(135deg,#5b7ede,#7b6fe0);
  border-radius: 12px; color: #fff; margin-bottom: 16px;
}
.crown { font-size: 42px; }
.rank-header h2 { margin: 6px 0; font-size: 26px; }
.rank-header p { margin: 0; opacity: .85; }
.mine { background:#f7f9fe; border-radius:10px; padding:14px; text-align:center; }
.mine .num { font-size:24px; font-weight:700; color:#5b7ede; }
.mine .label { font-size:12px; color:#909399; margin-top:4px; }
.who { display:flex; align-items:center; gap:8px; }
.medal { font-size:20px; }
.score { color:#e0526a; font-size:16px; }
.tip { text-align: center; color: #909399; font-size: 13px; margin-top: 16px; }
</style>
