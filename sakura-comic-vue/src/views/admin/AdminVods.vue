<template>
  <div>
    <div style="margin-bottom:8px">记录数：{{ vods.length }}</div>
    <pre v-if="vods.length>0" style="max-height:160px; overflow:auto; background:#f6f8fa; padding:8px">{{ JSON.stringify(vods[0], null, 2) }}</pre>
    <el-button type="primary" @click="createVod">添加视频</el-button>
    <el-table :data="vods" style="width: 100%; margin-top: 10px">
      <el-table-column prop="id" label="ID" width="80"/>
      <el-table-column prop="vod_name" label="名称"/>
      <el-table-column prop="vod_time" label="时间" width="160"/>
      <el-table-column label="操作" width="200">
        <template #default="{row}">
          <el-button size="small" @click="editVod(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteVod(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script>
import { listVodsAdmin, createVodApi, updateVodApi, deleteVodApi } from '../../apis/admin'

export default {
  name: 'AdminVods',
  data() { return { vods: [] } },
  methods: {
    fetch() {
      listVodsAdmin().then(r => {
        console.log('ADMIN VODS response:', r)
        try {
          // 优先使用统一字段 _payload（由拦截器构造），否则回退到常见位置
          const payload = (r && (r._payload || r.data || (r.data && r.data.data))) || []
          // 有时 r.data 直接就是数组
          let arr = Array.isArray(payload) ? payload : (Array.isArray(payload.data) ? payload.data : [])
          // 为避免一次性渲染巨量数据（开发时调试），先截取前 200 条用于确认 UI 能否显示
          this.vods = arr.slice(0, 200)
          console.log('ADMIN VODS parsed payload length (original):', Array.isArray(arr) ? arr.length : 'not-array', 'using slice length:', this.vods.length, 'r._payload sample:', r && r._payload && r._payload[0])

          // 如果没有数据，尝试访问后端 admin API 绝对地址（携带 token）以及 debug 路由作为回退，帮助排查是否为同源/代理问题
          if (!this.vods || this.vods.length === 0) {
            let tok = localStorage.getItem('token') || ''
            if (tok && typeof tok === 'string' && !tok.startsWith('JWT ')) tok = 'JWT ' + tok
            // 直接请求 /admin/vods（带 Authorization）
            fetch('http://127.0.0.1:5000/admin/vods', { method: 'GET', headers: { 'Authorization': tok }, credentials: 'include' })
              .then(res => res.json())
              .then(js => {
                console.log('direct admin/vods absolute response:', js)
                if (js && js.code === 200 && Array.isArray(js.data)) {
                  this.vods = js.data
                  return
                }
                // 如果 direct admin/vods 也没有数据，再尝试 debug 路由
                return fetch('http://127.0.0.1:5000/debug/raw_vods', { credentials: 'include' })
                  .then(res2 => res2.json())
                  .then(js2 => {
                    console.log('fallback debug/raw_vods response:', js2)
                    if (js2 && js2.code === 200 && Array.isArray(js2.data)) {
                      this.vods = js2.data
                    }
                  }).catch(e => console.warn('fallback debug/raw_vods failed', e))
              }).catch(e => console.warn('direct admin/vods failed', e))
          }
        } catch (e) {
          this.vods = []
        }
      }).catch(err => { console.error('ADMIN VODS fetch error', err); this.vods = [] })
    },
    createVod() {
      this.$prompt('输入视频标题', '添加视频').then(({value}) => {
        createVodApi({ vod_name: value }).then(() => { this.$message.success('已创建'); this.fetch() })
      })
    },
    editVod(row) {
      this.$prompt('编辑视频标题', '编辑视频', { inputValue: row.vod_name }).then(({value}) => {
        updateVodApi(row.id, { vod_name: value }).then(() => { this.$message.success('已更新'); this.fetch() })
      })
    },
    deleteVod(row) { this.$confirm('确认删除？').then(()=>{ deleteVodApi(row.id).then(()=>{ this.$message.success('已删除'); this.fetch() }) }) }
  },
  mounted() { this.fetch() }
}
</script>
