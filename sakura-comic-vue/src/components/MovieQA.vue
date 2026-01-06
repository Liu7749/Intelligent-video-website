<template>
  <div class="qa-container" style="margin-top: 30px; padding: 20px 0; border-top: 1px solid #eee;">
    <!-- QA Header -->
    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 15px;">
      <h3 style="margin: 0;">智能助手</h3>
      <el-tag type="success" effect="light" size="small">AI Powered</el-tag>
    </div>

    <!-- Input Area -->
    <el-card shadow="hover" style="margin-bottom: 15px;">
      <div style="display: flex; gap: 10px;">
        <el-input
          v-model="form.question"
          type="textarea"
          :rows="3"
          placeholder="请提出关于这部影片的问题...&#10;例如：主演是谁？故事讲了什么？"
          @keydown.ctrl.enter="handleSubmit"
        />
      </div>
      <div style="margin-top: 12px; display: flex; gap: 8px; justify-content: flex-end;">
        <el-button @click="form.question = ''" plain>清空</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="loading">
          <template v-if="!loading">提问</template>
          <template v-else>思考中...</template>
        </el-button>
      </div>
    </el-card>

    <!-- Loading State -->
    <el-skeleton
      v-if="loading"
      :rows="4"
      animated
      style="margin-bottom: 15px;"
    />

    <!-- QA History -->
    <div v-if="qaHistory.length > 0" class="qa-history">
      <el-timeline>
        <el-timeline-item
          v-for="(item, idx) in qaHistory"
          :key="idx"
          :timestamp="formatTime(item.timestamp)"
          placement="top"
          type="primary"
        >
          <el-card shadow="hover" style="margin-bottom: 10px;">
            <!-- Question -->
            <div style="margin-bottom: 12px;">
              <div style="color: #666; font-size: 12px; margin-bottom: 4px;">你的问题</div>
              <div style="color: #333; font-weight: 500;">{{ item.question }}</div>
            </div>

            <!-- Answer -->
            <el-divider style="margin: 12px 0;" />
            <div>
              <div style="color: #666; font-size: 12px; margin-bottom: 4px;">AI 回答</div>
              <div
                v-if="item.answer"
                style="color: #333; line-height: 1.6; white-space: pre-wrap; word-break: break-word;"
              >
                {{ item.answer }}
              </div>
              <el-empty
                v-else
                :image-size="32"
                description="未获得回答"
              />
            </div>

            <!-- Error State -->
            <div v-if="item.error" style="margin-top: 12px;">
              <el-alert
                :title="'出错: ' + item.error"
                type="error"
                :closable="false"
                style="font-size: 12px;"
              />
            </div>
          </el-card>
        </el-timeline-item>
      </el-timeline>
    </div>

    <!-- Empty State -->
    <el-empty
      v-else-if="!loading"
      description="提出第一个问题吧"
      style="margin-top: 30px;"
    />
  </div>
</template>

<script>
import { ElMessage, ElMessageBox } from 'element-plus'
import { movieQA } from '../apis/qa'

export default {
  name: 'MovieQA',
  props: {
    movieId: {
      type: [String, Number],
      required: true
    }
  },
  data() {
    return {
      form: {
        question: ''
      },
      loading: false,
      qaHistory: [],
      errorMessage: ''
    }
  },
  computed: {
    // Compute suggested questions based on movie info
    suggestedQuestions() {
      return [
        '这部影片的主演是谁？',
        '影片的故事讲了什么？',
        '这部影片的评分如何？',
        '影片属于什么类型？'
      ]
    }
  },
  methods: {
    async handleSubmit() {
      const question = this.form.question.trim()
      
      if (!question) {
        ElMessage.warning('请输入问题')
        return
      }

      this.loading = true
      
      try {
        // Call API
        const response = await movieQA(this.movieId, question)
        
        // Add to history
        this.qaHistory.unshift({
          question,
          answer: response.answer || '',
          timestamp: new Date(),
          error: null
        })

        // Clear input
        this.form.question = ''
        
        ElMessage.success('获得回答')
      } catch (error) {
        console.error('QA Error:', error)
        
        this.qaHistory.unshift({
          question,
          answer: '',
          timestamp: new Date(),
          error: error.message || '获取回答失败'
        })
        
        ElMessageBox.alert(error.message || '获取回答失败，请稍后重试', '提问失败', {
          confirmButtonText: '确定',
          type: 'error'
        }).catch(() => {})
      } finally {
        this.loading = false
      }
    },

    formatTime(date) {
      const now = new Date()
      const diff = now - date
      
      if (diff < 60000) {
        return '刚刚'
      } else if (diff < 3600000) {
        return `${Math.floor(diff / 60000)} 分钟前`
      } else if (diff < 86400000) {
        return `${Math.floor(diff / 3600000)} 小时前`
      } else {
        return date.toLocaleString('zh-CN')
      }
    },

    insertSuggestedQuestion(q) {
      this.form.question = q
      this.$nextTick(() => {
        this.handleSubmit()
      })
    }
  }
}
</script>

<style scoped>
.qa-container {
  background: #f9f9f9;
  border-radius: 8px;
  padding: 20px;
}

.qa-history {
  margin-top: 20px;
}

:deep(.el-timeline__item-content) {
  padding: 0;
}
</style>
