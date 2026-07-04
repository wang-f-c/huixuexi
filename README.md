# 惠学习

> 基于大模型的个性化资源生成与学习多智能体系统

## 项目简介

惠学习是一个面向计算机专业学生的智能学习辅导平台，基于**多智能体协同架构**，利用大语言模型（LLM）和向量检索技术，为学生提供个性化学习路径规划、多类型学习资源自动生成、智能辅导答疑等一站式学习服务。

### 核心特性

- **对话式学习画像构建**：通过自然对话逐步了解学生的学习水平、认知风格、易错点等 6 个维度，形成精准的学生画像
- **多智能体协同资源生成**：9 个专业智能体协同工作，自动生成文档、思维导图、练习题、代码案例、教学动画等 5 种以上类型的学习资源
- **个性化学习路径规划**：基于学生画像自动规划学习路径，支持节点状态流转、掌握度自评、DAG 可视化
- **RAG 智能辅导答疑**：结合 35 门计算机课程知识库，提供准确、可靠的 AI 答疑
- **六维度学习评估**：从知识掌握、学习效率、资源利用等维度量化评估学习效果

---

## 系统架构

```
┌─────────────────────────────────────────────────┐
│                OrchestratorAgent                 │
│                (编排调度中心)                      │
├─────────────────────────────────────────────────┤
│  PlannerAgent → [Document, Mindmap, Quiz, Code,  │
│   Video] Agents → ReviewAgent                    │
│                                                  │
│  ProfileAgent  │  TutorAgent  │  PushAgent       │
└─────────────────────────────────────────────────┘
         │              │              │
    ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
    │  MySQL  │   │  FAISS  │   │  Redis  │
    └─────────┘   └─────────┘   └─────────┘
```

### 智能体列表

| 智能体 | 职责 |
|--------|------|
| PlannerAgent | 分析主题和画像，制定资源生成计划 |
| DocumentAgent | 生成结构化的学习文档 |
| MindmapAgent | 生成知识点思维导图 |
| QuizAgent | 生成选择题/填空题/简答题/编程题 |
| CodeAgent | 生成代码示例和编程练习 |
| VideoAgent | 生成交互式 HTML5 教学动画 |
| ReviewAgent | 审核生成内容的质量和准确性 |
| ProfileAgent | 对话式构建学生画像（6 维度） |
| TutorAgent | 基于 RAG 的智能辅导答疑 |

---

## 技术栈

### 前端
- **Vue 3** + Vite（组合式 API）
- **Element Plus**（UI 组件库）
- **Pinia**（状态管理）
- **ECharts**（数据可视化）
- **Markmap**（思维导图渲染）
- **Vue Flow**（DAG 流程图）

### 后端
- **FastAPI**（异步 Web 框架）
- **PyMySQL** + DBUtils（MySQL 连接池）
- **FAISS**（向量相似度检索）
- **LangChain**（LLM 应用框架）
- **Sentence-Transformers**（文本嵌入）

### AI 模型
- 通义千问 / DeepSeek / 豆包 / 星火大模型（多模型可选）
- Ollama 本地模型支持
- text2vec-base-chinese（中文文本向量化）

---

## 快速开始

### 环境要求

- Python 3.10 - 3.12
- Node.js 18+
- MySQL 8.0+
- Redis（可选，有则用，无则降级本地缓存）
- Ollama（可选，用于本地模型推理）

### 安装步骤

**1. 克隆仓库**

```bash
git clone https://github.com/your-username/huixuexi.git
cd huixuexi
```

**2. 安装后端依赖**

```bash
# 创建虚拟环境（推荐）
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt
```

**3. 配置环境变量**

```bash
# 复制示例配置文件
cp .env.example .env

# 编辑 .env，填入你的 MySQL 密码和 API Key
# MYSQL_PASSWORD=你的密码
# QWEN_API_KEY=你的千问API密钥
# DEEPSEEK_API_KEY=你的DeepSeek密钥（可选）
```

**4. 初始化数据库**

```bash
python migrate_db.py
```

**5. 安装前端依赖**

```bash
cd frontend
npm install
```

**6. 下载嵌入模型（用于 RAG 向量检索）**

从 HuggingFace 下载以下模型，放到项目 `models/` 目录：

- `shibing624/text2vec-base-chinese`
- `sentence-transformers/all-MiniLM-L6-v2`

### 启动服务

**一键启动（Windows）**

```bash
start.bat
```

**手动启动**

```bash
# 终端1：启动 Ollama（可选）
ollama serve

# 终端2：启动后端
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# 终端3：启动前端
cd frontend
npm run dev
```

启动后访问：
- 前端页面：http://localhost:3000
- 后端 API 文档：http://localhost:8000/docs

---

## 项目结构

```
huixuexi/
├── backend/                 # 后端（FastAPI）
│   ├── agents/              # 9 个智能体实现
│   ├── api/                 # API 路由层
│   ├── config/              # 配置管理
│   ├── core/                # 核心模块（模型调用、RAG、安全等）
│   ├── db/                  # 数据库层（MySQL/FAISS/Redis）
│   └── main.py              # 应用入口
├── frontend/                # 前端（Vue 3）
│   ├── src/
│   │   ├── pages/           # 页面组件（9 个页面）
│   │   ├── components/      # 通用组件
│   │   ├── stores/          # Pinia 状态管理
│   │   ├── api/             # API 请求封装
│   │   └── router/          # 路由配置
│   └── vite.config.js
├── knowledge_base/          # 35 门课程知识文档
├── tests/                   # 测试用例
├── scripts/                 # 工具脚本
├── .env.example             # 环境变量模板
├── requirements.txt         # Python 依赖
└── start.bat                # 一键启动脚本
```

---

## 功能页面

| 页面 | 功能描述 |
|------|---------|
| 学习仪表盘 | 学习概览、画像摘要、连续打卡、快捷入口 |
| 智能辅导 | RAG 增强对话、文件上传、多轮会话管理 |
| 资源中心 | 5 种资源生成、协作模式、资源收藏 |
| 学习路径 | 路径生成、节点流转、DAG 可视化 |
| 学习报告 | 六维度评估、历史趋势分析 |
| 学习画像 | 对话式画像构建、6 维度编辑 |
| 知识库 | 文件管理、向量化、RAG 检索测试 |
| 系统设置 | 多模型配置、API Key 管理 |

---

## 知识库覆盖课程（35 门）

数据结构、算法设计、操作系统、计算机网络、数据库、Python、Java、C 语言、人工智能、机器学习、深度学习、NLP、计算机视觉、软件工程、编译原理、计算机组成、网络安全、区块链、物联网、云计算、大数据、数据挖掘、Web 前端、移动开发、人机交互、信息安全、计算机图形学、多媒体技术、离散数学、电子商务、项目管理等。

---

## License

MIT License
