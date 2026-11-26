# DateTime Toolkit · MCP Server

一个基于 [MCP (Model Context Protocol)](https://modelcontextprotocol.io/) 的日期时间工具集，为 AI Agent 提供 6 个可调用工具。

- **Server 名称**：`datetime-toolkit`
- **版本**：`0.1.0`
- **传输协议**：`streamable_http`（MCP 2024-11-05+，端点 `http://127.0.0.1:8000/mcp`）
- **依赖**：`mcp >= 1.24.0`（Python 3.10+）

---

## 🧰 工具一览

| # | 工具名 | 描述 | 关键参数 |
|---|---|---|---|
| 1 | `get_today` | 获取今天日期 | `fmt` 格式串 |
| 2 | `get_current_time` | 获取当前日期+时间 | `include_date` 是否带日期 |
| 3 | `days_between` | 计算两日期相差天数 | `date1`, `date2` |
| 4 | `add_days` | 在某日期上加减 N 天 | `base_date`, `days`（负数往前） |
| 5 | `get_weekday` | 查询某天是星期几 | `date_str`（可选，默认今天）、`language` |
| 6 | `is_leap_year` | 判断某年份是否闰年 | `year` |

所有日期默认格式 `YYYY-MM-DD`，可通过 `date_fmt` / `output_fmt` 参数覆盖。

---

## 🚀 快速启动

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动 Server

```bash
python server.py
```

启动成功后你会看到：

```
========================================================
  DateTime Toolkit MCP Server  (6 tools)
  streamable_http on http://127.0.0.1:8000/mcp
========================================================
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

根路径 `/` 返回 404 是正常的——MCP 协议端点是 `POST /mcp`。

### 3. 用 Client 连接（Python + langchain-mcp-adapters）

```python
import asyncio
import os
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({
    "datetime-toolkit": {
        "transport": "streamable_http",
        "url": "http://127.0.0.1:8000/mcp",
    },
})

async def main():
    tools = await client.get_tools()
    model = init_chat_model(
        "qwen-plus",
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        model_provider="openai",
    )
    agent = create_agent(model, tools)
    result = await agent.ainvoke({"messages": [
        ("user", "2028年2月有多少天？那天是星期几？")
    ]})
    print(result["messages"][-1].content)

asyncio.run(main())
```

### 4. 用标准 MCP Client 测试（curl）

```bash
# initialize 握手
curl -X POST http://127.0.0.1:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"curl","version":"1"}}}'

# 列出可用工具
curl -X POST http://127.0.0.1:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'

# 调用工具
curl -X POST http://127.0.0.1:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"add_days","arguments":{"base_date":"2026-01-15","days":30}}}'
```

---

## 📁 文件结构

```
mcp/
├── server.py           # MCP Server 本体（6 个工具）
├── requirements.txt    # Python 依赖
├── chatmcp.yaml        # ChatMCP / Claude Desktop 配置
├── README.md           # 本文件
├── mcp_client.py       # 之前的 client 示例（连接旧版 date-tool）
├── time.py             # 早期调试脚本
└── mcp_server_*.py     # 三种传输协议的独立示例（历史文件）
```

---

## 🧩 接入其他 MCP 客户端

### Claude Desktop

在 `~/.claude/settings.json` 里添加：

```json
{
  "mcpServers": {
    "datetime-toolkit": {
      "type": "streamable_http",
      "url": "http://127.0.0.1:8000/mcp"
    }
  }
}
```

### ChatMCP

见 [chatmcp.yaml](./chatmcp.yaml)。

---

## 🛠️ 扩展：怎么加新工具？

直接在 `server.py` 里加一个带 `@mcp.tool()` 装饰器的函数：

```python
@mcp.tool()
def my_new_tool(arg1: str, arg2: int = 0) -> str:
    """
    一句话描述，模型会读这个来决定什么时候调用。

    Args:
        arg1: 参数说明。
        arg2: 默认值参数说明。

    Returns:
        返回值说明。
    """
    ...  # 你的逻辑
    return result
```

FastMCP 会自动把函数签名、docstring 翻译成 MCP 的 JSON Schema，Agent 侧无需任何额外配置。

---

## 📜 License

MIT
