<template>
  <div>
    <div class="gradient-header">
      <h2 style="margin:0 0 6px">{{ greeting }}，{{ store.displayName }}！</h2>
      <p style="margin:0;opacity:.85">欢迎来到 AI 链习室，今天也要元气满满地学习呀 ✨</p>
    </div>

    <el-row :gutter="16">
      <el-col :span="6" v-for="c in cards" :key="c.label">
        <div class="stat-card">
          <div :style="{background:c.bg, color:c.color}" class="icon-box">
            <el-icon :size="24"><component :is="c.icon" /></el-icon>
          </div>
          <div>
            <div class="num">{{ c.value }}</div>
            <div class="label">{{ c.label }}</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top:16px">
      <el-col :span="14">
        <div class="page-card">
          <h3 class="page-title">知识点题目分布</h3>
          <div ref="distRef" class="chart-box"></div>
        </div>
      </el-col>
      <el-col :span="10">
        <div class="page-card">
          <h3 class="page-title">快捷入口</h3>
          <div class="quick-grid">
            <div v-for="q in quick" :key="q.title" class="quick-item" @click="$router.push(q.path)">
              <el-icon :size="26" :color="q.color"><component :is="q.icon" /></el-icon>
              <span>{{ q.title }}</span>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { useUserStore } from '../stores/user'
import { statOverview, statKnowledgeDistribution } from '../api'

const store = useUserStore()
const distRef = ref()
const overview = ref({})
const distribution = ref([])

const greeting = computed(() => {
  const h = new Date().getHours()
  return h < 12 ? '早上好' : h < 18 ? '下午好' : '晚上好'
})

const cards = computed(() => [
  { label: '系统用户', value: overview.value.userCount ?? '-', icon: 'User', bg: '#eef2ff', color: '#5b7ede' },
  { label: '题目总数', value: overview.value.questionCount ?? '-', icon: 'Document', bg: '#e8f7f0', color: '#2fa36b' },
  { label: '试卷数量', value: overview.value.paperCount ?? '-', icon: 'Files', bg: '#fff4e5', color: '#e8963a' },
  { label: '考试次数', value: overview.value.examCount ?? '-', icon: 'EditPen', bg: '#fdeef0', color: '#e0526a' }
])

const quick = computed(() => store.isTeacher
  ? [
      { title: '题目管理', path: '/questions', icon: 'Document', color: '#5b7ede' },
      { title: '试卷管理', path: '/papers', icon: 'Files', color: '#2fa36b' },
      { title: '考试管理', path: '/exam-manage', icon: 'EditPen', color: '#e8963a' },
      { title: '统计分析', path: '/analytics', icon: 'TrendCharts', color: '#7b6fe0' }
    ]
  : [
      { title: '在线刷题', path: '/practice', icon: 'Reading', color: '#5b7ede' },
      { title: '我的考试', path: '/my-exams', icon: 'EditPen', color: '#2fa36b' },
      { title: '错题本', path: '/wrong-book', icon: 'Warning', color: '#e0526a' },
      { title: '排行榜', path: '/ranking', icon: 'Trophy', color: '#e8963a' }
    ])

onMounted(async () => {
  const [o, d] = await Promise.all([statOverview(), statKnowledgeDistribution()])
  overview.value = o.data || {}
  distribution.value = (d.data || []).filter(x => x.name && x.value > 0)
  await nextTick()
  const chart = echarts.init(distRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 10, right: 20, bottom: 5, containLabel: true },
    xAxis: { type: 'category', data: distribution.value.map(x => x.name), axisLabel: { rotate: 30, fontSize: 11 } },
    yAxis: { type: 'value' },
    series: [{
      type: 'bar',
      data: distribution.value.map(x => x.value),
      itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#7b6fe0' }, { offset: 1, color: '#5b7ede' }
      ]) },
      barRadius: [6, 6, 0, 0]
    }]
  })
  window.addEventListener('resize', () => chart.resize())
})
</script>

<style scoped>
.icon-box { width: 52px; height: 52px; border-radius: 12px; display: flex; align-items: center; justify-content: center; }
.quick-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.quick-item {
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px;
  height: 100px; border-radius: 12px; background: #f7f9fe; cursor: pointer;
  transition: transform .2s, box-shadow .2s; font-size: 14px; color: #4a5568;
}
.quick-item:hover { transform: translateY(-3px); box-shadow: 0 6px 18px rgba(74,108,183,.15); }
</style>
