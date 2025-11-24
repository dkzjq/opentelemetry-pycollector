"""示例四：在函数中直接设置 span 的 attribute 参数。"""

import time
import random
from typing import Dict, Any

from opentelemetry import trace


def process_order_with_attributes(order_id: str, user_id: int, total_amount: float) -> Dict[str, Any]:
    """
    处理订单，演示如何在函数中直接设置 span 的 attribute。
    
    Args:
        order_id: 订单ID
        user_id: 用户ID
        total_amount: 订单总金额
        
    Returns:
        订单处理结果
    """
    tracer = trace.get_tracer(__name__)
    
    with tracer.start_as_current_span("process-order-with-attributes") as span:
        # 直接在 span 上设置 attribute
        span.set_attribute("order.id", order_id)
        span.set_attribute("user.id", user_id)
        span.set_attribute("order.total_amount", total_amount)
        span.set_attribute("order.currency", "CNY")
        
        # 模拟订单验证
        time.sleep(0.05)
        is_valid = True
        span.set_attribute("order.is_valid", is_valid)
        
        if not is_valid:
            span.set_status(trace.Status(trace.StatusCode.ERROR, "Invalid order"))
            return {"error": "Invalid order"}
        
        # 模拟库存检查
        time.sleep(0.03)
        items_in_stock = random.randint(1, 10)
        span.set_attribute("inventory.items_available", items_in_stock)
        span.set_attribute("inventory.check_status", "success")
        
        # 模拟支付处理
        time.sleep(0.08)
        payment_method = random.choice(["credit_card", "alipay", "wechat_pay"])
        payment_status = "success"
        span.set_attribute("payment.method", payment_method)
        span.set_attribute("payment.status", payment_status)
        span.set_attribute("payment.transaction_id", f"TXN-{random.randint(10000, 99999)}")
        
        # 模拟订单确认
        time.sleep(0.02)
        span.set_attribute("order.status", "confirmed")
        span.set_attribute("order.confirmed_at", time.time())
        
        result = {
            "order_id": order_id,
            "user_id": user_id,
            "status": "confirmed",
            "total_amount": total_amount,
            "payment_method": payment_method,
        }
        
        # 设置成功状态
        span.set_status(trace.Status(trace.StatusCode.OK))
        
        return result


def analyze_user_behavior(user_id: int, session_id: str) -> Dict[str, Any]:
    """
    分析用户行为，演示动态设置 attribute。
    
    Args:
        user_id: 用户ID
        session_id: 会话ID
        
    Returns:
        分析结果
    """
    tracer = trace.get_tracer(__name__)
    
    with tracer.start_as_current_span("analyze-user-behavior") as span:
        # 设置初始 attribute
        span.set_attribute("user.id", user_id)
        span.set_attribute("session.id", session_id)
        span.set_attribute("analysis.start_time", time.time())
        
        # 模拟收集用户行为数据
        time.sleep(0.05)
        page_views = random.randint(5, 50)
        clicks = random.randint(10, 200)
        span.set_attribute("behavior.page_views", page_views)
        span.set_attribute("behavior.clicks", clicks)
        
        # 模拟分析处理
        time.sleep(0.08)
        engagement_score = random.uniform(0.5, 1.0)
        span.set_attribute("analysis.engagement_score", engagement_score)
        span.set_attribute("analysis.category", "high" if engagement_score > 0.7 else "medium")
        
        # 模拟生成推荐
        time.sleep(0.03)
        recommended_items = random.randint(3, 10)
        span.set_attribute("recommendation.items_count", recommended_items)
        span.set_attribute("recommendation.algorithm", "collaborative_filtering")
        
        result = {
            "user_id": user_id,
            "engagement_score": engagement_score,
            "recommended_items": recommended_items,
        }
        
        # 设置最终 attribute
        span.set_attribute("analysis.end_time", time.time())
        span.set_attribute("analysis.status", "completed")
        span.set_status(trace.Status(trace.StatusCode.OK))
        
        return result


def run_span_attributes_example() -> None:
    """运行示例四：在函数中设置 span attribute 演示。"""
    print("\n=== 示例四：在函数中直接设置 span 的 attribute ===")
    
    # 演示订单处理
    print("\n1. 处理订单（设置多个 attribute）")
    order_result = process_order_with_attributes(
        order_id="ORD-12345",
        user_id=1001,
        total_amount=1299.99
    )
    print(f"   订单状态: {order_result['status']}, 支付方式: {order_result['payment_method']}")
    
    # 演示用户行为分析
    print("\n2. 分析用户行为（动态设置 attribute）")
    analysis_result = analyze_user_behavior(
        user_id=1001,
        session_id="SESSION-ABC123"
    )
    print(f"   参与度分数: {analysis_result['engagement_score']:.2f}, "
          f"推荐商品数: {analysis_result['recommended_items']}")
    
    print("\n示例四完成！")
    print("\n提示：在 Jaeger UI 中查看这些 span，可以看到所有设置的 attribute")


if __name__ == "__main__":
    # 支持相对导入（作为模块运行）和绝对导入（直接运行）
    try:
        from ..config.telemetry import setup_telemetry, shutdown_telemetry
    except ImportError:
        from opentelemetry_pycollector.config.telemetry import setup_telemetry, shutdown_telemetry
    
    setup_telemetry("span-attributes-example", enable_console_export=False)
    try:
        run_span_attributes_example()
    finally:
        # 确保在程序结束前刷新所有 spans
        shutdown_telemetry()

