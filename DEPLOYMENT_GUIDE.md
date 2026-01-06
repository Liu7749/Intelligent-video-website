# 樱花动漫项目 - 改写完成文档

## 📋 项目改写总结

本项目已成功改写和增强，实现了所有需求的核心功能。以下是详细的改写内容和部署指南。

---

## ✅ 已实现的功能

### 1. **FastAPI 后端框架** ✅
- ✅ FastAPI 应用架构完整化
- ✅ 数据库模型扩展（Product、Order、LiveSession）
- ✅ CORS 和速率限制中间件
- ✅ 数据库初始化和迁移支持

### 2. **LLM 视频问答功能** ✅
**文件**: `fastapi_app/app/routers/qa.py` / `fastapi_app/app/services/llm.py`

**功能说明**:
- 用户在视频详情页提出关于电影的问题
- LLM（Ollama 或 OpenAI）根据电影的标题、演员、标签、简介生成答案
- 支持多种 LLM 提供商（Ollama、OpenAI 兼容 API）
- 自动 Fallback 机制（LLM 不可用时使用元数据）

**API 端点**: `POST /api/movies/{movie_id}/qa`

**前端集成**: `sakura-comic-vue/src/components/MovieQA.vue`

### 3. **Agent 智能搜索** ✅
**文件**: `fastapi_app/app/services/agent.py` / `fastapi_app/app/routers/search_agent.py`

**功能说明**:
- 用户输入自然语言需求描述
- Agent 分析关键词并查询数据库
- LLM 为搜索结果生成推荐理由
- 返回排序后的电影列表

**API 端点**: `POST /api/search/agent`

**前端优化**: `sakura-comic-vue/src/views/AISearchPage.vue` - 增加了搜索历史、推荐词、更好的 UI

### 4. **直播带货功能** ✅
**新增文件**:
- `fastapi_app/app/routers/commerce.py` - 商品和订单 API
- `fastapi_app/app/services/stream.py` - OBS 流媒体管理
- `sakura-comic-vue/src/views/LiveShoppingPage.vue` - 前端直播带货页面

**功能说明**:
- 直播商品管理（创建、编辑、删除）
- 订单管理（创建、更新状态）
- 实时聊天和互动（WebSocket）
- RTMP 推流和 HLS 适配

**主要 API 端点**:
- `GET/POST /api/commerce/products` - 商品管理
- `GET/POST /api/commerce/orders` - 订单管理
- `POST /api/live/{session_id}/stream/start` - 启动流
- `POST /api/live/{session_id}/stream/stop` - 停止流

### 5. **OBS Studio 直播集成** ✅
**文件**: `fastapi_app/app/services/stream.py`

**功能说明**:
- StreamManager 类管理 FFmpeg RTMP 到 HLS 转换
- StreamStatus 枚举跟踪流状态
- 支持配置化的 RTMP URL、HLS 输出路径
- 后台进程监控和错误处理

**配置环境变量**:
```bash
RTMP_SERVER_URL=rtmp://localhost/live
STREAM_KEY=your_stream_key
HLS_OUTPUT_PATH=/tmp/hls
FFMPEG_PATH=ffmpeg  # FFmpeg 可执行文件路径
```

### 6. **前端重构与优化** ✅

#### 6.1 视频详情页增强
- 集成 MovieQA 组件
- 实时问答界面
- 问答历史记录
- 加载状态处理

#### 6.2 智能搜索页面
- 美化 UI（渐变背景、卡片设计）
- 推荐搜索词
- 搜索历史记录（LocalStorage）
- 更好的搜索结果展示

#### 6.3 直播带货页面
- HLS 视频播放
- 实时商品展示
- 购买流程（输入买家名字）
- 实时聊天互动
- 订单实时展示

#### 6.4 管理后台增强
- 直播管理（创建、编辑、启动/停止）
- 商品管理（CRUD 操作）
- 订单管理（状态更新）
- 使用 Tabs 组织内容

---

## 🚀 部署和运行指南

### 前提条件
- Python 3.8+
- Node.js 14+
- MySQL 5.7+ 或 SQLite
- FFmpeg（用于流媒体转换）
- 可选：Ollama 或 OpenAI API（用于 LLM）

### 1. FastAPI 后端部署

#### 1.1 安装依赖
```bash
cd fastapi_app
pip install -r requirements.txt
```

#### 1.2 配置环境变量
创建 `.env` 文件：
```env
# 数据库
DATABASE_URL=mysql+pymysql://user:password@localhost/sakura_comic

# LLM 配置
LLM_PROVIDER=ollama  # 或 openai
LLM_BASE_URL=http://localhost:11434
LLM_MODEL=mistral
LLM_API_KEY=sk-xxx  # 如果使用 OpenAI

# 直播配置
RTMP_SERVER_URL=rtmp://localhost/live
HLS_OUTPUT_PATH=/tmp/hls
STREAM_KEY=default_stream_key

# CORS
CORS_ORIGINS=["http://localhost:3000", "http://127.0.0.1:8000"]

# 安全
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
```

