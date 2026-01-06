<template>
  <div class="live-shopping-page">
    <!-- Live Stream Section -->
    <el-row :gutter="20" style="margin-bottom: 30px;">
      <!-- Video Player -->
      <el-col :xs="24" :md="16">
        <el-card shadow="hover" style="height: 100%;">
          <template #header>
            <div style="display: flex; align-items: center; justify-content: space-between;">
              <span>
                <el-tag type="danger" effect="dark">● 直播中</el-tag>
                <span style="margin-left: 12px;">{{ currentSession.title }}</span>
              </span>
              <div style="font-size: 12px; color: #999;">
                观看人数: <strong style="color: #333;">{{ viewerCount }}</strong>
              </div>
            </div>
          </template>

          <!-- HLS Video Player -->
          <div class="video-container">
            <video
              v-if="currentSession.hls_url"
              ref="videoPlayer"
              style="width: 100%; height: 100%; background: #000;"
              controls
              autoplay
              muted
            >
              <source :src="currentSession.hls_url" type="application/x-mpegURL" />
              Your browser does not support the video tag.
            </video>
            <el-empty
              v-else
              description="直播未开始"
              style="padding: 100px 0;"
            />
          </div>

          <!-- Chat Section -->
          <div style="margin-top: 20px; border-top: 1px solid #eee; padding-top: 20px;">
            <div style="margin-bottom: 12px;">
              <strong>实时互动</strong>
            </div>
            <div
              class="chat-messages"
              style="
                height: 250px;
                background: #f9f9f9;
                border: 1px solid #eee;
                border-radius: 4px;
                padding: 12px;
                overflow-y: auto;
                margin-bottom: 12px;
              "
            >
              <div
                v-for="msg in chatMessages"
                :key="msg.id"
                style="
                  margin-bottom: 8px;
                  padding: 8px;
                  background: #fff;
                  border-radius: 4px;
                  font-size: 14px;
                "
              >
                <span style="color: #666; font-weight: bold;">{{ msg.user }}:</span>
                <span style="margin-left: 8px;">{{ msg.content }}</span>
              </div>
            </div>

            <div style="display: flex; gap: 8px;">
              <el-input
                v-model="chatInput"
                placeholder="输入消息..."
                @keydown.enter="sendMessage"
              />
              <el-button type="primary" @click="sendMessage">发送</el-button>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- Products Section -->
      <el-col :xs="24" :md="8">
        <el-card shadow="hover">
          <template #header>
            <strong>🛍️ 直播商品</strong>
          </template>

          <!-- Products List -->
          <div class="products-list">
            <el-empty
              v-if="!products || products.length === 0"
              description="暂无商品"
            />

            <div
              v-for="product in products"
              :key="product.id"
              class="product-card"
              style="
                border-bottom: 1px solid #eee;
                padding: 12px 0;
                cursor: pointer;
                transition: all 0.3s;
              "
              @mouseenter="hoveredProduct = product.id"
              @mouseleave="hoveredProduct = null"
            >
              <!-- Product Image -->
              <div
                style="
                  width: 100%;
                  height: 120px;
                  background: #f0f0f0;
                  border-radius: 4px;
                  overflow: hidden;
                  margin-bottom: 10px;
                "
              >
                <img
                  v-if="product.image_url"
                  :src="product.image_url"
                  style="width: 100%; height: 100%; object-fit: cover;"
                />
                <el-empty :image-size="40" />
              </div>

              <!-- Product Info -->
              <div style="margin-bottom: 10px;">
                <div style="font-weight: bold; margin-bottom: 4px;">{{ product.name }}</div>
                <div
                  v-if="product.description"
                  style="font-size: 12px; color: #999; margin-bottom: 8px;"
                >
                  {{ product.description }}
                </div>
              </div>

              <!-- Price and Action -->
              <div style="display: flex; align-items: center; justify-content: space-between;">
                <div style="font-size: 18px; font-weight: bold; color: #e74c3c;">
                  ¥{{ product.price }}
                </div>
                <el-button
                  type="primary"
                  size="small"
                  @click="buyProduct(product)"
                  :loading="buyingProduct === product.id"
                >
                  购买
                </el-button>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Orders Section -->
    <el-card shadow="hover" v-if="showOrders">
      <template #header>
        <strong>📦 实时订单</strong>
      </template>

      <el-table
        :data="orders"
        style="width: 100%;"
        size="small"
        :default-sort="{ prop: 'created_at', order: 'descending' }"
      >
        <el-table-column prop="id" label="订单ID" width="80" />
        <el-table-column prop="buyer_name" label="买家" width="120" />
        <el-table-column prop="product_id" label="商品ID" width="100" />
        <el-table-column prop="quantity" label="数量" width="80" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" width="160">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ElMessage, ElMessageBox } from 'element-plus'

