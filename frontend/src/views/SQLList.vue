<template>
  <div class="sql-list">
    <h2>TOP SQL (最近采集)</h2>
    <el-table :data="sqlList" stripe border style="width: 100%">
      <el-table-column prop="sql_id" label="SQL_ID" width="100"/>
      <el-table-column prop="sql_text" label="SQL 文本" show-overflow-tooltip min-width="300"/>
      <el-table-column prop="elapsed_time" label="总耗时 (us)" sortable width="120"/>
      <el-table-column prop="cpu_time" label="CPU时间 (us)" sortable width="120"/>
      <el-table-column prop="disk_reads" label="磁盘读取" sortable width="100"/>
      <el-table-column prop="executions" label="执行次数" sortable width="100"/>
      <el-table-column label="操作" width="100">
        <template #default="scope">
          <el-button type="primary" size="small" @click="viewSqlDetail(scope.row.sql_id)">详情</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const sqlList = ref([])

async function fetchSQL() {
  const res = await axios.get('/sql/top', { params: { limit: 30 } })
  sqlList.value = res.data
}

function viewSqlDetail(sqlId) {
  // 可以扩展跳转到 SQL 详情页面
  console.log('查看 SQL 详情:', sqlId)
}

onMounted(fetchSQL)
</script>