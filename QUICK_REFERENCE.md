# 🚀 快速参考卡片

## 启动命令

### 方案 A: 自动启动 (推荐)
```bash
# Linux/Mac
bash quick-start.sh

# Windows
quick-start.bat
```

### 方案 B: 手动启动

**终端 1 - 后端**
```bash
cd fastapi_app
uvicorn app.main:app --reload
```

**终端 2 - 前端**
```bash
cd sakura-comic-vue
npm run dev
```

**终端 3 - LLM (可选)**
```bash
ollama pull mistral
ollama serve
```

---

## 访问地址

| 应用 | 地址 | 说明 |
|------|------|------|
| 前端 | http://localhost:3000 | 主应用 |
| 后端 API | http://localhost:8000 | REST API |
| API 文档 | http://localhost:8000/docs | Swagger UI |
| Ollama | http://localhost:11434 | LLM 服务 |

---

## 核心功能

| 功能 | 路由 | 说明 |
|------|------|------|
| 视频问答 | `/movies/{id}/qa` | LLM 回答关于视频的问题 |
| Agent 搜索 | `/search/agent` | AI 智能推荐电影 |
| 直播 | `/live` | 直播会话管理 |
| 商品 | `/commerce/products` | 直播商品管理 |
| 订单 | `/commerce/orders` | 订单管理 |
| WebSocket | `/live/{id}/ws` | 实时聊天 |

---

## 前端路由

| 页面 | 路由 | 说明 |
|------|------|------|
| 首页 | `/` | 电影列表 |
| 搜索 | `/search` | 关键词搜索 |
| AI 推荐 | `/ai` | Agent 智能搜索 ✨ |
| 视频详情 | `/movdetail/:id` | 详情页 + QA ✨ |
| 直播带货 | `/live-shopping/:id` | 直播购物 ✨ |
| 管理后台 | `/admin` | 管理界面 |
| ├─ 直播管理 | `/admin/live` | 直播 + 商品 + 订单 ✨ |
| ├─ 用户管理 | `/admin/users` | 用户列表 |
| ├─ 视频管理 | `/admin/vods` | 视频列表 |
| └─ 评论管理 | `/admin/comments` | 评论列表 |

---

## 环境变量

### 后端 (.env)
```env
# 必需
DATABASE_URL=mysql+pymysql://user:password@localhost/sakura_comic

# LLM (推荐配置)
LLM_PROVIDER=ollama
LLM_BASE_URL=http://localhost:11434
LLM_MODEL=mistral

# 可选
RTMP_SERVER_URL=rtmp://localhost/live
HLS_OUTPUT_PATH=/tmp/hls
CORS_ORIGINS=["http://localhost:3000"]
```

### 前端 (.env.local)
```env
VITE_API_BASE=http://127.0.0.1:8000/api
```

---

## 常见问题

### Q1: LLM 服务无法连接
```bash
# 检查 Ollama 是否运行
curl http://localhost:11434

# 拉取模型
ollama pull mistral

# 启动服务
ollama serve
```

### Q2: 数据库连接失败
```bash
# 检查 MySQL 连接
mysql -u user -p -h localhost

# 创建数据库
CREATE DATABASE sakura_comic;

# 更新 .env
DATABASE_URL=mysql+pymysql://user:password@localhost/sakura_comic
```

### Q3: 前端无法连接后端
```bash
# 检查后端是否运行
curl http://localhost:8000/api/health

# 检查 .env.local
VITE_API_BASE=http://127.0.0.1:8000/api

# 清除缓存
npm cache clean --force
```

### Q4: 直播流无法播放
```bash
# 检查 FFmpeg
ffmpeg -version

# 检查 RTMP URL 配置
RTMP_SERVER_URL=rtmp://localhost/live

# 查看 FFmpeg 错误日志
```

---

## 文件清单

### 核心文件

**后端**
- `fastapi_app/app/main.py` - 应用入口
- `fastapi_app/app/routers/` - API 路由
- `fastapi_app/app/services/llm.py` - LLM 服务
- `fastapi_app/app/services/agent.py` - Agent 搜索
- `fastapi_app/app/services/stream.py` - 流媒体服务
- `fastapi_app/app/db/models.py` - 数据库模型

**前端**
- `sakura-comic-vue/src/views/AISearchPage.vue` - AI 搜索页
- `sakura-comic-vue/src/views/LiveShoppingPage.vue` - 直播带货页
- `sakura-comic-vue/src/components/MovieQA.vue` - QA 组件
- `sakura-comic-vue/src/views/admin/AdminLiveManagement.vue` - 管理后台

### 文档
- `DEPLOYMENT_GUIDE.md` - 完整部署指南 ⭐
- `FINAL_SUMMARY.md` - 项目总结 ⭐
- `MIGRATION_PLAN.md` - 改写计划

---

## 开发工作流

1. **创建分支**
   ```bash
   git checkout -b feature/my-feature
   ```

2. **安装依赖**
   ```bash
   # 后端
   cd fastapi_app && pip install -r requirements.txt
   
   # 前端
   cd sakura-comic-vue && npm install
   ```

3. **本地测试**
   ```bash
   # 后端
   uvicorn app.main:app --reload
   
   # 前端
   npm run dev
   ```

4. **提交代码**
   ```bash
   git add .
   git commit -m "feat: 添加新功能"
   git push origin feature/my-feature
   ```

---

## 生产部署检查清单

- [ ] 数据库已配置并包含初始数据
- [ ] LLM 服务已部署（Ollama 或 OpenAI）
- [ ] 环境变量已配置
- [ ] 前端已构建 (`npm run build`)
- [ ] 后端已部署 (Gunicorn/ASGI)
- [ ] Nginx 反向代理已配置
- [ ] HTTPS 证书已配置
- [ ] 日志记录已启用
- [ ] 监控告警已设置
- [ ] 备份策略已实施

---

## 性能优化建议

1. **数据库**
   - 添加索引: `CREATE INDEX idx_vod_name ON sakura_movdetail(vod_name)`
   - 启用查询缓存

2. **前端**
   - 代码分割: 动态 import
   - 图片优化: 压缩、webp 格式

3. **后端**
   - Redis 缓存热查询
   - 连接池优化
   - 请求超时配置

4. **直播流**
   - HLS 片段大小优化 (6-10s)
   - 异步处理

---

## 技术栈速查

| 层 | 技术 | 版本 |
|----|------|------|
| 后端框架 | FastAPI | 最新 |
| 后端服务器 | Uvicorn | 最新 |
| 数据库 ORM | SQLAlchemy | 1.4+ |
| LLM | Ollama/OpenAI | - |
| 前端框架 | Vue | 3.x |
| 前端构建 | Vite | 2.x |
| UI 库 | Element Plus | 2.x |

---

## 获取帮助

1. 📖 查看完整指南: [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)
2. 🏗️ 了解架构: [MIGRATION_PLAN.md](./MIGRATION_PLAN.md)  
3. ✅ 查看总结: [FINAL_SUMMARY.md](./FINAL_SUMMARY.md)
4. 💬 查看 API 文档: http://localhost:8000/docs

---

**快速参考完成！开始构建你的动漫平台吧！** 🌸✨
