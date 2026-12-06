<template>
  <div>
    <div class="gradient-header">
      <h2 style="margin:0 0 6px">错题本</h2>
      <p style="margin:0;opacity:.85">集中攻克错题，把薄弱知识点变成强项</p>
    </div>
    <div class="page-card">
      <h3 class="page-title">错题知识点分布</h3>
      <div ref="chartRef" class="chart-box" style="height:280px"></div>
    </div>
    <div class="page-card">
      <h3 class="page-title">知识点掌握情况</h3>
      <el-table :data="mastery" stripe size="small">
        <el-table-column prop="knowledge" label="知识点" />
        <el-table-column prop="total" label="作答次数" width="110" align="center" />
        <el-table-column prop="correct" label="答对次数" width="110" align="center" />
        <el-table-column label="掌握度" width="200">
          <template #default="{ row }">
            <el-progress :percentage="row.mastery||0" :color="(row.mastery||0)>=60?'#2fa36b':'#e0526a'" />
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { statWrongDistribution, statKnowledgeMastery } from '../api'

const chartRef=ref(), mastery=ref([])
onMounted(async()=>{
  const [wrong,m]=await Promise.all([statWrongDistribution(),statKnowledgeMastery()])
  mastery.value=(m.data||[]).filter(x=>x.knowledge)
  const data=(wrong.data||[]).filter(x=>x.name&&x.value>0)
  await nextTick()
  const chart=echarts.init(chartRef.value)
  chart.setOption({
    tooltip:{trigger:'item',formatter:'{b}: {c} 道错题 ({d}%)'},
    legend:{type:'scroll',orient:'vertical',right:0,top:'center'},
    series:[{type:'pie',radius:['40%','70%'],center:['35%','50%'],
      data:data.map(x=>({name:x.name,value:x.value})),label:{formatter:'{b}\n{c}',fontSize:11}}],
    color:['#e0526a','#e8963a','#7b6fe0','#5b7ede','#2fa36b','#3aa7b5']
  })
  window.addEventListener('resize',()=>chart.resize())
})
</script>
