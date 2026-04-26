<template>
  <div class="session-list">
    <h2>活跃会话 (最近采集)</h2>
    <el-table :data="sessions" stripe border style="width: 100%">
      <el-table-column prop="sid" label="SID" width="80"/>
      <el-table-column prop="serial" label="Serial" width="80"/>
      <el-table-column prop="username" label="用户名" width="120"/>
      <el-table-column prop="status" label="状态" width="100"/>
      <el-table-column prop="sql_id" label="SQL_ID" width="100"/>
      <el-table-column prop="wait_event" label="等待事件" show-overflow-tooltip min-width="200"/>
      <el-table-column prop="wait_class" label="等待类别" width="150"/>
      <el-table-column prop="last_call_et" label="已运行秒数" sortable width="120"/>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const sessions = ref([])

async function fetchSessions() {
  const res = await axios.get('/sessions/active')
  sessions.value = res.data
}

onMounted(fetchSessions)
</script>