export default {
  name: 'LiveShoppingPage',
  data() {
    return {
      // Live session
      currentSession: {
        id: 1,
        title: '樱花动漫直播 - 新番介绍',
        hls_url: 'http://127.0.0.1:8000/stream.m3u8'
      },
      viewerCount: 1234,

      // Products
      products: [],
      hoveredProduct: null,
      buyingProduct: null,

      // Chat
      chatMessages: [
        { id: 1, user: '用户1', content: '这部番很不错啊' },
        { id: 2, user: '用户2', content: '推荐这个商品' },
        { id: 3, user: '主播', content: '感谢大家的支持！' }
      ],
      chatInput: '',
      ws: null,

      // Orders
      orders: [],
      showOrders: true
    }
  },
  computed: {
    // Status badge type
    statusType(status) {
      const types = {
        pending: 'warning',
        processing: 'info',
        completed: 'success',
        cancelled: 'danger'
      }
      return types[status] || 'info'
    }
  },
  methods: {
    async loadProducts() {
      try {
        // TODO: Load from API
        const placeholderImg = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="150" height="150"%3E%3Crect fill="%23ddd" width="150" height="150"/%3E%3Ctext x="50%25" y="50%25" fill="%23999" text-anchor="middle" dominant-baseline="middle" font-family="Arial" font-size="14"%3EProduct%3C/text%3E%3C/svg%3E'
        this.products = [
          {
            id: 1,
            name: 'BD正版碟片',
            price: 59.99,
            description: '高清蓝光版',
            image_url: placeholderImg
          },
          {
            id: 2,
            name: '周边手办',
            price: 29.99,
            description: '精美手办',
            image_url: placeholderImg
          },
          {
            id: 3,
            name: '官方漫画书',
            price: 39.99,
            description: '精装版漫画',
            image_url: placeholderImg
          }
        ]
      } catch (error) {
        ElMessage.error('加载商品失败')
      }
    },

    async buyProduct(product) {
      this.buyingProduct = product.id

      try {
        // 询问买家名字
        const { value: buyerName } = await ElMessageBox.prompt(
          '请输入您的名字',
          '购买商品',
          {
            confirmButtonText: '确认',
            cancelButtonText: '取消',
            inputPattern: /^.{1,50}$/,
            inputErrorMessage: '请输入1-50个字符'
          }
        )

        // TODO: Call API to create order
        // await createOrder(this.currentSession.id, product.id, buyerName, 1)

        this.orders.unshift({
          id: Math.random(),
          buyer_name: buyerName,
          product_id: product.id,
          quantity: 1,
          status: 'pending',
          created_at: new Date().toISOString()
        })

        ElMessage.success(`${buyerName} 购买了 ${product.name}`)
      } catch (error) {
        if (error.message !== 'cancel') {
          ElMessage.error('购买失败')
        }
      } finally {
        this.buyingProduct = null
      }
    },

    sendMessage() {
      if (!this.chatInput.trim()) {
        return
      }

      this.chatMessages.push({
        id: this.chatMessages.length + 1,
        user: '你',
        content: this.chatInput
      })

      this.chatInput = ''

      // Scroll to bottom
      this.$nextTick(() => {
        const container = document.querySelector('.chat-messages')
        if (container) {
          container.scrollTop = container.scrollHeight
        }
      })
    },

    connectWebSocket() {
      // TODO: Connect to WebSocket for real-time updates
      const wsUrl = `ws://127.0.0.1:8000/api/live/${this.currentSession.id}/ws`
      try {
        this.ws = new WebSocket(wsUrl)
        this.ws.onmessage = (event) => {
          const data = JSON.parse(event.data)
          if (data.type === 'chat') {
            this.chatMessages.push({
              id: this.chatMessages.length + 1,
              user: data.user,
              content: data.content
            })
          } else if (data.type === 'order') {
            this.orders.unshift(data.order)
          }
        }
      } catch (error) {
        console.error('WebSocket 连接失败:', error)
      }
    },

    formatTime(dateStr) {
      const date = new Date(dateStr)
      return date.toLocaleString('zh-CN')
    },

    statusType(status) {
      const types = {
        pending: 'warning',
        processing: 'info',
        completed: 'success',
        cancelled: 'danger'
      }
      return types[status] || 'info'
    }
  },
  mounted() {
    this.loadProducts()
    this.connectWebSocket()
  },
  beforeUnmount() {
    if (this.ws) {
      this.ws.close()
    }
  }
}
</script>

<style scoped>
.live-shopping-page {
  padding: 20px;
}

.video-container {
  width: 100%;
  height: 400px;
  background: #000;
  border-radius: 4px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}

.products-list {
  max-height: 600px;
  overflow-y: auto;
}

.product-card:hover {
  background: #f9f9f9;
  padding: 12px 0;
  margin: 0 -12px;
  padding-left: 12px;
  padding-right: 12px;
  border-radius: 4px;
}

:deep(.chat-messages::-webkit-scrollbar) {
  width: 6px;
}

:deep(.chat-messages::-webkit-scrollbar-track) {
  background: #f1f1f1;
  border-radius: 10px;
}

:deep(.chat-messages::-webkit-scrollbar-thumb) {
  background: #888;
  border-radius: 10px;
}

:deep(.chat-messages::-webkit-scrollbar-thumb:hover) {
  background: #555;
}
</style>
