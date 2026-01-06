<template>
  <div class="admin-live-management">
    <!-- Tabs -->
    <el-tabs v-model="activeTab" style="margin-bottom: 20px;">
      <!-- Live Sessions Tab -->
      <el-tab-pane label="📺 直播管理" name="sessions">
        <el-row style="margin-bottom: 20px;">
          <el-col :xs="24">
            <el-button type="primary" @click="showCreateSessionDialog = true">
              + 创建直播
            </el-button>
          </el-col>
        </el-row>

        <el-table :data="sessions" stripe style="width: 100%;" size="small">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="title" label="标题" min-width="200" />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="row.status === 'active' ? 'danger' : 'info'">
                {{ row.status === 'active' ? '● 直播中' : '待直播' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="viewer_count" label="观看人数" width="100" />
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button size="small" @click="editSession(row)" type="primary" text>编辑</el-button>
              <el-button
                size="small"
                @click="toggleStream(row)"
                :type="row.status === 'active' ? 'danger' : 'success'"
                text
              >
                {{ row.status === 'active' ? '停止' : '开始' }}
              </el-button>
              <el-popconfirm
                title="确认删除？"
                @confirm="deleteSession(row.id)"
              >
                <template #reference>
                  <el-button size="small" type="danger" text>删除</el-button>
                </template>
              </el-popconfirm>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- Products Tab -->
      <el-tab-pane label="🛍️ 商品管理" name="products">
        <el-row style="margin-bottom: 20px;">
          <el-col :xs="24">
            <el-button type="primary" @click="showCreateProductDialog = true">
              + 添加商品
            </el-button>
          </el-col>
        </el-row>

        <el-table :data="products" stripe style="width: 100%;" size="small">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="name" label="商品名称" min-width="150" />
          <el-table-column prop="price" label="价格" width="100">
            <template #default="{ row }">
              ¥{{ row.price }}
            </template>
          </el-table-column>
          <el-table-column prop="stock" label="库存" width="80" />
          <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button size="small" @click="editProduct(row)" type="primary" text>编辑</el-button>
              <el-popconfirm
                title="确认删除？"
                @confirm="deleteProduct(row.id)"
              >
                <template #reference>
                  <el-button size="small" type="danger" text>删除</el-button>
                </template>
              </el-popconfirm>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- Orders Tab -->
      <el-tab-pane label="📦 订单管理" name="orders">
        <el-table :data="orders" stripe style="width: 100%;" size="small" :default-sort="{ prop: 'created_at', order: 'descending' }">
          <el-table-column prop="id" label="订单ID" width="100" />
          <el-table-column prop="session_id" label="直播ID" width="100" />
          <el-table-column prop="product_id" label="商品ID" width="100" />
          <el-table-column prop="buyer_name" label="买家" width="120" />
          <el-table-column prop="quantity" label="数量" width="80" />
          <el-table-column prop="status" label="状态" width="120">
            <template #default="{ row }">
              <el-select v-model="row.status" size="small" @change="updateOrderStatus(row)">
                <el-option label="待处理" value="pending" />
                <el-option label="处理中" value="processing" />
                <el-option label="已完成" value="completed" />
                <el-option label="已取消" value="cancelled" />
              </el-select>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="时间" width="160" sortable>
            <template #default="{ row }">
              {{ formatTime(row.created_at) }}
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <!-- Create/Edit Session Dialog -->
    <el-dialog
      v-model="showCreateSessionDialog"
      :title="editingSession ? '编辑直播' : '创建直播'"
      width="600px"
    >
      <el-form
        ref="sessionForm"
        :model="sessionForm"
        :rules="sessionRules"
        label-width="120px"
      >
        <el-form-item label="标题" prop="title">
          <el-input v-model="sessionForm.title" />
        </el-form-item>

        <el-form-item label="HLS URL" prop="hls_url">
          <el-input v-model="sessionForm.hls_url" type="textarea" rows="2" />
        </el-form-item>

        <el-form-item label="RTMP URL" prop="rtmp_url">
          <el-input v-model="sessionForm.rtmp_url" />
        </el-form-item>

        <el-form-item label="Stream Key" prop="stream_key">
          <el-input v-model="sessionForm.stream_key" />
        </el-form-item>

        <el-form-item label="开始时间" prop="starts_at">
          <el-date-picker
            v-model="sessionForm.starts_at"
            type="datetime"
            placeholder="选择时间"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="showCreateSessionDialog = false">取消</el-button>
        <el-button type="primary" @click="saveSession">确定</el-button>
      </template>
    </el-dialog>

    <!-- Create/Edit Product Dialog -->
    <el-dialog
      v-model="showCreateProductDialog"
      :title="editingProduct ? '编辑商品' : '添加商品'"
      width="600px"
    >
      <el-form
        ref="productForm"
        :model="productForm"
        :rules="productRules"
        label-width="120px"
      >
        <el-form-item label="商品名称" prop="name">
          <el-input v-model="productForm.name" />
        </el-form-item>

        <el-form-item label="价格" prop="price">
          <el-input-number v-model="productForm.price" :min="0" :step="0.01" controls-position="right" />
        </el-form-item>

        <el-form-item label="库存" prop="stock">
          <el-input-number v-model="productForm.stock" :min="0" controls-position="right" />
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input v-model="productForm.description" type="textarea" rows="3" />
        </el-form-item>

        <el-form-item label="图片 URL" prop="image_url">
          <el-input v-model="productForm.image_url" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="showCreateProductDialog = false">取消</el-button>
        <el-button type="primary" @click="saveProduct">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
import { listLiveSessions, createLiveSession, updateLiveSession, deleteLiveSession } from '../../apis/live'

export default {
  name: 'AdminLiveManagement',
  data() {
    return {
      activeTab: 'sessions',

      // Sessions
      sessions: [],
          status: 'active',
      sessions: [],
      showCreateSessionDialog: false,
      editingSession: null,
      sessionForm: {
        title: '',
        hls_url: '',
        rtmp_url: '',
        stream_key: '',
        starts_at: null
      },
      sessionRules: {
        title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
        hls_url: [{ required: true, message: '请输入 HLS URL', trigger: 'blur' }],
        rtmp_url: [{ required: true, message: '请输入 RTMP URL', trigger: 'blur' }],
        stream_key: [{ required: true, message: '请输入 Stream Key', trigger: 'blur' }]
      },

      // Products
      products: [
        {
          id: 1,
          name: 'BD 正版碟片',
          price: 59.99,
          stock: 100,
          description: '高清蓝光版',
          image_url: ''
        },
        {
          id: 2,
          name: '周边手办',
          price: 29.99,
          stock: 50,
          description: '精美手办',
          image_url: ''
        }
      ],
      showCreateProductDialog: false,
      editingProduct: null,
      productForm: {
        name: '',
        price: 0,
        stock: 0,
        description: '',
        image_url: ''
      },
      productRules: {
        name: [{ required: true, message: '请输入商品名称', trigger: 'blur' }],
        price: [{ required: true, message: '请输入价格', trigger: 'blur' }]
      },

      // Orders
      orders: [
        {
          id: 1,
          session_id: 1,
          product_id: 1,
          buyer_name: '张三',
          quantity: 1,
          status: 'pending',
          created_at: '2024-01-01 10:00:00'
        }
      ]
    }
  },
  mounted() {
    // Load data from API
    this.loadSessions()
    // this.loadProducts()
    // this.loadOrders()
  },

  methods: {
    async loadSessions() {
      try {
        const res = await listLiveSessions()
        console.log('加载直播会话:', res)
        if (res.data && res.data.data) {
          this.sessions = Array.isArray(res.data.data) ? res.data.data : []
        } else if (Array.isArray(res.data)) {
          this.sessions = res.data
        }
      } catch (error) {
        console.error('加载直播会话失败:', error)
        ElMessage.error('加载直播会话失败')
      }
    },

    editSession(session) {
      this.editingSession = session
      this.sessionForm = { ...session }
      this.showCreateSessionDialog = true
    },

    async saveSession() {
      try {
        if (this.editingSession) {
          // Update existing session
          await updateLiveSession(this.editingSession.id, this.sessionForm)
          ElMessage.success('更新成功')
        } else {
          // Create new session
          await createLiveSession(this.sessionForm)
          ElMessage.success('创建成功')
        }
        this.showCreateSessionDialog = false
        this.editingSession = null
        this.resetSessionForm()
        // Reload sessions list
        await this.loadSessions()
      } catch (error) {
        console.error('保存失败:', error)
        ElMessage.error('保存失败: ' + (error.response?.data?.detail || error.message))
      }
    },

    async deleteSession(id) {
      try {
        await deleteLiveSession(id)
        ElMessage.success('删除成功')
        // Reload sessions list
        await this.loadSessions()
      } catch (error) {
        console.error('删除失败:', error)
        ElMessage.error('删除失败: ' + (error.response?.data?.detail || error.message))
      }
    },

    toggleStream(session) {
      if (session.status === 'active') {
        session.status = 'pending'
        ElMessage.success('已停止直播')
      } else {
        session.status = 'active'
        ElMessage.success('已开始直播')
      }
    },

    editProduct(product) {
      this.editingProduct = product
      this.productForm = { ...product }
      this.showCreateProductDialog = true
    },

    async saveProduct() {
      try {
        if (this.editingProduct) {
          // Update
          const idx = this.products.findIndex(p => p.id === this.editingProduct.id)
          if (idx >= 0) {
            this.products[idx] = { ...this.productForm }
          }
          ElMessage.success('更新成功')
        } else {
          // Create
          this.productForm.id = Math.max(...this.products.map(p => p.id), 0) + 1
          this.products.push({ ...this.productForm })
          ElMessage.success('创建成功')
        }
        this.showCreateProductDialog = false
        this.editingProduct = null
        this.resetProductForm()
      } catch (error) {
        ElMessage.error('保存失败: ' + error.message)
      }
    },

    deleteProduct(id) {
      const idx = this.products.findIndex(p => p.id === id)
      if (idx >= 0) {
        this.products.splice(idx, 1)
        ElMessage.success('删除成功')
      }
    },

    updateOrderStatus(order) {
      ElMessage.success('订单状态已更新')
    },

    resetSessionForm() {
      this.sessionForm = {
        title: '',
        hls_url: '',
        rtmp_url: '',
        stream_key: '',
        starts_at: null
      }
    },

    resetProductForm() {
      this.productForm = {
        name: '',
        price: 0,
        stock: 0,
        description: '',
        image_url: ''
      }
    },

    formatTime(dateStr) {
      const date = new Date(dateStr)
      return date.toLocaleString('zh-CN')
    }
  },

  mounted() {
    // Load data from API
    this.loadSessions()
    // this.loadProducts()
    // this.loadOrders()
  }
}
</script>

<style scoped>
.admin-live-management {
  padding: 20px;
}

:deep(.el-tabs__content) {
  padding: 20px 0;
}
</style>
