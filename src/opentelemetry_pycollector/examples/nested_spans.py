"""示例二：使用 with span 多层级采集。"""

import time
import random
from typing import Dict, Any, List
from contextlib import contextmanager

from opentelemetry import trace

# 支持相对导入（作为模块运行）和绝对导入（直接运行）
try:
    from ..config.telemetry import get_tracer
except ImportError:
    from opentelemetry_pycollector.config.telemetry import get_tracer


class ECommerceService:
    """电商服务类，演示多层级的 span 结构。"""
    
    def __init__(self):
        self.tracer = get_tracer("ecommerce-service")
    
    @contextmanager
    def create_parent_span(self, span_name: str, **attributes):
        """创建父 span 的 context manager。"""
        with self.tracer.start_as_current_span(span_name) as span:
            for key, value in attributes.items():
                span.set_attribute(key, value)
            yield span
    
    def search_products(self, query: str, category: str = None) -> List[Dict[str, Any]]:
        """产品搜索功能，演示多层 span。"""
        with self.create_parent_span("search-products", query=query, category=category) as span:
            
            # 第一层：解析查询
            with self.tracer.start_as_current_span("parse-query") as query_span:
                search_terms = query.split()
                query_span.set_attribute("term_count", len(search_terms))
                time.sleep(0.02)
            
            # 第二层：数据库搜索
            with self.tracer.start_as_current_span("database-search") as db_span:
                db_span.set_attribute("table", "products")
                db_span.set_attribute("estimated_rows", 10000)
                
                # 数据库子操作：索引搜索
                with self.tracer.start_as_current_span("search-index") as index_span:
                    index_span.set_attribute("index_type", "full_text")
                    time.sleep(0.05)
                    raw_results = [
                        {"id": i, "name": f"Product {i}", "score": random.uniform(0.8, 1.0)}
                        for i in range(random.randint(3, 10))
                    ]
                
                # 数据库子操作：过滤和排序
                with self.tracer.start_as_current_span("filter-and-sort") as filter_span:
                    filter_span.set_attribute("filters_applied", 2)
                    filter_span.set_attribute("sort_by", "relevance")
                    
                    if category:
                        raw_results = [r for r in raw_results if category in r["name"].lower()]
                    
                    sorted_results = sorted(raw_results, key=lambda x: x["score"], reverse=True)
                    time.sleep(0.03)
                    
                    filter_span.set_attribute("results_count", len(sorted_results))
            
            # 第三层：缓存结果
            with self.tracer.start_as_current_span("update-cache") as cache_span:
                cache_span.set_attribute("cache_type", "redis")
                cache_span.set_attribute("ttl", 3600)
                time.sleep(0.01)
            
            span.set_attribute("total_results", len(sorted_results))
            return sorted_results
    
    def process_order(self, user_id: int, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """处理订单，演示更复杂的层级结构。"""
        with self.create_parent_span("process-order", user_id=user_id, item_count=len(items)) as span:
            
            # 订单验证层
            with self.tracer.start_as_current_span("validate-order") as validation_span:
                validation_span.set_attribute("validation_type", "business_rules")
                
                # 库存检查
                with self.tracer.start_as_current_span("check-inventory") as inv_span:
                    inv_span.set_attribute("items_to_check", len(items))
                    
                    inventory_results = []
                    for item in items:
                        with self.tracer.start_as_current_span("check-single-item") as item_span:
                            item_span.set_attribute("product_id", item["product_id"])
                            item_span.set_attribute("quantity_requested", item["quantity"])
                            
                            # 模拟库存检查延迟
                            delay = random.uniform(0.01, 0.05)
                            time.sleep(delay)
                            
                            available = random.choice([True, True, True, False])
                            inventory_results.append({
                                "product_id": item["product_id"],
                                "available": available,
                                "delay_ms": delay * 1000
                            })
                            
                            item_span.set_attribute("available", available)
                
                # 用户验证
                with self.tracer.start_as_current_span("validate-user") as user_span:
                    user_span.set_attribute("user_id", user_id)
                    time.sleep(0.03)
                    is_valid = True
                    user_span.set_attribute("user_status", "active" if is_valid else "inactive")
            
            # 支付处理层
            with self.tracer.start_as_current_span("process-payment") as payment_span:
                payment_span.set_attribute("payment_method", "credit_card")
                payment_span.set_attribute("total_amount", sum(item["price"] * item["quantity"] for item in items))
                
                # 支付网关通信
                with self.tracer.start_as_current_span("payment-gateway-call") as gateway_span:
                    gateway_span.set_attribute("gateway", "stripe")
                    
                    # 重试逻辑
                    for attempt in range(3):
                        with self.tracer.start_as_current_span(f"payment-attempt-{attempt + 1}") as attempt_span:
                            attempt_span.set_attribute("attempt", attempt + 1)
                            
                            # 模拟支付延迟
                            delay = random.uniform(0.1, 0.3)
                            time.sleep(delay)
                            
                            success = random.random() > 0.3 or attempt == 2
                            attempt_span.set_attribute("success", success)
                            attempt_span.set_attribute("duration_ms", delay * 1000)
                            
                            if success:
                                payment_span.set_attribute("payment_status", "success")
                                break
                    else:
                        payment_span.set_status(trace.Status(trace.StatusCode.ERROR, "Payment failed after 3 attempts"))
                        return {"error": "Payment processing failed"}
            
            # 订单确认层
            with self.tracer.start_as_current_span("confirm-order") as confirm_span:
                order_id = f"ORD-{random.randint(10000, 99999)}"
                confirm_span.set_attribute("order_id", order_id)
                
                # 发送通知
                with self.tracer.start_as_current_span("send-notifications") as notify_span:
                    notify_span.set_attribute("notification_types", ["email", "push"])
                    time.sleep(0.05)
                
                confirm_span.set_attribute("status", "confirmed")
            
            return {
                "order_id": order_id,
                "user_id": user_id,
                "status": "confirmed",
                "items": items,
            }


def nested_spans_example():
    """运行多层级 span 示例。"""
    print("运行示例二：多层级 span 示例")
    print("=" * 50)
    
    service = ECommerceService()
    
    # 演示产品搜索
    print("1. 产品搜索")
    results = service.search_products("laptop computer", category="electronics")
    print(f"   找到 {len(results)} 个产品")
    
    # 演示订单处理
    print("2. 订单处理")
    order_items = [
        {"product_id": 101, "quantity": 2, "price": 899.99},
        {"product_id": 102, "quantity": 1, "price": 1299.99},
    ]
    order_result = service.process_order(user_id=12345, items=order_items)
    
    # 处理成功和错误两种情况
    if "error" in order_result:
        print(f"   ✗ 订单处理失败: {order_result['error']}")
    else:
        print(f"   ✓ 订单状态: {order_result.get('status', 'unknown')}, ID: {order_result.get('order_id', 'N/A')}")
    
    return {
        "search_results": results,
        "order_result": order_result,
    }


if __name__ == "__main__":
    # 独立运行此示例
    # 支持相对导入（作为模块运行）和绝对导入（直接运行）
    try:
        from ..config.telemetry import setup_telemetry, shutdown_telemetry
    except ImportError:
        from opentelemetry_pycollector.config.telemetry import setup_telemetry, shutdown_telemetry
    
    setup_telemetry("nested-spans-demo", enable_console_export=False)
    try:
        nested_spans_example()
    finally:
        # 确保在程序结束前刷新所有 spans
        shutdown_telemetry()
