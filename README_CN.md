# 🌸 樱花动漫平台 - 升级版

一个功能完整的动漫视频平台，包含 AI 驱动的推荐系统、直播带货、实时互动等高级功能。

> **最后更新**: 2024 年 12 月 31 日  
> **版本**: 1.0.0 (Production Ready)

## ✨ 核心功能

### 🎬 视频管理
- 电影详情展示（演员、类型、简介、年份等）
- 相关推荐
- 评论系统
- 收藏夹

### 🤖 AI 智能功能

#### 视频问答
在视频详情页提问，AI 立即回答关于该电影的问题
- 支持 Ollama（本地）和 OpenAI（云端）
- 自动 fallback 机制
- 问答历史记录

#### Agent 智能搜索
用自然语言描述观影需求，获得 AI 推荐
- 例："我想看一部 90 年代的经典动作片，有喜剧元素"
- LLM 分析并查询数据库
- 智能排序和推荐理由

### 📺 直播带货
完整的直播购物体验
- **直播流**: HLS 播放，实时同步
- **商品展示**: 直播间内展示商品
- **订单管理**: 一键购买、订单跟踪
- **实时聊天**: WebSocket 消息互动
- **后台管理**: 直播、商品、订单全面管理

### 🎥 OBS Studio 集成
- RTMP 推流支持
- 自动 HLS 转码
- 流状态监控
- 多场景管理

## 🚀 快速开始

### 前提条件
- Python 3.8+
- Node.js 14+
- MySQL 5.7+ (或 SQLite 开发环境)
- FFmpeg (用于直播)

### 自动安装
```bash
# Linux/Mac
bash quick-start.sh

# Windows
quick-start.bat
```

### 手动安装

**1. 后端**
```bash
cd fastapi_app
pip install -r requirements.txt
uvicorn app.main:app --reload
# 访问: http://localhost:8000
# API 文档: http://localhost:8000/docs
```

**2. 前端**
```bash
cd sakura-comic-vue
npm install
npm run dev
# 访问: http://localhost:3000
```

**3. LLM (可选)**
```bash
# 使用 Ollama
ollama pull mistral
ollama serve
# 或使用 OpenAI API
```

## 📁 项目结构

```
sakura-comic/
├── fastapi_app/                    # FastAPI 后端
│   ├── app/
│   │   ├── main.py                # 应用入口
│   │   ├── routers/               # API 路由
│   │   │   ├── movies.py          # 电影 API
│   │   │   ├── qa.py              # 问答 API ✨
│   │   │   ├── search_agent.py    # Agent 搜索 ✨
│   │   │   ├── live.py            # 直播 API ✨
│   │   │   ├── commerce.py        # 商品订单 ✨
│   │   │   └── admin.py           # 管理员 API
│   │   ├── services/              # 业务逻辑
│   │   │   ├── llm.py             # LLM 服务 ✨
│   │   │   ├── agent.py           # Agent 搜索 ✨
│   │   │   └── stream.py          # 流媒体服务 ✨
│   │   └── db/
│   │       ├── models.py          # 数据库模型 ✨
│   │       └── session.py         # 数据库会话
│   └── requirements.txt
│
├── sakura-comic-vue/               # Vue 3 前端
│   ├── src/
│   │   ├── views/
│   │   │   ├── AISearchPage.vue        # AI 搜索页 ✨
│   │   │   ├── LiveShoppingPage.vue    # 直播带货 ✨
│   │   │   ├── MovDetailPage.vue       # 视频详情 ✨
│   │   │   └── admin/
│   │   │       └── AdminLiveManagement.vue  # 管理后台 ✨
│   │   ├── components/
│   │   │   ├── MovieQA.vue        # QA 组件 ✨
│   │   │   └── ...
│   │   └── apis/
│   │       └── movieQA.js         # QA API ✨
│   └── package.json
│
├── DEPLOYMENT_GUIDE.md             # 部署指南 (详细)
├── MIGRATION_PLAN.md               # 改写计划
├── FINAL_SUMMARY.md                # 完成总结 (详细)
└── quick-start.{sh,bat}           # 快速启动脚本

✨ = 新增或大幅改动
```

