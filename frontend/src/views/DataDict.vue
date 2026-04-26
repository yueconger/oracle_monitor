<template>
  <el-container style="height: calc(100vh - 60px);">
    <el-aside width="300px">
      <el-input v-model="searchQuery" placeholder="搜索表/视图..." @keyup.enter="search" clearable>
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-table :data="searchResults" @row-click="selectObject" highlight-current-row stripe>
        <el-table-column prop="owner" label="Owner" width="100"/>
        <el-table-column prop="object_name" label="对象名" />
        <el-table-column prop="object_type" label="类型" width="80"/>
      </el-table>
    </el-aside>
    <el-main>
      <div v-if="selectedObject">
        <h3>{{ selectedObject.owner }}.{{ selectedObject.object_name }}</h3>
        <el-tabs>
          <el-tab-pane label="列信息">
            <el-table :data="columns" stripe height="300">
              <el-table-column prop="column_name" label="列名" width="150"/>
              <el-table-column prop="data_type" label="数据类型" width="150"/>
              <el-table-column prop="nullable" label="可空" width="80"/>
              <el-table-column prop="comments" label="注释"/>
            </el-table>
          </el-tab-pane>
          <el-tab-pane label="标注">
            <el-input type="textarea" v-model="newAnnotation" placeholder="输入标注内容" rows="3"/>
            <el-input v-model="newTags" placeholder="标签（逗号分隔）" style="margin-top:10px"/>
            <el-button type="primary" @click="saveAnnotation" style="margin-top:10px">保存标注</el-button>
            <el-timeline style="margin-top:20px">
              <el-timeline-item v-for="ann in annotations" :key="ann.id">
                <p>{{ ann.annotation }}</p>
                <small>标签: {{ ann.tags }} | {{ ann.updated_at }}</small>
              </el-timeline-item>
            </el-timeline>
          </el-tab-pane>
        </el-tabs>
      </div>
      <div v-else>
        <el-empty description="请选择一个对象查看详情" />
      </div>
    </el-main>
  </el-container>
</template>

<script setup>
import { ref } from 'vue'
import { Search } from '@element-plus/icons-vue'   // 新增
import axios from 'axios'

const searchQuery = ref('')
const searchResults = ref([])
const selectedObject = ref(null)
const columns = ref([])
const annotations = ref([])
const newAnnotation = ref('')
const newTags = ref('')

async function search() {
  console.log('search() called, query:', searchQuery.value)
  if (!searchQuery.value) return
  try {
    const res = await axios.get('/dict/search', { params: { q: searchQuery.value } })
    console.log('response:', res.data)
    searchResults.value = res.data
  } catch (e) {
    console.error(e)
  }
}

async function selectObject(row) {
  selectedObject.value = row
  const res = await axios.get(`/dict/${row.owner}/${row.object_name}`)
  columns.value = res.data.columns
  annotations.value = res.data.annotations
}

async function saveAnnotation() {
  await axios.post('/dict/annotation', {
    owner: selectedObject.value.owner,
    object_name: selectedObject.value.object_name,
    object_type: selectedObject.value.object_type,
    annotation: newAnnotation.value,
    tags: newTags.value,
  })
  newAnnotation.value = ''
  newTags.value = ''
  // 刷新标注
  const res = await axios.get(`/dict/${selectedObject.value.owner}/${selectedObject.value.object_name}`)
  annotations.value = res.data.annotations
}
</script>