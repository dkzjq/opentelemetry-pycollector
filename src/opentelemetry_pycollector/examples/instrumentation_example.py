"""示例三：使用 Instrument 代理函数进行采集."""

import time
import secrets
from typing import Optional

# 从 instrumentation 模块导入公共方法
# 支持相对导入（作为模块运行）和绝对导入（直接运行）
try:
    from ..instrumentation.jaeger_instrumentation import instrument_function
except ImportError:
    from opentelemetry_pycollector.instrumentation.jaeger_instrumentation import instrument_function

# 导入 OpenTelemetry trace 模块以获取当前 span
try:
    from opentelemetry import trace
except ImportError:
    trace = None

# 示例函数，使用装饰器进行追踪
# 注意：可以直接使用 instrument_function，这里使用 jaeger_instrument 作为示例
@instrument_function(span_name="calculate_fibonacci")
def fibonacci(n: int) -> int:
    """计算斐波那契数列 - 用于演示装饰器追踪."""
    # 获取当前 span 并添加 attribute
    if trace:
        span = trace.get_current_span()
        if span and span.is_recording():
            # 添加输入参数作为 attribute
            span.set_attribute("fibonacci.input", n)
            span.set_attribute("fibonacci.is_base_case", n <= 1)
    
    if n <= 1:
        result = n
    else:
        result = fibonacci(n - 1) + fibonacci(n - 2)
    
    # 添加计算结果作为 attribute
    if trace:
        span = trace.get_current_span()
        if span and span.is_recording():
            span.set_attribute("fibonacci.result", result)
    
    return result


@instrument_function(add_attributes=True)
def simulate_work(duration: float = 1.0) -> str:
    """模拟工作负载 - 用于演示装饰器追踪."""
    time.sleep(duration)
    return f"Work completed in {duration} seconds"


@instrument_function(record_exception=True)
def simulate_error() -> None:
    """模拟错误 - 用于演示异常追踪."""
    raise ValueError("This is a simulated error for tracing demonstration")


# 示例：使用 tracer_name 参数
@instrument_function(tracer_name="custom-tracer", span_name="custom_operation")
def custom_operation(value: int) -> int:
    """使用自定义 tracer 的示例函数."""
    return value * 2


# 示例：使用 trace_id 参数，确保多个函数在同一个 trace 下
# 注意：trace_id 应该是 32 个字符的 16 进制字符串（128位）
# 生成一个随机的 trace_id（32个字符的16进制字符串）
SHARED_TRACE_ID = secrets.token_hex(16)  # 生成 32 个字符的随机 trace_id

@instrument_function(trace_id=SHARED_TRACE_ID, span_name="shared_trace_operation_a")
def shared_trace_operation_a(x: int) -> int:
    """在共享 trace 下的操作 A."""
    return x + 10


@instrument_function(trace_id=SHARED_TRACE_ID, span_name="shared_trace_operation_b")
def shared_trace_operation_b(x: int) -> int:
    """在共享 trace 下的操作 B."""
    return x * 2


@instrument_function(trace_id=SHARED_TRACE_ID, tracer_name="shared-tracer", span_name="shared_trace_operation_c")
def shared_trace_operation_c(x: int) -> int:
    """在共享 trace 下的操作 C，同时使用自定义 tracer."""
    return x - 5


def run_instrumentation_example() -> None:
    """运行示例三：装饰器追踪演示."""
    print("\n=== 示例三：使用 Instrument 代理函数进行采集 ===")
    
    # 追踪斐波那契计算
    result = fibonacci(5)
    print(f"斐波那契(5) = {result}")
    
    # 追踪工作负载
    message = simulate_work(0.5)
    print(message)
    
    # 追踪异常
    try:
        simulate_error()
    except ValueError as e:
        print(f"捕获到预期异常: {e}")
    
    print("\n--- 使用 tracer_name 参数 ---")
    # 使用自定义 tracer
    custom_result = custom_operation(42)
    print(f"custom_operation(42) = {custom_result}")
    
    print("\n--- 使用 trace_id 参数（共享 trace） ---")
    # 这些函数都会在同一个 trace 下执行
    result_a = shared_trace_operation_a(10)
    result_b = shared_trace_operation_b(20)
    result_c = shared_trace_operation_c(30)
    print(f"shared_trace_operation_a(10) = {result_a}")
    print(f"shared_trace_operation_b(20) = {result_b}")
    print(f"shared_trace_operation_c(30) = {result_c}")
    print(f"共享 trace_id: {SHARED_TRACE_ID}")
    print("提示：在 Jaeger UI 中查看，这些操作应该在同一个 trace 下")
    
    print("\n示例三完成！")


if __name__ == "__main__":
    # 支持相对导入（作为模块运行）和绝对导入（直接运行）
    try:
        from ..config.telemetry import setup_telemetry, shutdown_telemetry
    except ImportError:
        from opentelemetry_pycollector.config.telemetry import setup_telemetry, shutdown_telemetry
    
    setup_telemetry("instrumentation-example", enable_console_export=False)
    try:
        run_instrumentation_example()
    finally:
        # 确保在程序结束前刷新所有 spans
        shutdown_telemetry()
