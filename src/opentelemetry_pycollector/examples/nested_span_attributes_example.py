"""示例五：在函数中创建子 span，并在子 span 中记录 attribute。"""

import time
import random
from typing import Dict, Any, List

from opentelemetry import trace


def process_payment_with_subspans(order_id: str, amount: float, payment_method: str) -> Dict[str, Any]:
    """
    处理支付，演示如何在函数中创建子 span 并设置 attribute。
    
    Args:
        order_id: 订单ID
        amount: 支付金额
        payment_method: 支付方式
        
    Returns:
        支付处理结果
    """
    tracer = trace.get_tracer(__name__)
    
    with tracer.start_as_current_span("process-payment") as parent_span:
        # 在父 span 上设置 attribute
        parent_span.set_attribute("order.id", order_id)
        parent_span.set_attribute("payment.amount", amount)
        parent_span.set_attribute("payment.method", payment_method)
        
        # 子 span 1: 验证支付信息
        with tracer.start_as_current_span("validate-payment-info") as validate_span:
            validate_span.set_attribute("validation.type", "payment_info")
            validate_span.set_attribute("validation.card_last4", "1234")
            validate_span.set_attribute("validation.card_type", "visa")
            time.sleep(0.03)
            is_valid = True
            validate_span.set_attribute("validation.is_valid", is_valid)
            validate_span.set_status(trace.Status(trace.StatusCode.OK))
        
        if not is_valid:
            parent_span.set_status(trace.Status(trace.StatusCode.ERROR, "Payment validation failed"))
            return {"error": "Payment validation failed"}
        
        # 子 span 2: 调用支付网关
        with tracer.start_as_current_span("call-payment-gateway") as gateway_span:
            gateway_span.set_attribute("gateway.name", "stripe")
            gateway_span.set_attribute("gateway.endpoint", "https://api.stripe.com/v1/charges")
            gateway_span.set_attribute("gateway.timeout", 30)
            
            # 模拟支付网关调用
            time.sleep(0.1)
            transaction_id = f"TXN-{random.randint(10000, 99999)}"
            gateway_span.set_attribute("gateway.transaction_id", transaction_id)
            gateway_span.set_attribute("gateway.response_code", "200")
            gateway_span.set_attribute("gateway.response_time_ms", 100)
            gateway_span.set_status(trace.Status(trace.StatusCode.OK))
        
        # 子 span 3: 更新订单状态
        with tracer.start_as_current_span("update-order-status") as update_span:
            update_span.set_attribute("order.status", "paid")
            update_span.set_attribute("order.paid_at", time.time())
            update_span.set_attribute("order.transaction_id", transaction_id)
            time.sleep(0.02)
            update_span.set_attribute("update.success", True)
            update_span.set_status(trace.Status(trace.StatusCode.OK))
        
        # 在父 span 上设置最终结果
        parent_span.set_attribute("payment.status", "success")
        parent_span.set_attribute("payment.transaction_id", transaction_id)
        parent_span.set_status(trace.Status(trace.StatusCode.OK))
        
        return {
            "order_id": order_id,
            "status": "paid",
            "transaction_id": transaction_id,
            "amount": amount,
        }


