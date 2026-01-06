# 👨‍💻 开发者指南

本指南帮助开发者快速理解和扩展樱花动漫平台。

---

## 🏗️ 架构概览

### 三层架构

```
┌─────────────────────────────────────┐
│         前端层 (Vue 3)              │
│  (Components, Views, Router)        │
└─────────────┬───────────────────────┘
              │ HTTP/WebSocket
┌─────────────▼───────────────────────┐
│        应用层 (FastAPI)             │
│  (Routers, Schemas, Middleware)     │
└─────────────┬───────────────────────┘
              │ SQL
┌─────────────▼───────────────────────┐
│      数据层 (MySQL/SQLite)          │
│  (ORM Models, Database)             │
└─────────────────────────────────────┘
```

### 数据流

```
用户交互 (前端)
    ↓
Vue 组件 (views/components)
    ↓
API 调用 (apis/*.js)
    ↓
FastAPI 路由 (routers/*.py)
    ↓
业务逻辑 (services/*.py)
    ↓
数据库查询 (db/models.py)
    ↓
返回响应
```

---

## 📂 项目结构详解

### 后端结构

```
fastapi_app/
├── app/
│   ├── __init__.py
│   ├── main.py                 # 应用入口，路由注册
│   ├── config.py               # 配置管理
│   ├── dependencies.py         # 依赖注入
│   ├── middleware.py           # 中间件 (速率限制)
│   │
│   ├── routers/                # API 路由
│   │   ├── health.py           # 健康检查
│   │   ├── movies.py           # 电影 API
│   │   ├── qa.py               # 问答 API ✨
│   │   ├── search_agent.py     # Agent 搜索 ✨
│   │   ├── live.py             # 直播 API ✨
│   │   ├── commerce.py         # 商品/订单 ✨
│   │   └── admin.py            # 管理员 API
│   │
│   ├── services/               # 业务逻辑层
│   │   ├── llm.py              # LLM 服务
│   │   ├── agent.py            # Agent 搜索
│   │   ├── stream.py           # 流媒体服务 ✨
│   │   └── __init__.py
│   │
│   ├── db/                     # 数据库层
│   │   ├── models.py           # ORM 模型 ✨
│   │   ├── session.py          # 数据库会话
│   │   ├── init_db.py          # 数据库初始化
│   │   ├── vector_store.py     # 向量存储
│   │   └── __init__.py
│   │
│   ├── schemas/                # Pydantic 数据模型
│   │   ├── common.py           # 通用模型
│   │   ├── movies.py           # 电影模型
│   │   ├── admin.py            # 管理模型
│   │   ├── live.py             # 直播模型
│   │   └── __init__.py
│   │
│   ├── core/                   # 核心功能
│   │   ├── security.py         # 安全认证
│   │   └── __init__.py
│   │
│   └── __pycache__/
│
├── tests/                      # 测试文件 (待补充)
├── requirements.txt            # Python 依赖
├── .env                        # 环境变量 (示例)
└── start_fastapi.bat          # 启动脚本
```

### 前端结构

```
sakura-comic-vue/
├── src/
│   ├── main.js                 # 应用入口
│   ├── App.vue                 # 根组件
│   ├── index.css               # 全局样式
│   │
│   ├── views/                  # 页面组件
│   │   ├── MovieHome.vue       # 首页
│   │   ├── MovDetailPage.vue   # 详情页 ✨
│   │   ├── AISearchPage.vue    # AI 搜索页 ✨
│   │   ├── LiveShoppingPage.vue # 直播带货 ✨
│   │   ├── Login.vue           # 登录页
│   │   ├── PersonalSapcePage.vue
│   │   ├── MoviePage.vue
│   │   ├── MovieKeywordPage.vue
│   │   ├── LivePage.vue
│   │   └── admin/              # 管理后台
│   │       ├── AdminUsers.vue
│   │       ├── AdminVods.vue
│   │       ├── AdminComments.vue
│   │       └── AdminLiveManagement.vue ✨
│   │
│   ├── components/             # 可复用组件
│   │   ├── MovieQA.vue         # QA 组件 ✨
│   │   ├── MovDetail.vue
│   │   ├── Comments.vue
│   │   ├── Footer.vue
│   │   ├── SakuraMenu.vue
│   │   ├── MovieCardList.vue
│   │   ├── VideoPlay.vue
│   │   └── ...
│   │
│   ├── apis/                   # API 调用
│   │   ├── movieQA.js          # QA API ✨
│   │   ├── agentSearch.js
│   │   ├── getMovDetail.js
│   │   ├── getMovInfo.js
│   │   ├── comments.js
│   │   ├── live.js
│   │   ├── login.js
│   │   └── ...
│   │
│   ├── router/                 # 路由配置
│   │   └── index.js            # 路由定义 ✨
│   │
│   ├── store/                  # Vuex 状态管理
│   │   ├── index.js
│   │   └── appStore/
│   │       ├── state.js
│   │       ├── mutations.js
│   │       ├── actions.js
│   │       └── getters.js
│   │
│   ├── utils/                  # 工具函数
│   │   └── index.js
│   │
│   ├── request/                # HTTP 配置
│   │   └── index.js            # Axios 实例
│   │
│   ├── assets/                 # 静态资源
│   └── public/                 # 公共资源
│
├── index.html                  # HTML 入口
├── vite.config.js              # Vite 配置
├── package.json                # NPM 依赖
└── .env.local                  # 环境变量
```

