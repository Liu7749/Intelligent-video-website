<template>
  <div style="padding: 16px">
    <el-row :gutter="16">
      <el-col :xs="24" :md="16">
        <el-card>
          <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px">
            <div>
              <h2 style="margin:0">{{ session?.title || '直播' }}</h2>
              <p style="margin:4px 0; color:#666">播放地址: {{ session?.hls_url || '未配置' }}</p>
              <p v-if="session?.rtmp_url" style="margin:0; color:#888; font-size:13px">OBS 推流: {{ session.rtmp_url }} / {{ session.stream_key || 'stream_key' }}</p>
            </div>
            <el-tag type="success" v-if="session?.starts_at">开播: {{ session.starts_at }}</el-tag>
          </div>
          <div style="margin-top:12px" v-if="session?.hls_url">
            <VideoPlay :src="session.hls_url" />
          </div>
          <el-empty v-else description="未找到直播流" />
        </el-card>
      </el-col>
      <el-col :xs="24" :md="8">
        <el-card>
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px">
            <h3 style="margin:0">商品货架</h3>
            <el-tag type="info">直播带货</el-tag>
          </div>
          <el-skeleton v-if="loading" :rows="4" animated />
          <div v-else>
            <el-empty v-if="!products.length" description="暂无商品" />
            <el-space direction="vertical" style="width:100%">
              <el-card v-for="p in products" :key="p.id" class="product-card" shadow="never">
                <div style="display:flex; justify-content:space-between; align-items:center">
                  <div>
                    <strong>{{ p.name }}</strong>
                    <p style="margin:4px 0; color:#666">¥{{ p.price }} {{ p.currency || 'CNY' }}</p>
                  </div>
                  <el-button size="small" type="primary" @click="order(p)">下单</el-button>
                </div>
              </el-card>
            </el-space>
          </div>
        </el-card>
      </el-col>
    </el-row>
    <el-row :gutter="16" style="margin-top:12px">
      <el-col :xs="24" :md="12">
        <el-card>
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px">
            <h3 style="margin:0">直播聊天</h3>
            <el-tag type="success">WebSocket</el-tag>
          </div>
          <div class="chat-box">
            <div v-for="(msg, idx) in messages" :key="idx" class="chat-line">
              <strong>{{ msg.user || '游客' }}:</strong>
              <span>{{ msg.text }}</span>
            </div>
          </div>
          <div style="display:flex; gap:8px; margin-top:8px">
            <el-input v-model="chatInput" placeholder="说点什么" @keyup.enter="sendMsg" />
            <el-button type="primary" @click="sendMsg">发送</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { getLiveSession, listLiveProducts, createOrder } from '../apis/live'
import VideoPlay from '../components/VideoPlay.vue'

export default {
  name: 'LivePage',
  components: { VideoPlay },
  props: {
    session_id: String
  },
  data() {
    return {
      session: null,
      products: [],
      loading: false,
      ws: null,
      messages: [],
      chatInput: '',
    }
  },
  methods: {
    async fetchSession() {
      this.loading = true
      try {
        const resp = await getLiveSession(this.session_id)
        this.session = resp.data?.data || resp.data || null
      } catch (e) {
        console.error('fetchSession error:', e)
        this.$message.error('加载直播信息失败')
      } finally {
        this.loading = false
      }
    },
    async fetchProducts() {
      try {
        const resp = await listLiveProducts(this.session_id)
        const data = resp.data?.data || resp.data || []
        this.products = Array.isArray(data) ? data : []
      } catch (e) {
        console.error('fetchProducts error:', e)
        this.products = []
      }
    },
    setupWs() {
      const base = (typeof import.meta !== 'undefined' && import.meta.env && import.meta.env.VITE_WS_BASE) ? import.meta.env.VITE_WS_BASE : 'ws://127.0.0.1:8000/api/live'
      const url = `${base}/${this.session_id}/ws`
      this.ws = new WebSocket(url)
      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          this.messages.push({ user: data.user || '游客', text: data.text || '' })
        } catch (e) { /* ignore */ }
      }
    },
    sendMsg() {
      if (!this.ws || this.ws.readyState !== 1 || !this.chatInput.trim()) return
      this.ws.send(JSON.stringify({ text: this.chatInput }))
      this.chatInput = ''
    },
    async order(product) {
      try {
        await createOrder(this.session_id, { product_id: product.id, quantity: 1 })
        this.$message.success('下单成功')
      } catch (e) {
        this.$message.error('下单失败')
      }
    }
  },
  created() {
    this.fetchSession()
    this.fetchProducts()
    this.setupWs()
  }
}
</script>

<style scoped>
.product-card { padding: 10px; }
.chat-box { border:1px solid #eee; min-height:160px; max-height:260px; overflow-y:auto; padding:8px; border-radius:4px; }
.chat-line { margin-bottom:6px; }
</style>
