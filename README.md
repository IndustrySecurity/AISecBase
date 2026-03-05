# AISecBase
AI Security Baseline Platform

## 如何启动 MCP server

仓库已新增一个最小可运行的 OT MCP Server（Python 实现），目录为：

- `src/ot_mcp_server/main.py`：服务主入口
- `src/ot_mcp_server/mcp/`：协议层（tools/resources 注册器、错误映射）
- `src/ot_mcp_server/config.py`：环境变量配置加载

### 1) 配置环境变量

```bash
export OT_TI_API_BASE_URL="https://api.example.com/ot-ti"
export OT_TI_API_KEY="your-api-key"
export REQUEST_TIMEOUT_MS="5000"
```

### 2) 启动服务（stdio）

```bash
PYTHONPATH=src python -m ot_mcp_server.main
```

### 3) 最小运行示例

以 JSON-RPC 行协议发送请求（每行一条 JSON）：

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n' \
| PYTHONPATH=src python -m ot_mcp_server.main
```

调用示例工具：

```bash
printf '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"health_check","arguments":{}}}\n' \
| PYTHONPATH=src python -m ot_mcp_server.main
```

> 每次请求都会生成 `trace_id` 并输出结构化日志到 stderr，便于排障与观测。