---

## 🔧 核心功能实现

### 1. LLM 服务

**文件**: `fastapi_app/app/services/llm.py`

```python
def answer_movie_question(movie_id: int, question: str, db: Session) -> Tuple[str, list[str]]:
    """
    主流程:
    1. 从数据库查询电影信息
    2. 提取电影上下文 (标题、演员、标签、简介)
    3. 调用 LLM (Ollama 或 OpenAI)
    4. 生成答案并返回
    """
```

**支持的 LLM 提供商**:
- Ollama (本地部署)
- OpenAI (云服务)
- 其他兼容 API

**关键配置**:
```
LLM_PROVIDER=ollama|openai
LLM_BASE_URL=http://localhost:11434
LLM_MODEL=mistral|gpt-3.5-turbo
LLM_API_KEY=your_key (OpenAI 时需要)
```

### 2. Agent 搜索

**文件**: `fastapi_app/app/services/agent.py`

```python
def run_agentic_search(query: str, top_k: int, db: Session) -> list[AgentSearchItem]:
    """
    主流程:
    1. 解析用户查询
    2. 查询数据库 (sakura_movdetail)
    3. 使用 SequenceMatcher 计算相似度
    4. 调用 LLM 生成推荐理由
    5. 排序并返回结果
    """
```

**搜索算法**:
```
keyword -> DB query -> similarity score -> LLM reason -> sorted results
```

### 3. 流媒体服务

**文件**: `fastapi_app/app/services/stream.py`

```python
class StreamManager:
    """
    管理 OBS RTMP 推流和 HLS 转码
    
    状态流:
    IDLE -> STARTING -> ACTIVE -> STOPPING -> STOPPED
    """
    
    def start_streaming(self, rtmp_url: str, stream_key: str) -> bool:
        # 启动 FFmpeg 进程
        # 输入: RTMP
        # 输出: HLS m3u8/ts
        pass
    
    def stop_streaming(self) -> bool:
        # 停止 FFmpeg 进程
        pass
    
    def get_status(self) -> dict:
        # 返回流状态和上线时间
        pass
```

---

## 🔌 添加新功能

### 添加新 API 端点

**步骤 1**: 创建 schema (数据模型)

```python
# app/schemas/my_schema.py
from pydantic import BaseModel

class MyRequest(BaseModel):
    field1: str
    field2: int

class MyResponse(BaseModel):
    result: str
```

**步骤 2**: 创建 router

```python
# app/routers/my_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import models
from app.dependencies import get_db
from app.schemas.my_schema import MyRequest, MyResponse

router = APIRouter()

@router.post("/my-endpoint", response_model=MyResponse)
def my_endpoint(payload: MyRequest, db: Session = Depends(get_db)):
    # 业务逻辑
    return MyResponse(result="success")
```

**步骤 3**: 注册路由

```python
# app/main.py
from app.routers import my_router

app.include_router(my_router.router, prefix="/api/my", tags=["my"])
```

**步骤 4**: 测试 API

```bash
# 访问 API 文档
http://localhost:8000/docs

# 或用 curl
curl -X POST http://localhost:8000/api/my/my-endpoint \
  -H "Content-Type: application/json" \
  -d '{"field1": "value", "field2": 123}'
```

### 添加新前端页面

**步骤 1**: 创建组件

```vue
<!-- src/views/MyPage.vue -->
<template>
  <div class="my-page">
    <h1>我的页面</h1>
    <button @click="fetchData">加载数据</button>
    <div v-if="loading">加载中...</div>
    <div v-else>{{ data }}</div>
  </div>
</template>

<script>
import { myApi } from '../apis/myApi'

export default {
  name: 'MyPage',
  data() {
    return {
      data: null,
      loading: false
    }
  },
  methods: {
    async fetchData() {
      this.loading = true
      try {
        const response = await myApi()
        this.data = response.data
      } catch (error) {
        this.$message.error('加载失败')
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.my-page {
  padding: 20px;
}
</style>
```

**步骤 2**: 创建 API 调用

```javascript
// src/apis/myApi.js
import { service } from '../request'

export const myApi = () => {
  return service.get('/my/my-endpoint')
}
```

