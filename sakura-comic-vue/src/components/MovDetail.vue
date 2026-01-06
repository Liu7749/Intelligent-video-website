<template>
    <div class="vod-detail" style="margin: 20px 0; width: 90%; overflow: hidden;">
        <el-row class="vod-detail">
            <el-col :xs="24" :sm="6" class="vod-detail">
                <div class="vod-detail">
                    <img :src="mov_detail.poster_url || placeholder" alt=""/>
                </div>
            </el-col>
            <el-col  :sm="18" style="padding: 0 10px">
                <el-row style="margin: 0 0 15px 0">
                    <p style="margin: 0; font-size: 18px;">{{ mov_detail.title }}</p>
                </el-row>

                <el-row v-if="mov_detail.alias">
                    <span class="des-name">
                        又名:&nbsp; &nbsp; 
                        <p class="des-content">{{ mov_detail.alias }}</p>
                    </span>
                </el-row>

                <el-row>
                    <span class="des-name">地区:&nbsp;&nbsp;</span>
                    <p class="des-content"> {{ mov_detail.area || '未知' }}</p>
                </el-row>

                <el-row>
                    <span class="des-name">
                        语言:&nbsp;&nbsp;
                        <p class="des-content"> {{ mov_detail.language || '未知' }}</p>
                    </span>
                </el-row>

                <el-row>
                    <span class="des-name">
                        类型:&nbsp;&nbsp;
                        <p class="des-content"> {{ (mov_detail.tags || []).join(' / ') }}</p>
                    </span>
                </el-row>

                <el-row>
                    <span class="des-name">
                        上映:&nbsp;&nbsp;
                        <p class="des-content"> {{ mov_detail.year || '未知' }}</p>
                    </span>
                </el-row>

                <el-row>
                    <span class="des-name">
                        备注:&nbsp; &nbsp;
                        <p class="des-content">{{ mov_detail.remark || '无' }}</p>
                    </span>
                </el-row>

                <el-row>
                    <span class="des-name">
                        导演:&nbsp;&nbsp;
                        <p class="des-content"> {{ mov_detail.director || '未知' }}</p>
                    </span>
                </el-row>

                <el-row>
                    <span class="des-name">
                        收藏:&nbsp;&nbsp;
                        <p class="des-content"> 
                            <el-icon :size="26" style="vertical-align: middle;" v-if="!isCollect" color="#999" @click="addCollect"><StarFilled /></el-icon>
                            <el-icon :size="26" style="vertical-align: middle" v-else color="yellow" @click="removeCollect"><StarFilled /></el-icon>  
                        </p>
                    </span>
                </el-row>

                <el-row>
                    <span class="des-name">
                        主演:&nbsp;&nbsp;
                        <p class="des-content"> {{ (mov_detail.cast || []).join(' / ') }}</p>
                    </span>
                </el-row>

                <el-row class="detail3">
                    <span class="des-name">
                        详情:&nbsp;&nbsp; 
                        <p class="des-content" style="font-size:15px">{{ mov_detail.synopsis || '暂无简介' }}</p>
                    </span>  
                </el-row>

            </el-col>  
        </el-row>

        <el-row class="vod-play-url" v-if="mov_detail.vod_play_url">
            <el-col class="vod-play-url"
                v-for="v, k in mov_detail.vod_play_url" 
                :key="k"
                :href="v"
                :xs="8" :sm="3"
                style="margin: 5px 0;"
                >
                <el-button 
                class="vod-play-url" 
                style="float: left;" 
                @click="videoPlay" 
                :class="[{active: activeName == v}]"
                :href="v">{{ k }}
                </el-button>
            </el-col>
        </el-row>
        
        <el-row class="video-play" v-if="video_play" style="margin: 40px  0">
            <myVideoPlay :src="video_play_url"/>
        </el-row>

        <el-row style="margin-top: 24px">
            <el-col :span="24">
                <el-card>
                    <div style="display:flex; align-items:center; justify-content:space-between; gap:12px; margin-bottom:12px; flex-wrap:wrap">
                        <h3 style="margin:0">关于本片问答（LLM）</h3>
                        <el-tag type="info">基于影片元数据</el-tag>
                    </div>
                    <el-input
                        type="textarea"
                        v-model="qaInput"
                        :rows="3"
                        placeholder="提问示例：主演是谁？剧情讲什么？适合什么人观看？"
                    />
                    <div style="margin-top:10px; display:flex; gap:8px; justify-content:flex-end">
                        <el-button @click="qaInput = ''" :disabled="qaLoading">清空</el-button>
                        <el-button type="primary" @click="onAsk" :loading="qaLoading">提问</el-button>
                    </div>
                    <div v-if="qaAnswer" style="margin-top:12px">
                        <el-alert type="success" :closable="false" title="回答" />
                        <div style="margin-top:8px; white-space:pre-wrap; line-height:1.6">{{ qaAnswer }}</div>
                        <div v-if="qaSources.length" style="margin-top:6px">
                            <el-tag v-for="s in qaSources" :key="s" type="info" effect="plain" style="margin-right:6px">{{ s }}</el-tag>
                        </div>
                    </div>
                </el-card>
            </el-col>
        </el-row>
    </div>
</template>

<script>
// 视频详情
import apiGetMovDetail from '../apis/getMovDetail'
import myVideoPlay from './VideoPlay.vue'
import { ElMessage } from 'element-plus'
import { ref } from 'vue'
import { useStore } from 'vuex'
import { isCollectVideo, addCollectVideo, removeCollectVideo } from '../apis/videoCollection'
import { movieQA } from '../apis/qa'

