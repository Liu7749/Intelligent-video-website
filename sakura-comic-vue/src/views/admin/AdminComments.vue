<template>
  <div>
    <div style="margin-bottom:8px">记录数：{{ comments.length }}</div>
    <pre v-if="comments.length>0" style="max-height:160px; overflow:auto; background:#f6f8fa; padding:8px">{{ JSON.stringify(comments[0], null, 2) }}</pre>
    <el-table :data="comments" style="width: 100%">
      <el-table-column prop="id" label="ID" width="80"/>
      <el-table-column prop="user_name" label="用户"/>
      <el-table-column prop="body" label="内容"/>
      <el-table-column prop="time" label="时间" width="140"/>
      <el-table-column label="操作" width="180">
        <template #default="{row}">
          <el-button size="small" type="danger" @click="deleteComment(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script>
import { listCommentsAdmin, deleteCommentAdmin } from '../../apis/admin'

export default {
  name: 'AdminComments',
  data() { return { comments: [] } },
  methods: {
    fetch() {
      listCommentsAdmin().then(r => {
        console.log('ADMIN COMMENTS response:', r)
        try {
          const payload = (r && (r._payload || r.data || (r.data && r.data.data))) || []
          this.comments = Array.isArray(payload) ? payload : (Array.isArray(payload.data) ? payload.data : [])
          if (!this.comments || this.comments.length === 0) {
            fetch('http://127.0.0.1:5000/debug/raw_comments', { credentials: 'include' })
              .then(res => res.json())
              .then(js => {
                if (js && js.code === 200 && Array.isArray(js.data)) {
                  this.comments = js.data
                }
              }).catch(e => console.warn('fallback debug/raw_comments failed', e))
          }
        } catch (e) {
          this.comments = []
        }
      }).catch(err => { console.error('ADMIN COMMENTS fetch error', err); this.comments = [] })
    },
    deleteComment(row) { this.$confirm('确认删除评论？').then(()=>{ deleteCommentAdmin(row.id).then(()=>{ this.$message.success('已删除'); this.fetch() }) }) }
  },
  mounted() { this.fetch() }
}
</script>
