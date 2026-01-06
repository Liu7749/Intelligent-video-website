# 樱花动漫项目改写计划

## 项目现状分析

### 已实现功能
- ✅ FastAPI 后端框架（部分）
- ✅ 视频管理接口（基础）
- ✅ QA 问答路由（框架已有）
- ✅ Agent 搜索逻辑（基础）
- ✅ 直播会话管理（WebSocket 框架）
- ✅ 管理后台路由（框架）
- ✅ 前端 Vue3 + Vite 框架

### 需要完善的功能
1. **LLM 视频问答增强**
   - 完善 `services/llm.py` 的 `answer_movie_question` 逻辑
   - 支持多种 LLM 提供商（Ollama, OpenAI 等）
   - 添加向量数据库支持（semantic search）

2. **Agent Workflow 智能搜索**
   - 完善 `services/agent.py` 的 `run_agentic_search` 
   - 实现 Tool Call 机制（查询数据库工具）
   - 添加推理链和结果排序

3. **OBS Studio 直播集成**
   - 配置 RTMP 推流
   - 实现 HLS 适配
   - WebSocket 实时监控

4. **直播带货功能**
   - 直播商品管理
   - 订单创建/管理
   - 支付集成

5. **前端重构**
   - 视频详情页 QA 组件
   - 智能搜索页优化
   - 直播带货 UI
   - 管理后台完善

---

## 实现步骤

### Phase 1: FastAPI 后端完善（高优先级）

#### 1.1 完善视频问答功能
**文件**: `fastapi_app/app/services/llm.py`
- 增强 `answer_movie_question()` 函数
- 支持向量相似度搜索
- 添加问答上下文管理

#### 1.2 完善 Agent 智能搜索
**文件**: `fastapi_app/app/services/agent.py`
- 实现 Tool Call 机制
- 添加多轮对话支持
- 优化搜索结果排序

#### 1.3 OBS 直播支持
**新文件**: `fastapi_app/app/services/stream.py`
- RTMP 推流管理
- HLS 转码配置
- 实时监控

#### 1.4 直播带货
**新文件**: `fastapi_app/app/routers/commerce.py`
- 商品管理
- 订单管理
- 支付集成（可选）

**新数据模型**: `fastapi_app/app/db/models.py`
- `Product` 模型
- `Order` 模型
- `LiveStreamProduct` 关联表

### Phase 2: 前端重构（高优先级）

#### 2.1 视频详情页增强
**文件**: `sakura-comic-vue/src/components/MovDetail.vue`
- 添加 QA 组件
- 实时问答交互
- 加载状态处理

#### 2.2 智能搜索页优化
**文件**: `sakura-comic-vue/src/views/AISearchPage.vue`
- UI 优化
- 搜索历史记录
- 推荐展示优化

#### 2.3 直播页面
**新文件**: `sakura-comic-vue/src/views/LivePage.vue`
- 直播流播放
- 商品展示
- 实时互动

#### 2.4 管理后台
**新文件**: `sakura-comic-vue/src/views/admin/AdminLive.vue`
- 直播管理
- 商品管理
- 订单管理

### Phase 3: 数据库迁移

#### 3.1 模型更新
```sql
-- 直播商品表
CREATE TABLE IF NOT EXISTS live_stream_products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    live_session_id INT,
    product_id INT,
    price DECIMAL(10, 2),
    FOREIGN KEY (live_session_id) REFERENCES live_sessions(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- 订单表
CREATE TABLE IF NOT EXISTS orders (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    product_id INT,
    quantity INT,
    total_price DECIMAL(10, 2),
    status VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 商品表
CREATE TABLE IF NOT EXISTS products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255),
    description TEXT,
    price DECIMAL(10, 2),
    image_url VARCHAR(1024),
    stock INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 依赖更新

### FastAPI 后端需要添加
```
langchain
openai
ollama
redis
sqlalchemy[asyncio]
websockets
aiofiles
```

### 前端可选升级
```
markdown-it  # 支持 Markdown 渲染
hlsjs       # HLS 视频播放
socket.io-client  # WebSocket 支持
```

---

## 配置更新

### 环境变量 (.env)
```
# LLM 配置
LLM_PROVIDER=ollama  # ollama, openai
LLM_BASE_URL=http://localhost:11434
LLM_MODEL=mistral
LLM_API_KEY=

# 直播配置
RTMP_SERVER_URL=rtmp://localhost/live
HLS_OUTPUT_PATH=/tmp/hls

# 支付配置（可选）
PAYMENT_PROVIDER=stripe
STRIPE_API_KEY=
```

---

## 实现优先级

### 🔴 立即开始（Critical）
1. 完善 LLM 问答功能
2. 优化 Agent 搜索
3. 前端 QA 组件集成

### 🟡 次重要（High）
4. 直播商品/订单管理
5. 前端直播页面
6. 管理后台功能

### 🟢 可选（Medium）
7. OBS 集成优化
8. 支付集成
9. 性能优化

---

## 测试计划

1. 单元测试：LLM 集成、Agent 逻辑
2. 集成测试：端到端流程
3. 前端测试：组件交互
4. 性能测试：并发直播、大量查询

---

## 部署注意事项

1. 确保 LLM 服务运行（Ollama 或 OpenAI API）
2. 配置 Redis（缓存）
3. RTMP 服务配置（FFmpeg）
4. 数据库迁移脚本
5. 环境变量配置

