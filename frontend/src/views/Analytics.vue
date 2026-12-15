<template>
  <div>
    <div class="page-card" style="padding:0">
      <div class="gradient-header" style="border-radius:12px 12px 0 0;margin:0">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:12px">
          <div>
            <h2 style="margin:0 0 6px">学情统计分析</h2>
            <p style="margin:0;opacity:.85">基于真实考试作答数据，洞察知识点掌握情况</p>
          </div>
          <el-button v-if="userStore.isTeacher" size="small" @click="refreshStats">刷新统计缓存</el-button>
        </div>
      </div>
    </div>

    <el-row :gutter="16">
      <el-col :span="12">
        <div class="page-card">
          <h3 class="page-title">知识点题目分布（扇形图）</h3>
          <div ref="pieRef" class="chart-box"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="page-card">
          <h3 class="page-title">错题分布（柱状图）</h3>
          <div ref="wrongRef" class="chart-box"></div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16">
      <el-col :span="12">
        <div class="page-card">
          <h3 class="page-title">知识点掌握度（雷达图）</h3>
          <div ref="radarRef" class="chart-box"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="page-card">
          <h3 class="page-title">知识点层级结构（树状图）</h3>
          <div ref="treeRef" class="chart-box"></div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16">
      <el-col :span="12">
        <div class="page-card">
          <h3 class="page-title">难度维度分析（题量 / 正确率 双轴）</h3>
          <div ref="difficultyRef" class="chart-box"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="page-card">
          <h3 class="page-title">题型维度分析（南丁格尔玫瑰图）</h3>
          <div ref="typeRef" class="chart-box"></div>
        </div>
      </el-col>
    </el-row>

    <div class="page-card">
      <h3 class="page-title">知识点掌握趋势（前期 vs 近期正确率）</h3>
      <p style="font-size:12px;color:#909399;margin:-4px 0 8px">把每个知识点的作答按时间分前后两半，对比正确率，正值代表进步、负值代表退步。仅统计作答≥4次的知识点。</p>
      <div ref="trendRef" class="chart-box" style="height:340px"></div>
    </div>

    <div class="page-card">
      <h3 class="page-title">薄弱知识点诊断</h3>
      <el-alert v-if="weakList.length === 0" type="success" :closable="false"
        title="当前没有正确率低于 60% 的薄弱知识点，继续保持！" show-icon />
      <template v-else>
        <el-alert type="warning" :closable="false" show-icon style="margin-bottom:12px"
          :title="'共诊断出 ' + weakList.length + ' 个薄弱知识点，建议优先加强练习'" />
        <div class="weak-list">
          <div v-for="(w, i) in weakList" :key="w.name" class="weak-item">
            <div class="weak-rank">{{ i + 1 }}</div>
            <div class="weak-info">
              <div class="weak-name">{{ w.name }}</div>
              <div class="weak-meta">作答 {{ w.value }} 次 · 建议增加该知识点的刷题量</div>
            </div>
            <el-progress type="dashboard" :percentage="w.rate || 0" :width="64"
              :color="(w.rate || 0) < 40 ? '#e0526a' : '#e8963a'" />
          </div>
        </div>
      </template>
    </div>

    <div class="page-card">
      <h3 class="page-title">热门题目推荐 TOP 10</h3>
      <el-table :data="hotQuestions" stripe size="small">
        <el-table-column type="index" label="排名" width="60" align="center" />
        <el-table-column prop="title" label="题目" show-overflow-tooltip />
        <el-table-column prop="knowledge" label="知识点" width="130" />
        <el-table-column prop="answerCount" label="作答次数" width="100" align="center" />
        <el-table-column prop="correctRate" label="正确率" width="120" align="center">
          <template #default="{ row }">
            <el-progress :percentage="row.correctRate || 0" :color="row.correctRate >= 60 ? '#2fa36b' : '#e0526a'" />
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { useUserStore } from '../stores/user'
import {
  statKnowledgeDistribution, statWrongDistribution,
  statKnowledgeMastery, statHotQuestions, categoryTree,
  statDifficultyAnalysis, statTypeAnalysis, statWeakKnowledge, statMasteryTrend, statRefresh
} from '../api'

