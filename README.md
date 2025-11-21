# OpenTelemetry Python Collector Examples

一个全面的OpenTelemetry Python采集器示例项目，展示了如何在Python应用中使用OpenTelemetry进行分布式追踪和监控。

## 项目特色

- 🚀 **完整的OpenTelemetry集成**：包含API、SDK和多种导出器
- 📊 **多种instrumentation示例**：数据库、HTTP、Redis、日志等
- 🔍 **Jaeger集成**：支持将追踪数据发送到Jaeger
- 🛠️ **易于扩展**：模块化设计，便于添加新的instrumentation
- 📈 **生产就绪**：包含最佳实践和错误处理

## 快速开始

### 环境要求

- Python 3.12+
- Jaeger (推荐使用Docker运行)

### 安装

```bash
# 克隆项目
git clone <repository-url>
cd opentelemetry-pycollector

# 使用uv安装依赖
uv sync

# 或者使用pip
pip install -e .
```

### 运行Jaeger

```bash
# 使用Docker运行Jaeger (推荐)
docker run -d --name jaeger \
  -e COLLECTOR_OTLP_ENABLED=true \
  -p 16686:16686 \    # Jaeger UI
  -p 4317:4317 \      # OTLP gRPC (默认端口)
  -p 4318:4318 \      # OTLP HTTP
  jaegertracing/all-in-one:latest
```

**重要提示**：
- 本项目使用 **OTLP gRPC 协议**，默认端口为 **4317**
- 确保 Jaeger 启用了 OTLP collector (`COLLECTOR_OTLP_ENABLED=true`)

### 运行示例

```bash
# 运行基本追踪示例
uv run python -m opentelemetry_pycollector.examples.basic_tracing

# 运行嵌套span示例
uv run python -m opentelemetry_pycollector.examples.nested_spans

# 运行instrumentation示例
uv run python -m opentelemetry_pycollector.examples.instrumentation_example
```

## 项目结构

```
opentelemetry_pycollector/
├── src/opentelemetry_pycollector/
│   ├── config/              # 配置管理
│   ├── examples/            # 使用示例
│   ├── instrumentation/     # 各种instrumentation实现
│   └── __init__.py
├── tests/                   # 测试文件
├── pyproject.toml          # 项目配置
└── README.md               # 项目文档
```

## 支持的Instrumentations

### 数据库
- **SQLite**: 使用 `opentelemetry-instrumentation-sqlite3`
- **PostgreSQL**: 使用 `opentelemetry-instrumentation-psycopg2`

### HTTP客户端
- **requests**: 使用 `opentelemetry-instrumentation-requests`
- **urllib**: 使用 `opentelemetry-instrumentation-urllib`

### 缓存
- **Redis**: 使用 `opentelemetry-instrumentation-redis`

### 日志
- **Python logging**: 集成追踪上下文到日志中

## 环境变量

| 变量名 | 默认值 | 描述 |
|--------|--------|------|
| `OTEL_EXPORTER_OTLP_ENDPOINT` | http://localhost:4317 | OTLP exporter endpoint (完整 URL) |
| `JAEGER_URL` | localhost | Jaeger collector 地址（如果未设置 OTEL_EXPORTER_OTLP_ENDPOINT） |
| `OTEL_EXPORTER_OTLP_TRACES_PORT` 或 `JAEGER_PORT` | 4317 | Jaeger collector 端口 (OTLP gRPC) |
| `OTEL_SERVICE_NAME` | opentelemetry-pycollector | 服务名称 |
| `OTEL_CONSOLE_EXPORT` | false | 是否启用控制台导出（用于调试） |

## Jaeger 故障排查

### 在 Jaeger UI 中找不到服务数据

如果执行代码后在 Jaeger UI (http://localhost:16686) 中找不到对应的服务日志，请检查以下几点：

1. **检查 Jaeger 是否运行**
   ```bash
   docker ps | grep jaeger
   # 或
   curl http://localhost:16686/api/services
   ```

2. **检查端口配置**
   - 确保 Jaeger collector 监听在 **4317** 端口（OTLP gRPC）
   - 检查防火墙是否允许 TCP 连接
   ```bash
   # 检查端口是否开放
   netstat -an | grep 4317
   # 或
   lsof -i :4317
   ```

3. **使用测试脚本验证连接**
   ```bash
   # 使用测试脚本发送测试数据
   uv run python test_jaeger_connection.py <your-service-name>
   
   # 例如：
   uv run python test_jaeger_connection.py spirits-agentchat
   ```

4. **启用控制台导出进行调试**
   ```python
   from opentelemetry_pycollector.config.telemetry import setup_telemetry
   
   # 启用控制台导出，查看 spans 是否被正确创建
   tracer = setup_telemetry("your-service-name", enable_console_export=True)
   ```

5. **检查服务名称匹配**
   - 确保代码中使用的服务名称与 Jaeger UI 中搜索的名称完全一致
   - 服务名称区分大小写

6. **确保 spans 被刷新**
   - 程序结束前会自动调用 `shutdown_telemetry()` 刷新所有 spans
   - 如果程序异常退出，spans 可能未被导出

7. **检查时间范围**
   - 在 Jaeger UI 中确保选择了正确的时间范围
   - 数据可能有几秒钟的延迟才会显示

### 常见问题

**Q: 为什么使用端口 4317？**
- 本项目使用 OTLP gRPC 协议，默认端口为 4317
- 这是 OpenTelemetry 的标准协议，更现代且功能更强大
- 端口 6831 是 Jaeger Thrift UDP 协议使用的端口（已弃用）

**Q: 如何确认数据是否发送到 Jaeger？**
- 启用控制台导出：`setup_telemetry(..., enable_console_export=True)`
- 查看 Jaeger agent 日志：`docker logs jaeger`
- 使用测试脚本：`python test_jaeger_connection.py <service-name>`

## 开发

### 运行测试

```bash
uv run pytest
```

### 代码格式化

```bash
uv run black src/
uv run isort src/
```

### 类型检查

```bash
uv run mypy src/
```

## 贡献

欢迎提交Issue和Pull Request！

## 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件
