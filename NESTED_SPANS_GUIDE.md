# Nested Spans 示例说明

## 概述

`nested_spans_example` 演示了如何在 OpenTelemetry 中创建多层级的 span 结构，模拟一个电商服务的复杂业务流程。

## 服务名称

- **服务名称**: `nested-spans-demo`
- **Jaeger UI**: http://localhost:16686/search?service=nested-spans-demo

## 追踪结构

### 1. search-products (产品搜索)

这是一个多层级的产品搜索操作，包含以下嵌套 spans：

```
search-products (父 span)
├── parse-query (解析查询)
├── database-search (数据库搜索)
│   ├── search-index (索引搜索)
│   └── filter-and-sort (过滤和排序)
└── update-cache (更新缓存)
```

**Span 属性**:
- `query`: 搜索关键词
- `category`: 产品类别（可选）
- `total_results`: 返回结果数量

### 2. process-order (订单处理)

这是一个更复杂的订单处理流程，包含多层嵌套：

```
process-order (父 span)
├── validate-order (订单验证)
│   ├── check-inventory (库存检查)
│   │   └── check-single-item (单个商品检查) [循环]
│   └── validate-user (用户验证)
├── process-payment (支付处理)
│   └── payment-gateway-call (支付网关调用)
│       └── payment-attempt-{N} (支付尝试) [最多3次重试]
└── confirm-order (订单确认)
    └── send-notifications (发送通知)
```

**Span 属性**:
- `user_id`: 用户ID
- `item_count`: 订单商品数量
- `order_id`: 订单ID（确认后）
- `payment_status`: 支付状态
- `status`: 订单状态

## 运行测试

### 基本运行

```bash
uv run python src/opentelemetry_pycollector/examples/nested_spans.py
```

### 多次运行生成更多数据

```bash
uv run python test_nested_spans.py nested-spans-demo 5
```

这将运行 5 次测试，生成更多的追踪数据供分析。

## 在 Jaeger UI 中查看

1. 访问 Jaeger UI: http://localhost:16686
2. 在服务下拉菜单中选择: `nested-spans-demo`
3. 点击 "Find Traces" 查看追踪列表

### 预期的追踪特征

- **search-products**: 持续时间约 100-200ms，包含多个嵌套操作
- **process-order**: 持续时间约 300-800ms（取决于支付重试次数），包含更深的嵌套层级

### 关键路径分析

在 Jaeger UI 中，黑色标记的 spans 表示关键路径（critical path），这些是影响整体响应时间的关键操作。

## 示例输出

运行示例时，控制台会显示：

```
运行示例二：多层级 span 示例
==================================================
1. 产品搜索
   找到 X 个产品
2. 订单处理
   ✓ 订单状态: confirmed, ID: ORD-XXXXX
```

## 故障排查

如果看不到追踪数据：

1. **检查服务名称**: 确保在 Jaeger UI 中搜索 `nested-spans-demo`
2. **检查时间范围**: 确保选择了正确的时间范围（最近几分钟）
3. **验证 Jaeger 运行**: 确保 Jaeger collector 在 4317 端口运行
4. **启用控制台导出**: 修改代码启用 `enable_console_export=True` 查看 spans

## 技术细节

- **协议**: OTLP gRPC
- **端口**: 4317
- **Exporter**: OTLPSpanExporter
- **Span Processor**: BatchSpanProcessor（批处理，提高性能）