const userStore = useUserStore()
const pieRef = ref(), wrongRef = ref(), radarRef = ref(), treeRef = ref()
const difficultyRef = ref(), typeRef = ref(), trendRef = ref()
const hotQuestions = ref([])
const weakList = ref([])
const charts = []

async function refreshStats() {
  try {
    const r = await statRefresh()
    ElMessage.success(`已刷新 ${r.data} 条统计缓存`)
    location.reload()
  } catch (e) { /* 拦截器已提示 */ }
}

onMounted(async () => {
  const [dist, wrong, mastery, hot, tree, difficulty, type, weak, trend] = await Promise.all([
    statKnowledgeDistribution(), statWrongDistribution(),
    statKnowledgeMastery(), statHotQuestions(10), categoryTree(),
    statDifficultyAnalysis(), statTypeAnalysis(), statWeakKnowledge(), statMasteryTrend()
  ])

  const distData = (dist.data || []).filter(x => x.name && x.value > 0)
  const wrongData = (wrong.data || []).filter(x => x.name && x.value > 0)
  const masteryData = (mastery.data || []).filter(x => x.knowledge)
  const difficultyData = (difficulty.data || []).filter(x => x.name)
  const typeData = (type.data || []).filter(x => x.name && x.value > 0)
  hotQuestions.value = hot.data || []
  weakList.value = weak.data || []

  await nextTick()

  // 扇形图：知识点分布
  const pie = echarts.init(pieRef.value)
  pie.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} 题 ({d}%)' },
    legend: { type: 'scroll', orient: 'vertical', right: 0, top: 'center', textStyle: { fontSize: 11 } },
    series: [{
      type: 'pie', radius: ['35%', '65%'], center: ['38%', '50%'],
      data: distData.map(x => ({ name: x.name, value: x.value })),
      label: { formatter: '{b}\n{c}', fontSize: 11 },
      itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 }
    }],
    color: ['#5b7ede','#7b6fe0','#2fa36b','#e8963a','#e0526a','#3aa7b5','#b07de0','#6fa8dc']
  })
  charts.push(pie)

  // 柱状图：错题分布
  const bar = echarts.init(wrongRef.value)
  bar.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 10, right: 20, bottom: 5, containLabel: true },
    xAxis: { type: 'category', data: wrongData.map(x => x.name), axisLabel: { rotate: 30, fontSize: 11 } },
    yAxis: { type: 'value', name: '错题数' },
    series: [{
      type: 'bar', data: wrongData.map(x => x.value),
      itemStyle: { color: new echarts.graphic.LinearGradient(0,0,0,1,[
        {offset:0,color:'#f07c8c'},{offset:1,color:'#e0526a'}]) },
      barRadius: [6,6,0,0]
    }]
  })
  charts.push(bar)

  // 雷达图：掌握度
  const radar = echarts.init(radarRef.value)
  radar.setOption({
    tooltip: {},
    radar: {
      indicator: masteryData.map(x => ({ name: x.knowledge, max: 100 })),
      radius: '65%', splitNumber: 4,
      axisName: { fontSize: 11, color: '#606266' }
    },
    series: [{
      type: 'radar',
      data: [{ value: masteryData.map(x => x.mastery), name: '掌握度(%)',
        areaStyle: { color: 'rgba(91,126,222,.25)' },
        lineStyle: { color: '#5b7ede', width: 2 },
        itemStyle: { color: '#5b7ede' } }]
    }]
  })
  charts.push(radar)

  // 树状图：知识点层级
  const treeChart = echarts.init(treeRef.value)
  const treeData = (tree.data || []).map(n => ({
    name: n.name,
    children: (n.children || []).map(c => ({ name: c.name }))
  }))
  treeChart.setOption({
    tooltip: { trigger: 'item' },
    series: [{
      type: 'tree', data: treeData,
      left: '6%', right: '22%', top: '2%', bottom: '2%',
      symbolSize: 7,
      edgeShape: 'curve',
      initialTreeDepth: -1,
      label: { position: 'left', verticalAlign: 'middle', align: 'right', fontSize: 12 },
      leaves: { label: { position: 'right', verticalAlign: 'middle', align: 'left', fontSize: 11 } },
      expandAndCollapse: true,
      itemStyle: { color: '#7b6fe0' },
      lineStyle: { color: '#b8c4e0' }
    }]
  })
  charts.push(treeChart)

  // 双轴图：难度题量 + 正确率
  const diffChart = echarts.init(difficultyRef.value)
  diffChart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: ['题目数', '正确率'], top: 0, textStyle: { fontSize: 11 } },
    grid: { left: 10, right: 20, bottom: 5, top: 40, containLabel: true },
    xAxis: { type: 'category', data: difficultyData.map(x => x.name) },
    yAxis: [
      { type: 'value', name: '题目数' },
      { type: 'value', name: '正确率%', min: 0, max: 100 }
    ],
    series: [
      { name: '题目数', type: 'bar', barWidth: '35%',
        data: difficultyData.map(x => x.value),
        itemStyle: { color: new echarts.graphic.LinearGradient(0,0,0,1,[
          {offset:0,color:'#7b9bef'},{offset:1,color:'#5b7ede'}]), borderRadius:[6,6,0,0] } },
      { name: '正确率', type: 'line', yAxisIndex: 1, smooth: true,
        data: difficultyData.map(x => x.rate || 0),
        lineStyle: { color: '#e8963a', width: 3 }, itemStyle: { color: '#e8963a' },
        symbolSize: 9, label: { show: true, formatter: '{c}%', fontSize: 11 } }
    ]
  })
  charts.push(diffChart)

  // 南丁格尔玫瑰图：题型分布
  const typeChart = echarts.init(typeRef.value)
  typeChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} 题 ({d}%)' },
    legend: { orient: 'vertical', right: 0, top: 'center', textStyle: { fontSize: 11 } },
    series: [{
      type: 'pie', radius: [20, 110], center: ['38%', '52%'], roseType: 'area',
      data: typeData.map(x => ({ name: x.name, value: x.value })),
      itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
      label: { fontSize: 11 }
    }],
    color: ['#5b7ede','#2fa36b','#e8963a','#b07de0']
  })
  charts.push(typeChart)

  // 掌握趋势：前后半程正确率对比（分组横向条形图）
  const trendData = (trend.data || []).filter(x => x.knowledge)
  const trendChart = echarts.init(trendRef.value)
  trendChart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' },
      formatter: params => {
        const name = params[0]?.name || ''
        let s = name + '<br/>'
        params.forEach(p => { s += `${p.marker}${p.seriesName}: ${p.value}%<br/>` })
        const d = trendData.find(x => x.knowledge === name)
        if (d) s += `<b>变化：${d.delta > 0 ? '+' : ''}${d.delta}%</b>`
        return s
      } },
    legend: { data: ['前期正确率', '近期正确率'], top: 0 },
    grid: { left: 100, right: 40, top: 36, bottom: 20 },
    xAxis: { type: 'value', max: 100, axisLabel: { formatter: '{value}%' } },
    yAxis: { type: 'category', data: trendData.map(x => x.knowledge), axisLabel: { fontSize: 11 } },
    series: [
      { name: '前期正确率', type: 'bar', data: trendData.map(x => x.earlyRate || 0),
        itemStyle: { color: '#a9b4c8', borderRadius: [0, 4, 4, 0] } },
      { name: '近期正确率', type: 'bar', data: trendData.map(x => x.recentRate || 0),
        itemStyle: { color: '#5b7ede', borderRadius: [0, 4, 4, 0] } }
    ]
  })
  charts.push(trendChart)

  window.addEventListener('resize', () => charts.forEach(c => c.resize()))
})
</script>

<style scoped>
.weak-list { display: flex; flex-direction: column; gap: 10px; }
.weak-item { display: flex; align-items: center; gap: 14px; padding: 10px 14px;
  background: #fafbfe; border: 1px solid #eef1f8; border-radius: 8px; }
.weak-rank { width: 28px; height: 28px; flex: 0 0 28px; border-radius: 50%;
  background: #e0526a; color: #fff; font-size: 13px; font-weight: 700;
  display: flex; align-items: center; justify-content: center; }
.weak-info { flex: 1; min-width: 0; }
.weak-name { font-size: 14px; font-weight: 600; color: #303133; }
.weak-meta { font-size: 12px; color: #909399; margin-top: 3px; }
</style>