def search_products_with_subspans(query: str, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    搜索产品，演示复杂的子 span 结构。
    
    Args:
        query: 搜索关键词
        filters: 过滤条件
        
    Returns:
        搜索结果列表
    """
    tracer = trace.get_tracer(__name__)
    
    with tracer.start_as_current_span("search-products") as parent_span:
        parent_span.set_attribute("search.query", query)
        parent_span.set_attribute("search.filters_count", len(filters))
        
        # 子 span 1: 解析查询
        with tracer.start_as_current_span("parse-query") as parse_span:
            parse_span.set_attribute("query.original", query)
            terms = query.split()
            parse_span.set_attribute("query.terms_count", len(terms))
            parse_span.set_attribute("query.terms", ",".join(terms))
            time.sleep(0.02)
            parse_span.set_status(trace.Status(trace.StatusCode.OK))
        
        # 子 span 2: 数据库查询
        with tracer.start_as_current_span("database-query") as db_span:
            db_span.set_attribute("db.table", "products")
            db_span.set_attribute("db.query_type", "SELECT")
            
            # 嵌套子 span: 索引搜索
            with tracer.start_as_current_span("index-search") as index_span:
                index_span.set_attribute("index.type", "full_text")
                index_span.set_attribute("index.field", "name,description")
                time.sleep(0.05)
                raw_count = random.randint(50, 200)
                index_span.set_attribute("index.matches", raw_count)
                index_span.set_status(trace.Status(trace.StatusCode.OK))
            
            # 嵌套子 span: 应用过滤
            with tracer.start_as_current_span("apply-filters") as filter_span:
                filter_span.set_attribute("filters.category", filters.get("category", "all"))
                filter_span.set_attribute("filters.price_min", filters.get("price_min", 0))
                filter_span.set_attribute("filters.price_max", filters.get("price_max", 10000))
                time.sleep(0.03)
                filtered_count = random.randint(10, 50)
                filter_span.set_attribute("filters.matches", filtered_count)
                filter_span.set_status(trace.Status(trace.StatusCode.OK))
            
            db_span.set_attribute("db.rows_returned", filtered_count)
            db_span.set_status(trace.Status(trace.StatusCode.OK))
        
        # 子 span 3: 排序和分页
        with tracer.start_as_current_span("sort-and-paginate") as sort_span:
            sort_span.set_attribute("sort.field", "relevance")
            sort_span.set_attribute("sort.order", "desc")
            sort_span.set_attribute("pagination.page", 1)
            sort_span.set_attribute("pagination.page_size", 20)
            time.sleep(0.02)
            final_count = min(20, filtered_count)
            sort_span.set_attribute("pagination.results_count", final_count)
            sort_span.set_status(trace.Status(trace.StatusCode.OK))
        
        # 生成模拟结果
        results = [
            {
                "id": i,
                "name": f"Product {i}",
                "price": random.uniform(10, 1000),
                "score": random.uniform(0.7, 1.0)
            }
            for i in range(final_count)
        ]
        
        parent_span.set_attribute("search.results_count", len(results))
        parent_span.set_status(trace.Status(trace.StatusCode.OK))
        
        return results


def run_nested_span_attributes_example() -> None:
    """运行示例五：在子 span 中设置 attribute 演示。"""
    print("\n=== 示例五：在函数中创建子 span，并在子 span 中记录 attribute ===")
    
    # 演示支付处理（包含多个子 span）
    print("\n1. 处理支付（包含多个子 span）")
    payment_result = process_payment_with_subspans(
        order_id="ORD-67890",
        amount=899.99,
        payment_method="credit_card"
    )
    print(f"   支付状态: {payment_result['status']}, "
          f"交易ID: {payment_result['transaction_id']}")
    
    # 演示产品搜索（包含嵌套的子 span）
    print("\n2. 搜索产品（包含嵌套的子 span）")
    search_results = search_products_with_subspans(
        query="laptop computer",
        filters={"category": "electronics", "price_min": 100, "price_max": 2000}
    )
    print(f"   找到 {len(search_results)} 个产品")
    if search_results:
        print(f"   第一个产品: {search_results[0]['name']}, "
              f"价格: ¥{search_results[0]['price']:.2f}")
    
    print("\n示例五完成！")
    print("\n提示：在 Jaeger UI 中查看这些追踪，可以看到：")
    print("  - 父 span 和子 span 的层级关系")
    print("  - 每个 span 都有自己独立的 attribute")
    print("  - 子 span 可以进一步嵌套，形成多层结构")


if __name__ == "__main__":
    # 支持相对导入（作为模块运行）和绝对导入（直接运行）
    try:
        from ..config.telemetry import setup_telemetry, shutdown_telemetry
    except ImportError:
        from opentelemetry_pycollector.config.telemetry import setup_telemetry, shutdown_telemetry
    
    setup_telemetry("nested-span-attributes-example", enable_console_export=False)
    try:
        run_nested_span_attributes_example()
    finally:
        # 确保在程序结束前刷新所有 spans
        shutdown_telemetry()

