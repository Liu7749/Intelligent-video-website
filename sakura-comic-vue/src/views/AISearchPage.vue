<template>
  <div style="padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh;">
    <!-- Header -->
    <el-row style="margin-bottom: 30px;">
      <el-col :xs="24">
        <h1 style="color: white; margin: 0; font-size: 32px; margin-bottom: 12px;">
          🤖 AI 智能推荐
        </h1>
        <p style="color: rgba(255, 255, 255, 0.8); margin: 0; font-size: 16px;">
          描述你的观影需求，让 AI 推荐最合适的电影
        </p>
      </el-col>
    </el-row>

    <!-- Search Card -->
    <el-row :gutter="20" style="margin-bottom: 30px;">
      <el-col :xs="24">
        <el-card shadow="hover">
          <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 12px;">
            <h3 style="margin: 0;">🎬 搜索电影</h3>
            <el-tag type="success" effect="light">Agentic Workflow</el-tag>
          </div>

          <!-- Suggested Questions -->
          <div v-if="suggestedQueries.length" style="margin-bottom: 15px;">
            <div style="font-size: 12px; color: #666; margin-bottom: 8px;">推荐搜索词:</div>
            <div style="display: flex; gap: 8px; flex-wrap: wrap;">
              <el-button
                v-for="(q, idx) in suggestedQueries"
                :key="idx"
                size="small"
                @click="form.query = q"
                type="info"
                text
                style="margin: 0;"
              >
                {{ q }}
              </el-button>
            </div>
          </div>

          <el-form :model="form" label-width="0px">
            <el-form-item>
              <el-input
                type="textarea"
                v-model="form.query"
                rows="4"
                placeholder="例如：想看一部90年代的经典动作片，最好有喜剧元素，适合周末放松"
                @keydown.ctrl.enter="onSearch"
              />
            </el-form-item>
            <el-form-item>
              <div style="display: flex; gap: 8px; justify-content: flex-end;">
                <el-button @click="clear" :disabled="loading" plain>清空</el-button>
                <el-button type="primary" @click="onSearch" :loading="loading" size="default">
                  <template v-if="!loading">🔍 生成推荐</template>
                  <template v-else>思考中...</template>
                </el-button>
              </div>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>

    <!-- Loading Skeleton -->
    <el-row v-if="loading" :gutter="20">
      <el-col :xs="24">
        <el-card shadow="hover">
          <el-skeleton :rows="4" animated style="margin-bottom: 15px;" />
        </el-card>
      </el-col>
    </el-row>

    <!-- Results -->
    <el-row v-else-if="items.length" :gutter="20">
      <el-col :xs="24">
        <el-card shadow="hover">
          <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 20px;">
            <h3 style="margin: 0;">✨ 推荐结果</h3>
            <el-tag effect="light" type="success">找到 {{ items.length }} 部电影</el-tag>
          </div>

          <el-timeline>
            <el-timeline-item
              v-for="(item, idx) in items"
              :key="item.movie_id"
              :timestamp="`#${idx + 1}`"
              placement="top"
              type="primary"
            >
              <el-card shadow="hover" style="margin-bottom: 12px;">
                <div style="display: flex; justify-content: space-between; align-items: start; gap: 16px;">
                  <div style="flex: 1;">
                    <div style="font-weight: bold; font-size: 16px; margin-bottom: 8px;">
                      {{ item.title }}
                    </div>
                    <div style="color: #666; font-size: 14px; line-height: 1.6; margin-bottom: 12px;">
                      {{ item.reason || '匹配您的观影需求' }}
                    </div>
                    <div style="display: flex; gap: 8px; align-items: center;">
                      <el-tag type="info" effect="light" size="small">ID: {{ item.movie_id }}</el-tag>
                    </div>
                  </div>
                  <el-button
                    type="primary"
                    @click="$router.push(`/movdetail/${item.movie_id}`)"
                    style="white-space: nowrap;"
                  >
                    查看详情 →
                  </el-button>
                </div>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>

    <!-- Empty State -->
    <el-row v-else :gutter="20">
      <el-col :xs="24">
        <el-card shadow="hover" style="text-align: center; padding: 60px 20px;">
          <el-empty
            description="开始搜索，发现精彩电影"
            style="margin: 20px 0;"
          >
            <template #default>
              <div style="color: #999; margin-top: 20px;">
                输入你的观影需求，AI 将分析并为你推荐最合适的电影
              </div>
            </template>
          </el-empty>
        </el-card>
      </el-col>
    </el-row>

    <!-- Search History (Optional) -->
    <el-row v-if="searchHistory.length" style="margin-top: 30px;">
      <el-col :xs="24">
        <div style="color: rgba(255, 255, 255, 0.9); margin-bottom: 12px;">
          <strong>搜索历史</strong>
        </div>
        <div style="display: flex; gap: 8px; flex-wrap: wrap;">
          <el-button
            v-for="(q, idx) in searchHistory.slice(0, 5)"
            :key="idx"
            size="small"
            @click="form.query = q"
            style="background: rgba(255, 255, 255, 0.2); color: white; border: 1px solid rgba(255, 255, 255, 0.3);"
          >
            {{ q }}
          </el-button>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { agentSearch } from '../apis/agentSearch'

export default {
  name: 'AISearchPage',
  data() {
    return {
      form: { query: '' },
      loading: false,
      items: [],
      searchHistory: [],
      suggestedQueries: [
        '搞笑治愈系的动漫',
        '高分热血冒险番',
        '恐怖悬疑类剧情',
        '科幻未来世界观'
      ]
    }
  },
  methods: {
    async onSearch() {
      if (!this.form.query || !this.form.query.trim()) {
        this.$message.warning('请输入需求描述')
        return
      }

      // Add to history
      if (!this.searchHistory.includes(this.form.query)) {
        this.searchHistory.unshift(this.form.query)
        if (this.searchHistory.length > 10) {
          this.searchHistory.pop()
        }
        // Save to localStorage
        localStorage.setItem('ai_search_history', JSON.stringify(this.searchHistory))
      }

      this.loading = true
      this.items = []
      try {
        const resp = await agentSearch(this.form.query, 8)
        console.log('搜索响应:', resp)
        const body = resp.data || resp._payload || {}
        console.log('搜索结果:', body)
        this.items = body.items || []
        if (this.items.length === 0) {
          this.$message.warning('未找到匹配的电影，请尝试其他关键词')
        } else {
          this.$message.success(`为您找到 ${this.items.length} 部推荐电影`)
        }
      } catch (e) {
        console.error('搜索错误:', e)
        this.$message.error('请求失败: ' + (e.message || e))
      } finally {
        this.loading = false
      }
    },

    clear() {
      this.form.query = ''
      this.items = []
    }
  },

  mounted() {
    // Load search history
    const saved = localStorage.getItem('ai_search_history')
    if (saved) {
      try {
        this.searchHistory = JSON.parse(saved)
      } catch (e) {
        console.error('加载搜索历史失败:', e)
      }
    }
  }
}
</script>

<style scoped>
p { margin: 0; }

:deep(.el-card) {
  border-radius: 8px;
}

:deep(.el-input__wrapper) {
  border-radius: 4px;
}
</style>