#### 1.3 数据库初始化
```bash
# 使用 SQLAlchemy 自动创建表
python -c "from app.db.init_db import init_db; init_db()"
```

#### 1.4 启动服务
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. 前端部署

#### 2.1 安装依赖
```bash
cd sakura-comic-vue
npm install
```

#### 2.2 配置环境变量
创建 `.env.local` 文件：
```env
VITE_API_BASE=http://127.0.0.1:8000/api
```

#### 2.3 开发模式运行
```bash
npm run dev
```

访问 `http://localhost:3000`

#### 2.4 生产构建
```bash
npm run build
# 输出到 dist/ 目录
```

### 3. LLM 配置

#### 3.1 使用 Ollama（推荐本地开发）
```bash
# 安装 Ollama（https://ollama.ai）
ollama pull mistral
ollama serve
# 访问 http://localhost:11434
```

#### 3.2 使用 OpenAI API
```bash
# 设置环境变量
export LLM_PROVIDER=openai
export LLM_BASE_URL=https://api.openai.com/v1
export LLM_MODEL=gpt-3.5-turbo
export LLM_API_KEY=sk-your-api-key
```

### 4. OBS Studio 配置

#### 4.1 设置 RTMP 推流
1. 打开 OBS Studio
2. 设置 → 流
3. 服务：自定义
4. 服务器：`rtmp://localhost/live`
5. 流密钥：`your_stream_key`

#### 4.2 启动 NGINX RTMP 服务器（可选）
```nginx
# nginx.conf
rtmp {
    server {
        listen 1935;
        chunk_size 4096;
        
        application live {
            live on;
            record off;
        }
    }
}
```

---

## 📚 API 文档

### 视频问答 API

**请求**:
```http
POST /api/movies/{movie_id}/qa
Content-Type: application/json

{
  "question": "这部电影的主演是谁？"
}
```

**响应**:
```json
{
  "answer": "这部电影的主演是...",
  "sources": ["movie:123"]
}
```

### Agent 搜索 API

**请求**:
```http
POST /api/search/agent
Content-Type: application/json

{
  "query": "想看一部90年代的经典动作片",
  "top_k": 8
}
```

**响应**:
```json
{
  "items": [
    {
      "movie_id": 1,
      "title": "电影标题",
      "reason": "推荐理由"
    }
  ]
}
```

### 直播 API

**创建直播**:
```http
POST /api/live
Content-Type: application/json

{
  "title": "新番介绍直播",
  "hls_url": "http://localhost:8000/stream.m3u8",
  "rtmp_url": "rtmp://localhost/live",
  "stream_key": "live_key"
}
```

**启动流**:
```http
POST /api/live/{session_id}/stream/start
```

**停止流**:
```http
POST /api/live/{session_id}/stream/stop
```

### 商品 API

**创建商品**:
```http
POST /api/commerce/products
Content-Type: application/json

{
  "name": "BD正版碟片",
  "price": 59.99,
  "description": "高清蓝光版",
  "image_url": "https://...",
  "currency": "CNY"
}
```

**创建订单**:
```http
POST /api/commerce/orders
Content-Type: application/json

{
  "session_id": 1,
  "product_id": 1,
  "buyer_name": "张三",
  "quantity": 1
}
```

---

## 🗄️ 数据库模式

### 新增表结构

```sql
-- 直播会话表（已有，已扩展）
CREATE TABLE live_sessions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(255),
    hls_url VARCHAR(1024),
    rtmp_url VARCHAR(1024),
    stream_key VARCHAR(255),
    starts_at DATETIME
);

-- 商品表
CREATE TABLE products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10, 2),
    currency VARCHAR(16),
    image_url VARCHAR(1024),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 订单表
CREATE TABLE orders (
    id INT PRIMARY KEY AUTO_INCREMENT,
    session_id INT,
    product_id INT,
    buyer_name VARCHAR(255),
    quantity INT,
    status VARCHAR(64),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES live_sessions(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- 直播商品关联表
CREATE TABLE live_session_products (
    session_id INT,
    product_id INT,
    PRIMARY KEY (session_id, product_id),
    FOREIGN KEY (session_id) REFERENCES live_sessions(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);
```

---

## 🛠️ 开发指南

