# NovelAgent Backend

智能小说创作助手后端服务

## 技术栈

- FastAPI
- SQLAlchemy (Async)
- SQLite
- ChromaDB
- LangChain
- OpenAI API

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置

创建 `.env` 文件：

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
```

## 运行

```bash
python main.py
```

API 文档：http://localhost:8000/docs
