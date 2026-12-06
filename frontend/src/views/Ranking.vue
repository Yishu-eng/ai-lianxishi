<template>
  <div>
    <div class="rank-header">
      <div class="crown">🏆</div>
      <h2>考试排行榜</h2>
      <p>挑战自我，勇夺榜首！看看学霸们的成绩吧 ✨</p>
    </div>

    <div class="page-card">
      <div class="toolbar" style="justify-content:center">
        <el-select v-model="limit" style="width:140px">
          <el-option label="TOP 10" :value="10" />
          <el-option label="TOP 20" :value="20" />
          <el-option label="TOP 50" :value="50" />
        </el-select>
        <el-button type="danger" @click="load">🔍 立即查询</el-button>
      </div>

      <div v-if="rows.length" class="rank-list">
        <div v-for="(r, i) in rows" :key="r.name" class="rank-row" :class="'rank-' + (i+1)">
          <div class="rank-no">
            <span v-if="i < 3" class="medal">{{ ['🥇','🥈','🥉'][i] }}</span>
            <span v-else>{{ i + 1 }}</span>
          </div>
          <el-avatar :size="44" class="rank-avatar">{{ r.name.charAt(0) }}</el-avatar>
          <div class="rank-name">{{ r.name }}</div>
          <div class="rank-meta">参考 {{ r.value }} 次 · 最高 {{ r.maxScore }} 分</div>
          <div class="rank-score">{{ r.avgScore }}<span> 分</span></div>
        </div>
      </div>
      <el-empty v-else description="暂无排行榜数据，快去参加考试吧！" />
    </div>

    <div class="tip">💡 每一次成绩都是我们成长的印记，完成学习里程碑！</div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { statRanking } from '../api'

const limit = ref(10)
const rows = ref([])

async function load() {
  const res = await statRanking(limit.value)
  rows.value = (res.data || []).map(x => ({
    name: x.name || '匿名考生',
    value: x.value,
    avgScore: x.avgScore,
    maxScore: x.maxScore
  }))
}
onMounted(load)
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
.rank-list { display: flex; flex-direction: column; gap: 8px; }
.rank-row {
  display: flex; align-items: center; gap: 16px; padding: 12px 20px;
  border-radius: 10px; background: #f7f9fe;
}
.rank-row.rank-1 { background: linear-gradient(90deg,#fff6d9,#fff); border: 1px solid #f5d98a; }
.rank-row.rank-2 { background: linear-gradient(90deg,#eef1f5,#fff); border: 1px solid #d5dbe3; }
.rank-row.rank-3 { background: linear-gradient(90deg,#fbe9dd,#fff); border: 1px solid #e8c4a8; }
.rank-no { width: 40px; font-size: 18px; font-weight: 700; text-align: center; color: #606266; }
.medal { font-size: 24px; }
.rank-avatar { background: linear-gradient(135deg,#5b7ede,#7b6fe0); color:#fff; }
.rank-name { font-size: 16px; font-weight: 600; flex: 0 0 120px; }
.rank-meta { font-size: 13px; color: #909399; flex: 1; }
.rank-score { font-size: 24px; font-weight: 700; color: #e0526a; }
.rank-score span { font-size: 13px; color: #909399; }
.tip { text-align: center; color: #909399; font-size: 13px; margin-top: 16px; }
</style>
