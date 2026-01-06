<template>
  <div class="admin-page">
    <el-container>
      <el-aside width="200px">
        <el-menu default-active="users" router>
          <el-menu-item index="/admin/users">用户管理</el-menu-item>
          <el-menu-item index="/admin/vods">视频管理</el-menu-item>
          <el-menu-item index="/admin/comments">评论管理</el-menu-item>
          <el-menu-item index="/admin/live">直播管理</el-menu-item>
        </el-menu>
      </el-aside>
      <el-container>
        <el-header>
          <h3>管理后台</h3>
        </el-header>
        <el-main>
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script>
export default {
  name: 'Admin'
}
</script>

<style scoped>
.admin-page { padding: 10px }
</style>