export default {
  name: 'MovDetail',

  setup() {
    const store = useStore()
    return {
        store
    }
  },

  components: {
    myVideoPlay
  },

  props: {
        vod_id: String
    },
  data() {
    return {
                mov_detail: {},
                placeholder: 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="480" height="640"%3E%3Crect fill="%23ddd" width="480" height="640"/%3E%3Ctext x="50%25" y="50%25" fill="%23999" text-anchor="middle" dominant-baseline="middle" font-family="Arial" font-size="20"%3EPoster Image%3C/text%3E%3C/svg%3E',
        video_play: false,
        video_play_url: '',  // 此时正在播放的 视频url
        activeName: '',
                isCollect: 0,  // 此视频是否被收藏
                qaInput: '',
                qaAnswer: '',
                qaSources: [],
                qaLoading: false
    }
  },

  methods: {
    getMovDetail() {
        apiGetMovDetail(this.vod_id).then(
            (res) => {
                const body = res.data || res._payload || res
                // Flask 返回格式: { code: 200, data: {...}, msg: "success" }
                this.mov_detail = body.data || body
                console.log('电影详情:', this.mov_detail)
            }
        ).catch((err) => {
            console.error('加载详情失败:', err)
            ElMessage({ message: '加载影片详情失败', type: 'error' })
        })
    },

    addCollect() {
        // 将此视频添加收藏
        console.log("add collect")
        if (this.store.state.appStore.isLogining) {
            var params = {
                vod_id: this.vod_id,
                user_id: this.store.state.appStore.user.id
            }
            addCollectVideo(params).then(
                (res) => {
                    if (res.data.code == 200) {
                        this.isCollect = 1
                    } else {
                        ElMessage({
                                message: res.data.message,
                                type: 'warning',
                            })
                    }
                }
            )
        } else {
            ElMessage({
                        message: '请先登录',
                        type: 'warning',
                            })
        }
    },

    removeCollect() {
        console.log("remove collect")
        if (this.store.state.appStore.isLogining) {
            var params = {
                vod_id: this.vod_id,
                user_id: this.store.state.appStore.user.id
            }
            removeCollectVideo(params).then(
                (res) => {
                    if (res.data.code == 200) {
                        this.isCollect = 0
                    } else {
                        ElMessage({
                                message: res.data.message,
                                type: 'warning',
                            })
                    }
                }
            )
        } else {
            ElMessage({
                        message: '请先登录',
                        type: 'warning',
                            })
        }
    },

    showIsCollect() {
        // 显示此视频是否被收藏
        if (this.store.state.appStore.isLogining) {
            var params = {
                vod_id: this.vod_id,
                user_id: this.store.state.appStore.user.id
            }
            isCollectVideo(params).then(
                (res) => {
                    if (res.data.code == 200) {
                        this.isCollect = res.data.data
                        console.log(this.isCollect)
                    } else {
                        ElMessage({
                                message: res.data.message,
                                type: 'warning',
                            })
                    }
                }
            ).catch((error) => {
                console.warn('获取收藏状态失败:', error.message)
                // 默认设为未收藏
                this.isCollect = false
            })
        }
    },

    async onAsk() {
        if (!this.qaInput || !this.qaInput.trim()) {
            ElMessage({ message: '请输入问题', type: 'warning' })
            return
        }
        this.qaLoading = true
        this.qaAnswer = ''
        this.qaSources = []
        try {
            const resp = await movieQA(this.vod_id, this.qaInput)
            const body = resp.data || resp._payload || {}
            this.qaAnswer = body.answer || body.data?.answer || '暂无回答'
            this.qaSources = body.sources || []
        } catch (e) {
            ElMessage({ message: '问答失败，请稍后重试', type: 'error' })
        } finally {
            this.qaLoading = false
        }
    },

    videoPlay(v) {
        // 点击按钮时修改 视频播放的链接
        var play_url = v.currentTarget.attributes.href.value
        console.log(play_url)
        if (play_url) {
            this.video_play = true
            this.video_play_url = play_url
            this.activeName = play_url
        } else {
            ElMessage({
                message: '导入视频失败',
                type: 'warning',
                })
        }
        
    },

    checkHtml(s) {
        // 判断它是否是html
        if (typeof(s) == 'string') {
            if (s.indexOf('<p>')>-1) {
                return true
            } else if (s.indexOf('<span>')>-1) {
                return true
            } else {
                return false
            }
        } else {
            return false
        }
    }
  },

   watch: {
      // user出现变化后 请求数据 查看是视频是否被收藏
      moniterUser() {
        return this.store.state.appStore.user.id
      }
    },

    computed: {
      moniterUser() {
        this.showIsCollect()
      }
    },


  created() {
    this.getMovDetail()
  }

}

</script>

<style>

div.vod-detail .el-row {
    margin: 0 0 10px;
}

span.des-name {
    line-height: 20px;
    margin: 0;
    color: #999;
    font-weight: 400;
    display: inline;
    text-align: left;
}

p.des-content {
    margin: 0;
    line-height: 20px;
    text-align: left;
    display: inline;
    color:black;
}


.el-col.vod-detail div.vod-detail {
    position: relative;
    width: 100%;
    height: 0;
    overflow: hidden;
    padding-bottom: 130%;
}

.el-col.vod-detail div img {
    width: 95%;
    height: auto;
    display: block;
    margin: 0 auto;
    /* aspect-ratio: 70/89;  */
    object-fit: cover;
}

.el-button.vod-play-url.active {
  background-color: rgb(36, 184, 242);
  color: white;
  border-radius: 4px;
}
/* p {
    margin: 0;
    padding: 0;
} */
</style>