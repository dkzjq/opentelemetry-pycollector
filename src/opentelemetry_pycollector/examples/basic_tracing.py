"""示例一：使用 tracer.start_as_current_span() 进行基础采集。"""

import time
import random
from typing import Dict, Any

from opentelemetry import trace

# 支持相对导入（作为模块运行）和绝对导入（直接运行）
try:
    from ..config.telemetry import get_tracer
except ImportError:
    from opentelemetry_pycollector.config.telemetry import get_tracer


def simulate_database_operation(operation_name: str, delay: float = 0.1) -> Dict[str, Any]:
    """模拟数据库操作，用于演示 span 采集。"""
    time.sleep(delay)
    
    # 模拟随机成功/失败
    if random.random() < 0.1:
        raise Exception("Database connection timeout")
    
    return {
        "operation": operation_name,
        "rows_affected": random.randint(1, 100),
        "execution_time_ms": delay * 1000,
    }


def process_user_request(user_id: int) -> Dict[str, Any]:
    """处理用户请求，演示 tracer.start_as_current_span 的使用。"""
    tracer = get_tracer("basic-tracing")
    
    # 使用 tracer.start_as_current_span 创建 span
    with tracer.start_as_current_span("process-user-request") as span:
        span.set_attribute("user_id", user_id)
        span.set_attribute("request_type", "api_call")
        
        # 模拟验证用户
        with tracer.start_as_current_span("validate-user") as validation_span:
            validation_span.set_attribute("validation_type", "jwt_token")
            time.sleep(0.05)
            is_valid = True
            validation_span.set_attribute("is_valid", is_valid)
        
        if not is_valid:
            span.set_status(trace.Status(trace.StatusCode.ERROR, "Invalid user"))
            return {"error": "Invalid user"}
        
        # 模拟数据库查询
        with tracer.start_as_current_span("fetch-user-data") as db_span:
            db_span.set_attribute("query_type", "user_profile")
            try:
                user_data = simulate_database_operation("SELECT * FROM users WHERE id = %s")
                db_span.set_attribute("rows_returned", 1)
                db_span.set_attribute("cache_hit", False)
            except Exception as e:
                db_span.record_exception(e)
                db_span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
                return {"error": "Database error"}
        
        # 模拟业务逻辑处理
        with tracer.start_as_current_span("process-business-logic") as logic_span:
            logic_span.set_attribute("business_rule", "user_eligibility_check")
            time.sleep(0.08)
            eligibility_score = random.uniform(0.7, 1.0)
            logic_span.set_attribute("eligibility_score", eligibility_score)
        
        result = {
            "user_id": user_id,
            "status": "processed",
            "eligibility_score": eligibility_score,
            "data": user_data,
        }
        
        span.set_attribute("processing_status", "success")
        return result


def basic_tracing_example():
    """运行基础 tracing 示例。"""
    print("运行示例一：基础 tracing 示例")
    print("=" * 50)
    
    results = []
    for user_id in range(1, 6):
        try:
            result = process_user_request(user_id)
            results.append(result)
            # 处理成功和错误两种情况
            if "error" in result:
                print(f"✗ 处理用户 {user_id} 失败: {result['error']}")
            else:
                print(f"✓ 处理用户 {user_id}: {result.get('status', 'unknown')}")
        except Exception as e:
            print(f"✗ 处理用户 {user_id} 失败: {e}")
    
    print(f"\n成功处理 {len([r for r in results if 'error' not in r])} 个用户请求")
    return results


if __name__ == "__main__":
    # 独立运行此示例
    # 支持相对导入（作为模块运行）和绝对导入（直接运行）
    try:
        from ..config.telemetry import setup_telemetry, shutdown_telemetry
    except ImportError:
        from opentelemetry_pycollector.config.telemetry import setup_telemetry, shutdown_telemetry
    
    setup_telemetry("basic-tracing-demo", enable_console_export=False)
    try:
        basic_tracing_example()
    finally:
        # 确保在程序结束前刷新所有 spans
        shutdown_telemetry()
