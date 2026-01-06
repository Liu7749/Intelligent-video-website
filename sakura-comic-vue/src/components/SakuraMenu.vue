<template>
  <el-menu
    :default-active="activeIndex"
    background-color="white"
    text-color="black"
    active-text-color="#24b8f2"
    class="el-menu-demo"
    mode="horizontal"
    :ellipsis="true"
    @select="handleSelect"
  >
    <el-menu-item index="/" style="font-size:larger; color:#409EFF; ">Avalon</el-menu-item>
    <el-menu-item index="/movtype/4">动漫</el-menu-item>
    <el-menu-item index="/movtype/1">电影</el-menu-item>
    <el-menu-item index="/movtype/2">电视剧</el-menu-item>
    <el-menu-item index="/movtype/3">综艺</el-menu-item>
    <el-menu-item index="/ai">智能搜索</el-menu-item>
    <el-menu-item index="__live__">直播</el-menu-item>
    <el-menu-item v-if="user && user.is_admin" index="/admin">管理后台</el-menu-item>
    <!-- <el-menu-item index="/movtype/5">社区</el-menu-item> -->
    <div class="menu-input">
      <el-input
        v-model="input"
        placeholder="Search"
        style = "width: 80%; margin-left: 3%"
        @keyup.enter="searchChange"
        :suffix-icon="Search"
      />
    </div>
    <div style="position: absolute; right: 0px;">
        <el-dropdown class="login-out" style="margin: 15px 11px" v-if="isLogining"  trigger="click">
          <span class="el-dropdown-link">
            {{ user.name }}
            <el-icon class="el-icon--right"><arrow-down /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item>
                  <router-link :to="'/personSapce/'+ user.id" style="text-decoration: none; color: #606266">个人空间</router-link>
              </el-dropdown-item>
                <el-dropdown-item v-if="user.is_admin">
                  <router-link :to="'/admin'" style="text-decoration: none; color: #606266">管理后台</router-link>
                </el-dropdown-item>
            
             
              <el-dropdown-item @click="loginOut">
                  登出
		          </el-dropdown-item>
              
            </el-dropdown-menu>
          </template>
        </el-dropdown>

        <el-button link type="primary" class="login" style="margin: 15px 11px; color: black" v-else @click="login">
            登录/注册
        </el-button>
    </div>
  </el-menu>
</template>

<script>
// 导航栏
import { ref } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { localRemove } from '../utils'
import { getUserInfo } from '../apis/login'
import { listLiveSessions } from '../apis/live'
import { ElMessage } from 'element-plus'


export default {
    name: "SakuraMenu",
    setup() {
        const store = useStore()
        const router = useRouter()
        // console.log(router.currentRoute.value)
        const activeIndex = ref('/')
        // console.log(activeIndex.value)
        // console.log(router.currentRoute.value)
        const input = ref('')
        const isLogining = ref(store.state.appStore.isLogining)
        
        const loginOut = function() {
          localRemove('token')
          window.location.reload()
        }

        const login = function() {
          router.push({ name: 'login' })
        }

        const gotoLive = async function() {
          try {
            const resp = await listLiveSessions()
            console.log('[直播] API返回:', resp)
            // 直播列表 API 返回数组，可能被包装成 {data: [...]} 格式
            let list = resp?.data?.data
            if (!Array.isArray(list)) {
              list = Array.isArray(resp?.data) ? resp.data : []
            }
            console.log('[直播] 处理后列表:', list)
            if (list.length > 0 && list[0].id) {
              console.log('[直播] 跳转到会话:', list[0].id)
              router.push({ name: 'live', params: { session_id: list[0].id } })
            } else {
              ElMessage({ type: 'info', message: '暂无直播场次' })
            }
          } catch (e) {
            console.error('gotoLive error:', e)
            ElMessage({ type: 'error', message: '获取直播信息失败' })
          }
        }

        return {
            router,
            activeIndex,
            input,
            store,
            isLogining,
            loginOut,
            login,
                gotoLive,
            Search
            }
    },

    data() {
      return {
        user: {}
      }
    },

    methods: {
        handleSelect(key, keyPath)  {
            // console.log(key)
            this.activeIndex = key
            this.input = ''
            
            // 特殊处理直播菜单项
            if (key === '__live__') {
              this.gotoLive()
              return
            }
            
            // 手动进行路由导航
            if (key && key !== this.router.currentRoute.value.path) {
              this.router.push(key)
            }
          },
        
        // 输入框输入数据时 路由改变
        searchChange(value) {
          if(this.input) {
            this.activeIndex = '/'
            this.router.push({ name: 'search', query: { keyword: this.input }})
          }
        },

        getUserInfo() {
          // If there's a token in localStorage, always try to fetch current user
          const token = localStorage.getItem('token')
          if (token) {
            getUserInfo().then(
              (res) => {
                console.log('[SakuraMenu] getUserInfo 响应:', res.data)
                if (res.data && res.data.code == 200) {
                  this.store.state.appStore.user = res.data.data
                  this.user = res.data.data  // 直接赋值确保响应式更新
                  console.log('[SakuraMenu] 用户信息已更新:', this.user)
                  console.log('[SakuraMenu] is_admin:', this.user.is_admin)
                } else {
                  ElMessage({
                    message: (res.data && res.data.message) || '获取用户信息失败',
                    type: 'warning',
                  })
                }
              }
            ).catch((error) => {
              console.error('[SakuraMenu] 获取用户信息失败:', error)
            })
          }
        },

        ToUserCenter() {
          console.log("前往用户中心")
          this.router.push({name: 'personSapce'})
        }

    },


    mounted() {
      this.router.isReady().then(
        () => {
          var currentPath = this.$route.fullPath
          if (currentPath.indexOf('search?keyword=') > -1) {
            this.input = this.$route.query.keyword ? this.$route.query.keyword : ''
            this.activeIndex = '/search'
          } else if (currentPath.indexOf('/movtype/') > -1) {
            this.activeIndex = currentPath
          } else if (currentPath.indexOf('/admin') > -1) {
            this.activeIndex = '/admin'
          } else if (currentPath.indexOf('/ai') > -1) {
            this.activeIndex = '/ai'
          } else if (currentPath === '/' || currentPath === '') {
            this.activeIndex = '/'
          }
        }
        ).catch(
          () => {
            this.input = ''
            this.activeIndex = '/'
          }
        )
    },

    created() {
      this.getUserInfo()
    },

    watch: {},

    computed: {
      moniterLogining() {
        return this.store.state.appStore.isLogining
      }
    }
}


</script>

<style>
.flex-grow {
  flex-grow: 1;
}


/* 取消过渡效果 */
.el-menu-item {
  border-bottom: 0 !important;
}

.el-menu-item.is-active {
  background-color: white !important;
  border-bottom: 0 !important;
}

.el-menu-item:focus {
  background-color: white !important;
}

.el-menu-item:hover {
  background-color: white !important;
  color: #24b8f2 !important;
}

/* .el-button.login:hover {
  color: #24b8f2
}

p.login-out:hover {
  color: #24b8f2
} */

.el-menu {
  border: none !important;
  height: 100%;
  position: relative;
}

.el-input {
  margin: 10px 0px;
}

div.menu-input {
  position: absolute;
  right: 10%;
  width: 25%;
}
</style>
