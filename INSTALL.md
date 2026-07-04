# 多模态AI互动式教学智能体 - 安装指南

## 重要说明

**Python 3.14 预览版不兼容本项目！**

原因是：
- pydantic v2 需要Rust编译，但Python 3.14尚未完全支持
- FastAPI、LangChain、ChromaDB等现代库都要求pydantic v2

## 推荐环境

- **Python 3.11.x** 或 **Python 3.12.x**（推荐）
- Windows 11

## 安装步骤

### 方案一：使用Python 3.11/3.12（推荐）

1. 下载并安装Python 3.11或3.12：
   - 访问 https://www.python.org/downloads/
   - 下载Python 3.11.x或3.12.x Windows安装包
   - 安装时勾选"Add Python to PATH"

2. 创建虚拟环境（可选但推荐）：
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. 运行启动脚本：
   ```bash
   start.bat
   ```

### 方案二：使用Conda环境

如果您使用Anaconda/Miniconda：

```bash
# 创建Python 3.11环境
conda create -n teaching_agent python=3.11
conda activate teaching_agent

# 安装依赖
pip install -r requirements.txt

# 启动后端
cd backend
python main.py
```

### 方案三：使用pyenv-win管理多Python版本

```bash
# 安装pyenv-win
pip install pyenv-win --target %USERPROFILE%\.pyenv

# 安装Python 3.11
pyenv install 3.11.0

# 设置项目Python版本
cd d:\codePython\interactive_teaching_agent
pyenv local 3.11.0

# 运行项目
start.bat
```

## 手动安装步骤

如果自动脚本失败，请手动执行：

```bash
# 1. 安装Python依赖
pip install --upgrade pip
pip install pydantic>=2.0.0
pip install fastapi uvicorn python-multipart pymysql redis
pip install langchain langchain-community langchain-chroma chromadb
pip install sentence-transformers python-pptx python-docx requests

# 2. 安装前端依赖
cd frontend
npm install
cd ..

# 3. 启动后端
cd backend
python main.py

# 4. 启动前端（新终端）
cd frontend
npm run dev
```

## 访问地址

- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs
- 前端页面: http://localhost:3000

## 环境配置

### 千问API
```bash
set QWEN_API_KEY=your_api_key
```

### Ollama本地模型
```bash
ollama serve
ollama run qwen3:4b
```

### MySQL
确保MySQL 8.0运行在 localhost:3306
- 用户名: root
- 密码: 081204
- 数据库: interactive_teaching_agent（自动创建）

### Redis（可选）
如果Redis未启动，系统会自动使用本地缓存。
