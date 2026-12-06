<template>
  <div>
    <div class="page-card" style="padding:0">
      <div class="gradient-header" style="border-radius:12px 12px 0 0;margin:0">
        <h2 style="margin:0 0 6px">学情统计分析</h2>
        <p style="margin:0;opacity:.85">基于真实考试作答数据，洞察知识点掌握情况</p>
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
import * as echarts from 'echarts'
import {
  statKnowledgeDistribution, statWrongDistribution,
  statKnowledgeMastery, statHotQuestions, categoryTree
} from '../api'

const pieRef = ref(), wrongRef = ref(), radarRef = ref(), treeRef = ref()
const hotQuestions = ref([])
const charts = []

onMounted(async () => {
  const [dist, wrong, mastery, hot, tree] = await Promise.all([
    statKnowledgeDistribution(), statWrongDistribution(),
    statKnowledgeMastery(), statHotQuestions(10), categoryTree()
  ])

  const distData = (dist.data || []).filter(x => x.name && x.value > 0)
  const wrongData = (wrong.data || []).filter(x => x.name && x.value > 0)
  const masteryData = (mastery.data || []).filter(x => x.knowledge)
  hotQuestions.value = hot.data || []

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

  window.addEventListener('resize', () => charts.forEach(c => c.resize()))
})
</script>