**步骤 3**: 添加路由

```javascript
// src/router/index.js
{
  path: '/my-page',
  name: 'my-page',
  component: () => import('../views/MyPage.vue')
}
```

**步骤 4**: 更新菜单

```vue
<!-- 在菜单中添加链接 -->
<router-link to="/my-page">我的页面</router-link>
```

---

## 🧪 测试指南

### 后端单元测试

```python
# tests/test_llm.py
import pytest
from app.services.llm import answer_movie_question

def test_answer_movie_question(db_session):
    """测试 LLM 问答"""
    answer, sources = answer_movie_question(1, "主演?", db_session)
    assert answer
    assert sources
    assert "movie:1" in sources
```

### 前端单元测试

```javascript
// tests/MovieQA.spec.js
import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import MovieQA from '../components/MovieQA.vue'

describe('MovieQA', () => {
  it('renders correctly', () => {
    const wrapper = mount(MovieQA, {
      props: { movieId: 1 }
    })
    expect(wrapper.find('.qa-container').exists()).toBe(true)
  })
})
```

### 集成测试

```python
# tests/test_api.py
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_qa_endpoint():
    response = client.post(
        "/api/movies/1/qa",
        json={"question": "主演?"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
```

---

## 🐛 调试技巧

### 后端调试

```python
# 1. 添加日志
import logging
logger = logging.getLogger(__name__)
logger.info(f"Debug: {variable}")

# 2. 使用 print
print(f"[DEBUG] {variable}")

# 3. 使用调试器
import pdb; pdb.set_trace()

# 4. 查看 API 文档
# http://localhost:8000/docs
```

### 前端调试

```javascript
// 1. 浏览器控制台
console.log('Debug:', variable)

// 2. Vue DevTools
// 安装浏览器插件

// 3. 网络标签
// F12 -> Network 标签查看 API 请求

// 4. 源代码
// F12 -> Sources 标签设置断点
```

---

## 📊 性能优化

### 数据库优化

```sql
-- 添加索引
CREATE INDEX idx_vod_name ON sakura_movdetail(vod_name);
CREATE INDEX idx_vod_class ON sakura_movdetail(vod_class);

-- 查询优化
-- 避免 SELECT *, 使用具体列
SELECT vod_name, vod_pic FROM sakura_movdetail LIMIT 10;
```

### API 优化

```python
# 1. 分页查询
@router.get("/movies")
def list_movies(skip: int = 0, limit: int = 20):
    return db.query(models.Movie).offset(skip).limit(limit).all()

# 2. 缓存热查询
from functools import lru_cache
@lru_cache(maxsize=100)
def get_popular_movies():
    return db.query(models.Movie).all()

# 3. 异步处理
from fastapi import BackgroundTasks
@router.post("/process")
async def process(background_tasks: BackgroundTasks):
    background_tasks.add_task(long_task)
    return {"status": "processing"}
```

### 前端优化

```javascript
// 1. 组件懒加载
const MyComponent = () => import('./MyComponent.vue')

// 2. 图片懒加载
<img v-lazy="imageUrl" />

// 3. 虚拟滚动
<virtual-list :items="largeList" />
```

---

## 🚀 部署检查清单

- [ ] 所有依赖已安装
- [ ] 环境变量已配置
- [ ] 数据库已迁移
- [ ] LLM 服务已启动
- [ ] 前端已构建
- [ ] API 文档已验证
- [ ] SSL 证书已配置
- [ ] 日志记录已启用
- [ ] 监控告警已设置
- [ ] 备份策略已实施

---

## 📚 参考资源

### 官方文档
- FastAPI: https://fastapi.tiangolo.com
- Vue 3: https://vuejs.org
- SQLAlchemy: https://sqlalchemy.org
- Element Plus: https://element-plus.org

### 在线工具
- FastAPI Swagger: http://localhost:8000/docs
- JSON 格式化: https://jsonformatter.org
- 正则表达式: https://regex101.com

### 常用命令

```bash
# Python 虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# NPM 命令
npm install
npm run dev
npm run build
npm run lint

# Git 命令
git clone <repo>
git checkout -b feature/my-feature
git add .
git commit -m "feat: description"
git push origin feature/my-feature
```

---

## 💡 最佳实践

### 代码风格
- 使用黑色风格格式化 Python 代码
- 使用 ESLint 规范 JavaScript 代码
- 命名规范：camelCase (JS), snake_case (Python)
- 添加类型提示和文档字符串

### 安全性
- 永不提交敏感信息到版本控制
- 使用环境变量管理配置
- 验证所有用户输入
- 使用 HTTPS 和 JWT 认证

### 可维护性
- 保持代码简洁清晰
- 写有意义的提交信息
- 添加单元测试
- 定期重构代码

---

**祝你开发愉快！** 🚀✨