## 🔑 API 示例

### 视频问答
```bash
curl -X POST http://localhost:8000/api/movies/1/qa \
  -H "Content-Type: application/json" \
  -d '{"question": "这部电影的主演是谁？"}'

# 响应
{
  "answer": "这部电影的主演是...",
  "sources": ["movie:1"]
}
```

### Agent 搜索
```bash
curl -X POST http://localhost:8000/api/search/agent \
  -H "Content-Type: application/json" \
  -d '{"query": "想看一部经典动作片", "top_k": 5}'

# 响应
{
  "items": [
    {
      "movie_id": 1,
      "title": "电影名称",
      "reason": "推荐理由"
    }
  ]
}
```

### 创建订单
```bash
curl -X POST http://localhost:8000/api/commerce/orders \
  -H "Content-Type: application/json" \
  -d {
    "session_id": 1,
    "product_id": 1,
    "buyer_name": "张三",
    "quantity": 1
  }
```

## 🔧 环境配置

### 后端 (.env)
```env
# 数据库
DATABASE_URL=mysql+pymysql://user:password@localhost/sakura_comic

# LLM
LLM_PROVIDER=ollama
LLM_BASE_URL=http://localhost:11434
LLM_MODEL=mistral
LLM_API_KEY=  # OpenAI 时需要

# 直播
RTMP_SERVER_URL=rtmp://localhost/live
HLS_OUTPUT_PATH=/tmp/hls
STREAM_KEY=default_key

# 安全
SECRET_KEY=your_secret_key_here
```

### 前端 (.env.local)
```env
VITE_API_BASE=http://127.0.0.1:8000/api
```

## 📊 技术栈

### 后端
- **框架**: FastAPI + Uvicorn
- **数据库**: SQLAlchemy + MySQL
- **LLM**: Ollama / OpenAI
- **流媒体**: FFmpeg + HLS
- **实时**: WebSocket

### 前端
- **框架**: Vue 3 + Vite
- **UI**: Element Plus
- **HTTP**: Axios
- **状态**: Vuex
- **视频**: HTML5 Video + HLS.js

## 🧪 功能演示

### 场景 1: AI 回答电影问题
1. 进入视频详情页
2. 在"智能助手"输入问题，如"主演有哪些？"
3. AI 瞬间生成答案

### 场景 2: 智能推荐电影
1. 进入 AI 智能搜索页
2. 输入描述："我想看一部治愈系的搞笑动漫"
3. 获得 AI 推荐的电影列表和推荐理由

### 场景 3: 直播带货
1. 进入直播带货页面
2. 观看 HLS 直播流
3. 从右侧商品列表选择购买
4. 输入名字完成下单
5. 查看实时订单和聊天

### 场景 4: 后台管理
1. 登录管理后台 (/admin)
2. 直播管理：启动/停止直播
3. 商品管理：添加新商品
4. 订单管理：跟踪和处理订单

## 📈 部署

### 开发环境
```bash
# 使用快速启动脚本
bash quick-start.sh
```

### 生产环境
详见 [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)

关键步骤：
1. 配置数据库和环境变量
2. 后端：使用 Gunicorn + Nginx
3. 前端：构建生产包
4. 使用 Docker/Kubernetes 编排（可选）

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 📞 技术支持

- 📖 详细文档: [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)
- 🏗️ 架构说明: [MIGRATION_PLAN.md](./MIGRATION_PLAN.md)
- ✅ 完成总结: [FINAL_SUMMARY.md](./FINAL_SUMMARY.md)

## 🌟 特别感谢

感谢所有为该项目做出贡献的开发者和设计师！

---

**樱花动漫平台** - 让动漫观看体验更加智能和有趣! 🌸✨

