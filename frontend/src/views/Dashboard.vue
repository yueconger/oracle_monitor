<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6" v-for="card in cards" :key="card.title">
        <el-card shadow="hover">
          <div class="card-header">
            <span>{{ card.title }}</span>
          </div>
          <div class="card-value" :style="{ color: card.color }">
            {{ card.value }} {{ card.unit }}
          </div>
          <div class="card-footer">{{ card.timestamp }}</div>
        </el-card>
      </el-col>
    </el-row>
    <el-row :gutter="20" class="charts-row">
      <el-col :span="14">
        <div ref="cpuChart" style="height:300px;"></div>
      </el-col>
      <el-col :span="10">
        <div ref="waitChart" style="height:300px;"></div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'

const cpuChartRef = ref(null)
const waitChartRef = ref(null)
let cpuChartInstance = null
let waitChartInstance = null
let timer = null

const cards = ref([
  { title: 'CPU使用率', value: '--', unit: '%', color: '#409eff', timestamp: '' },
  { title: '等待率', value: '--', unit: '%', color: '#f56c6c', timestamp: '' },
  { title: '每秒事务数', value: '--', unit: 'TPS', color: '#67c23a', timestamp: '' },
  { title: '响应时间', value: '--', unit: 'ms', color: '#e6a23c', timestamp: '' },
])

async function fetchSummary() {
  const res = await axios.get('/api/dashboard/summary')
  const data = res.data
  if (data === 'no_data') return
  cards.value[0].value = data.cpu_ratio?.toFixed(1) ?? '--'
  cards.value[1].value = data.wait_ratio?.toFixed(1) ?? '--'
  cards.value[2].value = data.tps?.toFixed(2) ?? '--'
  cards.value[3].value = data.response_time?.toFixed(0) ?? '--'
  cards.value.forEach(c => c.timestamp = data.timestamp)
}

async function fetchCpuTimeSeries() {
  const res = await axios.get('/api/dashboard/time-series', { params: { metric: 'Database CPU Time Ratio', minutes: 10 } })
  const series = res.data
  const times = series.map(s => s.time)
  const values = series.map(s => s.value)
  if (!cpuChartInstance) {
    cpuChartInstance = echarts.init(cpuChartRef.value)
  }
  cpuChartInstance.setOption({
    title: { text: 'CPU使用率趋势（近10分钟）' },
    xAxis: { type: 'category', data: times },
    yAxis: { type: 'value', min: 0, max: 100 },
    series: [{ type: 'line', data: values, smooth: true, areaStyle: {} }],
    tooltip: { trigger: 'axis' }
  })
}

async function fetchWaitEvents() {
  const res = await axios.get('/api/dashboard/wait-events')
  const events = res.data
  if (!waitChartInstance) {
    waitChartInstance = echarts.init(waitChartRef.value)
  }
  waitChartInstance.setOption({
    title: { text: 'Top 5 等待事件' },
    series: [{
      type: 'pie',
      data: events.map(e => ({ name: e.event, value: e.value })),
      radius: ['40%', '70%'],
      label: { formatter: '{b}: {c}' }
    }],
    tooltip: { trigger: 'item' }
  })
}

onMounted(() => {
  fetchSummary()
  fetchCpuTimeSeries()
  fetchWaitEvents()
  timer = setInterval(() => {
    fetchSummary()
    fetchCpuTimeSeries()
    fetchWaitEvents()
  }, 15000) // 每15秒刷新
})

onUnmounted(() => {
  clearInterval(timer)
  cpuChartInstance?.dispose()
  waitChartInstance?.dispose()
})
</script>

<style scoped>
.dashboard { padding: 20px; }
.card-header { font-size: 14px; color: #909399; }
.card-value { font-size: 28px; font-weight: bold; margin: 10px 0; }
.card-footer { font-size: 12px; color: #c0c4cc; }
.charts-row { margin-top: 20px; }
</style>