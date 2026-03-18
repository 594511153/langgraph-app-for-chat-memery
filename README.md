# 连续对话 Web 工程

这是一个可直接运行的完整工程，支持：

- 连续对话
- 新建会话
- 切换历史会话
- 重命名会话
- 删除会话
- 接入 OpenAI 兼容模型接口
- 未配置模型时自动进入演示回复模式

## 目录结构

```text
full_chat_webapp/
├── backend/
│   ├── app/
│   │   ├── config.py
│   │   ├── llm.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── store.py
│   └── data/
├── frontend/
│   └── index.html
├── requirements.txt
└── README.md
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 启动

在工程根目录执行：

```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

浏览器打开：

```text
http://127.0.0.1:8000/
```

## 接入内网 OpenAI 兼容模型

设置环境变量后重启服务：

### Linux / macOS

```bash
export OPENAI_BASE_URL=http://127.0.0.1:8000/v1
export OPENAI_API_KEY=EMPTY
export OPENAI_MODEL=Qwen2.5-14B-Instruct
```

### Windows PowerShell

```powershell
$env:OPENAI_BASE_URL="http://127.0.0.1:8000/v1"
$env:OPENAI_API_KEY="EMPTY"
$env:OPENAI_MODEL="Qwen2.5-14B-Instruct"
```

注意：

- `OPENAI_BASE_URL` 这里填的是“兼容 OpenAI 的根路径”，代码会自动拼接 `/chat/completions`
- 如果你的服务本身已经包含 `/v1`，就保留 `/v1`
- 如果没有配置这些环境变量，系统会使用演示回复

## 数据持久化

会话会保存在：

```text
backend/data/store.json
```

重启后仍可保留历史会话。

## 你后续可以怎么扩展

这个工程现在已经能直接跑。下一步你可以把：

```python
backend/app/llm.py
```

里的 `generate_reply()` 替换成：

- LangGraph
- DeepAgents
- 你自己的 Skill / Tool / RAG 调用链

这样前端就不用改，直接继续复用。
