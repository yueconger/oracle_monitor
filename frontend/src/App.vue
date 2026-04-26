<template>
  <el-container style="height: 100vh;">
    <el-aside width="240px">
      <el-menu router :default-active="$route.path">
        <el-menu-item index="/dashboard"><el-icon><Monitor /></el-icon>仪表盘</el-menu-item>
        <el-menu-item index="/sql"><el-icon><Search /></el-icon>SQL监控</el-menu-item>
        <el-menu-item index="/sessions"><el-icon><User /></el-icon>会话监控</el-menu-item>
        <el-menu-item index="/datadict"><el-icon><Document /></el-icon>数据字典</el-menu-item>
      </el-menu>
    </el-aside>
    <el-main>
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { Monitor, Search, User, Document } from '@element-plus/icons-vue'
</script>

<style>
body { margin: 0; }
.el-aside { background: #304156; }
.el-menu { border-right: none; background: #304156; }
.el-menu-item { color: #bfcbd9 !important; }
.el-menu-item.is-active { background: #409eff !important; color: #fff !important; }
</style>