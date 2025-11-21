#!/usr/bin/env python3
"""测试 nested_spans_example 并生成多个追踪数据。"""

import time
import sys
from opentelemetry_pycollector.config.telemetry import setup_telemetry, shutdown_telemetry
from opentelemetry_pycollector.examples.nested_spans import nested_spans_example


def test_nested_spans_multiple_runs(service_name: str = "nested-spans-demo", runs: int = 3):
    """多次运行 nested_spans_example 生成多个追踪。"""
    print(f"正在设置 OpenTelemetry，服务名称: {service_name}")
    print("=" * 60)
    
    # 设置 telemetry
    setup_telemetry(
        service_name=service_name,
        enable_console_export=False
    )
    
    print(f"✓ Service name: {service_name}")
    print(f"✓ Jaeger collector endpoint: http://localhost:4317")
    print(f"✓ Protocol: OTLP gRPC")
    print(f"✓ 将运行 {runs} 次测试\n")
    
    try:
        for i in range(1, runs + 1):
            print(f"\n{'='*60}")
            print(f"运行第 {i}/{runs} 次测试")
            print(f"{'='*60}")
            
            result = nested_spans_example()
            
            # 显示结果摘要
            if "search_results" in result:
                print(f"\n✓ 搜索到 {len(result['search_results'])} 个产品")
            if "order_result" in result and "error" not in result["order_result"]:
                print(f"✓ 订单 ID: {result['order_result'].get('order_id', 'N/A')}")
            
            # 在多次运行之间稍作延迟，确保 spans 有时间被导出
            if i < runs:
                print("\n等待 1 秒后继续下一次测试...")
                time.sleep(1)
        
        print(f"\n{'='*60}")
        print("所有测试完成！")
        print(f"\n请在 Jaeger UI (http://localhost:16686) 中搜索服务: {service_name}")
        print("您应该能看到以下操作的追踪：")
        print("  - search-products (产品搜索)")
        print("  - process-order (订单处理)")
        print("  - 以及它们的嵌套子操作")
        
    finally:
        # 确保在程序结束前刷新所有 spans
        print("\n正在刷新 spans...")
        shutdown_telemetry()
        print("完成！")


if __name__ == "__main__":
    service_name = sys.argv[1] if len(sys.argv) > 1 else "nested-spans-demo"
    runs = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    test_nested_spans_multiple_runs(service_name, runs)

