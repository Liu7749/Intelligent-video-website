<template>
  <div>
    <div style="margin-bottom:8px">记录数：{{ users.length }}</div>
    <pre v-if="users.length>0" style="max-height:160px; overflow:auto; background:#f6f8fa; padding:8px">{{ JSON.stringify(users[0], null, 2) }}</pre>
    <el-table :data="users" style="width: 100%">
      <el-table-column prop="id" label="ID" width="80"/>
      <el-table-column prop="name" label="用户名"/>
      <el-table-column prop="is_admin" label="管理员" width="120">
        <template #default="{row}">
          <el-switch v-model="row.is_admin" @change="toggleAdmin(row)" />
        </template>
      </el-table-column>
      <el-table-column label="操作" width="220">
        <template #default="{row}">
          <el-button size="small" type="primary" @click="editUser(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteUser(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script>
import { getAdminUsers, updateUser, deleteUser } from '../../apis/admin'

export default {
  name: 'AdminUsers',
  data() {
    return { users: [] }
  },
  methods: {
    fetch() {
      getAdminUsers().then(res => {
        console.log('ADMIN USERS response:', res)
        try {
          const payload = (res && (res._payload || res.data || (res.data && res.data.data))) || []
          this.users = Array.isArray(payload) ? payload : (Array.isArray(payload.data) ? payload.data : [])
          if (!this.users || this.users.length === 0) {
            fetch('http://127.0.0.1:5000/debug/raw_users', { credentials: 'include' })
              .then(res2 => res2.json())
              .then(js => {
                if (js && js.code === 200 && Array.isArray(js.data)) {
                  this.users = js.data
                }
              }).catch(e => console.warn('fallback debug/raw_users failed', e))
          }
        } catch (e) {
          this.users = []
        }
      }).catch(err => { console.error('ADMIN USERS fetch error', err); this.users = [] })
    },
    toggleAdmin(row) {
      updateUser(row.id, { is_admin: row.is_admin }).then(() => this.$message.success('更新成功'))
    },
    editUser(row) {
      this.$prompt('输入新用户名', '编辑用户', {
        inputValue: row.name
      }).then(({value}) => {
        updateUser(row.id, { name: value }).then(() => { this.$message.success('更新成功'); this.fetch() })
      })
    },
    deleteUser(row) {
      this.$confirm('确认删除用户吗？', '删除', { type: 'warning' }).then(() => {
        deleteUser(row.id).then(() => { this.$message.success('删除成功'); this.fetch() })
      })
    }
  },
  mounted() { this.fetch() }
}
</script>
