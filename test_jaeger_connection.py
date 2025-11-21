#!/usr/bin/env python3
"""测试 Jaeger 连接和配置的脚本。"""

import time
import sys
from opentelemetry_pycollector.config.telemetry import setup_telemetry, shutdown_telemetry
from opentelemetry import trace


def test_jaeger_connection(service_name: str = "test-service"):
    """测试 Jaeger 连接并发送测试 span。"""
    print(f"正在设置 OpenTelemetry，服务名称: {service_name}")
    print("=" * 60)
    
    # 设置 telemetry，启用控制台导出以便调试
    tracer = setup_telemetry(
        service_name=service_name,
        enable_console_export=True  # 启用控制台输出以便调试
    )
    
    print(f"✓ Tracer 创建成功: {tracer}")
    print(f"✓ Service name: {service_name}")
    print(f"✓ Jaeger collector endpoint: http://localhost:4317")
    print(f"✓ Protocol: OTLP gRPC")
    print()
    
    # 创建测试 span
    print("创建测试 span...")
    with tracer.start_as_current_span("test-operation") as span:
        span.set_attribute("test.attribute", "test_value")
        span.set_attribute("test.number", 42)
        span.set_attribute("test.boolean", True)
        
        # 嵌套 span
        with tracer.start_as_current_span("test-nested-operation") as nested_span:
            nested_span.set_attribute("nested.attribute", "nested_value")
            time.sleep(0.1)
            print("  ✓ 嵌套 span 创建成功")
        
        time.sleep(0.1)
        print("  ✓ 主 span 创建成功")
    
    print("\n等待 spans 被导出...")
    time.sleep(1)  # 给 BatchSpanProcessor 一些时间来处理
    
    # 显式刷新
    print("正在刷新 spans...")
    shutdown_telemetry()
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print(f"\n请在 Jaeger UI (http://localhost:16686) 中搜索服务: {service_name}")
    print("如果看不到数据，请检查：")
    print("1. Jaeger collector 是否在 localhost:4317 上运行（OTLP gRPC）")
    print("2. 确保 Jaeger 已启用 OTLP collector：")
    print("   docker run -d --name jaeger \\")
    print("     -e COLLECTOR_OTLP_ENABLED=true \\")
    print("     -p 16686:16686 -p 4317:4317 \\")
    print("     jaegertracing/all-in-one:latest")
    print("3. 服务名称是否正确匹配")


if __name__ == "__main__":
    service_name = sys.argv[1] if len(sys.argv) > 1 else "test-service"
    test_jaeger_connection(service_name)