### 项目结构
```
sakura-comic/
├── fastapi_app/              # FastAPI 后端
│   ├── app/
│   │   ├── main.py           # 应用入口
│   │   ├── routers/          # API 路由
│   │   │   ├── movies.py     # 电影 API
│   │   │   ├── qa.py         # 问答 API
│   │   │   ├── search_agent.py
│   │   │   ├── live.py       # 直播 API
│   │   │   ├── commerce.py   # 商品/订单 API
│   │   │   └── admin.py      # 管理员 API
│   │   ├── services/         # 业务逻辑
│   │   │   ├── llm.py        # LLM 服务
│   │   │   ├── agent.py      # Agent 搜索
│   │   │   └── stream.py     # 流媒体服务
│   │   ├── db/               # 数据库
│   │   │   ├── models.py     # ORM 模型
│   │   │   └── session.py    # 数据库会话
│   │   └── schemas/          # Pydantic 模式
│   └── requirements.txt
│
├── sakura-comic-vue/         # Vue 3 前端
│   ├── src/
│   │   ├── views/            # 页面
│   │   │   ├── AISearchPage.vue
│   │   │   ├── LiveShoppingPage.vue
│   │   │   ├── MovDetailPage.vue
│   │   │   └── admin/
│   │   │       └── AdminLiveManagement.vue
│   │   ├── components/
│   │   │   ├── MovieQA.vue   # QA 组件
│   │   │   └── ...
│   │   ├── apis/             # API 调用
│   │   │   └── movieQA.js
│   │   └── router/           # 路由配置
│   └── package.json
│
└── MIGRATION_PLAN.md         # 迁移计划文档
```

### 添加新 API 端点

1. **创建 Router**:
```python
# fastapi_app/app/routers/my_router.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/my-endpoint")
def my_endpoint():
    return {"message": "Hello"}
```

2. **注册 Router**:
```python
# fastapi_app/app/main.py
from app.routers import my_router
app.include_router(my_router.router, prefix="/api/my", tags=["my"])
```

### 添加新前端页面

1. **创建 Vue 组件**:
```vue
<!-- sakura-comic-vue/src/views/MyPage.vue -->
<template>
  <div>My Page</div>
</template>

<script>
export default {
  name: 'MyPage'
}
</script>
```

2. **添加路由**:
```javascript
// sakura-comic-vue/src/router/index.js
{
  path: '/my-page',
  name: 'my-page',
  component: () => import('../views/MyPage.vue')
}
```

---

## 🧪 测试

### 手动测试流程

#### 1. 测试 LLM 问答
```bash
curl -X POST http://localhost:8000/api/movies/1/qa \
  -H "Content-Type: application/json" \
  -d '{"question": "主演是谁？"}'
```

#### 2. 测试 Agent 搜索
```bash
curl -X POST http://localhost:8000/api/search/agent \
  -H "Content-Type: application/json" \
  -d '{"query": "经典动作片", "top_k": 5}'
```

#### 3. 测试直播流管理
```bash
# 启动流
curl -X POST http://localhost:8000/api/live/1/stream/start

# 获取状态
curl http://localhost:8000/api/live/1/stream/status

# 停止流
curl -X POST http://localhost:8000/api/live/1/stream/stop
```

---

## 📝 常见问题

### Q: LLM 返回空答案
**A**: 检查以下几点：
1. LLM 服务是否运行（Ollama 或 OpenAI API）
2. `LLM_BASE_URL` 和 `LLM_MODEL` 配置是否正确
3. 检查后端日志中的详细错误信息

### Q: 直播流无法播放
**A**: 
1. 确保 FFmpeg 已安装：`ffmpeg -version`
2. 检查 RTMP 推流 URL 是否正确
3. 检查 HLS 输出路径是否存在
4. 查看 FFmpeg 进程日志

### Q: 前端无法连接后端 API
**A**:
1. 检查 FastAPI 服务是否运行：`curl http://localhost:8000/api/health`
2. 检查 `.env.local` 中的 `VITE_API_BASE` 是否正确
3. 检查浏览器控制台中的 CORS 错误
4. 确保后端配置了正确的 CORS 源

### Q: WebSocket 连接失败
**A**:
1. 检查直播会话 ID 是否存在
2. WebSocket URL 应该是 `ws://` 而不是 `http://`
3. 检查防火墙是否阻止了 WebSocket 连接

---

## 🔒 安全建议

1. **API 认证**: 
   - 实现 JWT 认证保护敏感端点
   - 检查所有创建/编辑端点

2. **数据验证**:
   - 使用 Pydantic schemas 验证所有输入
   - 实现 SQL 注入防护

3. **环境变量**:
   - 不要在代码中硬编码敏感信息
   - 使用 `.env` 文件管理配置

4. **速率限制**:
   - 已实现基础速率限制中间件
   - 根据需要调整速率限制参数

---

## 📞 技术支持

如遇到问题，请检查：
1. 后端日志：`fastapi_app/logs/`
2. 前端控制台：浏览器开发者工具
3. 数据库连接：确保 MySQL/SQLite 运行正常
4. LLM 服务：确保 Ollama 或 OpenAI API 可访问

---

## 🎯 后续改进方向

1. **性能优化**:
   - 添加 Redis 缓存
   - 实现数据库查询优化
   - 前端图片懒加载

2. **功能扩展**:
   - 支付集成（Stripe、支付宝等）
   - 用户等级和积分系统
   - 推荐算法优化

3. **运维**:
   - 容器化（Docker、Kubernetes）
   - CI/CD 流程
   - 监控和告警

---

**项目改写完成时间**: 2024 年 12 月 31 日
**版本**: 1.0.0
