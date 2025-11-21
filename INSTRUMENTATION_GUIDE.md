# Instrumentation 示例说明

## 概述

`instrumentation_example` 演示了如何使用装饰器模式为函数自动添加 OpenTelemetry 追踪功能。这是一个非常实用的模式，可以轻松地为现有代码添加分布式追踪能力。

## 服务名称

- **服务名称**: `instrumentation-example`
- **Jaeger UI**: http://localhost:16686/search?service=instrumentation-example

## 核心功能

### 装饰器：`@instrument_function`

这个装饰器可以自动为任何函数添加 OpenTelemetry 追踪功能，包括：

- **自动创建 span**：为每个函数调用创建一个 span
- **记录函数元数据**：函数名、模块名、参数数量等
- **异常追踪**：自动记录异常和错误状态
- **返回值信息**：记录返回值的类型

### 装饰器参数

```python
@instrument_function(
    span_name: str = None,        # 自定义 span 名称（默认使用函数名）
    record_exception: bool = True, # 是否记录异常
    add_attributes: bool = True    # 是否添加函数元数据作为属性
)
```

## 示例函数

### 1. fibonacci (斐波那契计算)

```python
@instrument_function(span_name="calculate_fibonacci")
def fibonacci(n: int) -> int:
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)
```

**特点**：
- 递归函数，会产生嵌套的 spans
- 每次递归调用都会创建一个新的 span
- 演示了递归调用的追踪结构

**追踪结构**：
```
calculate_fibonacci (n=5)
├── calculate_fibonacci (n=4)
│   ├── calculate_fibonacci (n=3)
│   │   ├── calculate_fibonacci (n=2)
│   │   │   ├── calculate_fibonacci (n=1)
│   │   │   └── calculate_fibonacci (n=0)
│   │   └── calculate_fibonacci (n=1)
│   └── calculate_fibonacci (n=2)
│       ├── calculate_fibonacci (n=1)
│       └── calculate_fibonacci (n=0)
└── calculate_fibonacci (n=3)
    └── ...
```

**Span 属性**：
- `function.name`: fibonacci
- `function.module`: opentelemetry_pycollector.examples.instrumentation_example
- `function.args_count`: 1
- `function.kwargs_count`: 0
- `function.return_type`: int

### 2. simulate_work (模拟工作负载)

```python
@instrument_function(add_attributes=True)
def simulate_work(duration: float = 1.0) -> str:
    time.sleep(duration)
    return f"Work completed in {duration} seconds"
```

**特点**：
- 模拟异步或长时间运行的任务
- 演示了如何追踪耗时操作
- 包含函数参数信息

**Span 属性**：
- `function.name`: simulate_work
- `function.module`: opentelemetry_pycollector.examples.instrumentation_example
- `function.args_count`: 0
- `function.kwargs_count`: 1
- `function.return_type`: str

### 3. simulate_error (模拟错误)

```python
@instrument_function(record_exception=True)
def simulate_error() -> None:
    raise ValueError("This is a simulated error for tracing demonstration")
```

**特点**：
- 演示异常追踪
- 自动记录异常信息和错误状态
- 在 Jaeger UI 中会显示为错误状态

**Span 状态**：
- `status.code`: ERROR
- `status.message`: Function simulate_error failed: ...
- 包含异常堆栈信息

## 运行测试

### 基本运行

```bash
uv run python src/opentelemetry_pycollector/examples/instrumentation_example.py
```

### 多次运行生成更多数据

```bash
uv run python test_instrumentation_example.py instrumentation-example 5
```

这将运行 5 次测试，生成更多的追踪数据供分析。

## 在 Jaeger UI 中查看

1. 访问 Jaeger UI: http://localhost:16686
2. 在服务下拉菜单中选择: `instrumentation-example`
3. 点击 "Find Traces" 查看追踪列表

### 预期的追踪特征

- **calculate_fibonacci**: 包含多层嵌套的递归调用 spans
- **simulate_work**: 持续时间约 500ms（取决于 duration 参数）
- **simulate_error**: 显示错误状态和异常信息

### 关键观察点

1. **递归追踪**：查看 `fibonacci` 的追踪，可以看到完整的递归调用树
2. **错误追踪**：查看 `simulate_error` 的追踪，可以看到错误状态和异常详情
3. **函数元数据**：每个 span 都包含函数的元数据信息

## 使用场景

这个装饰器模式适用于：

1. **现有代码改造**：为现有函数快速添加追踪功能
2. **API 端点追踪**：为 API 处理函数添加追踪
3. **业务逻辑追踪**：为关键业务函数添加追踪
4. **性能分析**：识别慢函数和性能瓶颈
5. **错误追踪**：自动记录函数执行中的异常

## 扩展建议

### 添加自定义属性

```python
@instrument_function(span_name="custom_operation")
def my_function(user_id: int, action: str):
    tracer = trace.get_tracer(__name__)
    span = trace.get_current_span()
    
    # 添加自定义属性
    span.set_attribute("user.id", user_id)
    span.set_attribute("action.type", action)
    
    # 执行业务逻辑
    ...
```

### 添加事件

```python
@instrument_function()
def process_data(data: list):
    span = trace.get_current_span()
    
    # 添加事件
    span.add_event("开始处理数据", {"count": len(data)})
    
    # 处理数据
    result = process(data)
    
    span.add_event("数据处理完成", {"result_count": len(result)})
    return result
```

## 技术细节

- **协议**: OTLP gRPC
- **端口**: 4317
- **Exporter**: OTLPSpanExporter
- **Span Processor**: BatchSpanProcessor（批处理，提高性能）
- **装饰器模式**: 使用 Python `functools.wraps` 保持函数元数据

## 故障排查

如果看不到追踪数据：

1. **检查服务名称**: 确保在 Jaeger UI 中搜索 `instrumentation-example`
2. **检查时间范围**: 确保选择了正确的时间范围（最近几分钟）
3. **验证 Jaeger 运行**: 确保 Jaeger collector 在 4317 端口运行
4. **启用控制台导出**: 修改代码启用 `enable_console_export=True` 查看 spans
5. **检查递归深度**: `fibonacci` 函数会产生很多嵌套 spans，确保 Jaeger UI 能正确显示

## 最佳实践

1. **合理命名**: 使用有意义的 `span_name` 参数
2. **控制追踪范围**: 不要为所有函数都添加追踪，只追踪关键路径
3. **添加上下文信息**: 在函数内部添加自定义属性，提供更多上下文
4. **处理异常**: 确保异常被正确记录和传播
5. **性能考虑**: 装饰器会带来少量性能开销，在高频函数上要谨慎使用

