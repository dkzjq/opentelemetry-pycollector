"""示例三：使用 Instrument 代理函数进行采集."""

import time
from typing import Any, Callable
from functools import wraps

from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode


def instrument_function(
    span_name: str = None,
    record_exception: bool = True,
    add_attributes: bool = True,
) -> Callable:
    """
    装饰器：为函数添加 OpenTelemetry 追踪功能.
    
    Args:
        span_name: 自定义 span 名称，默认为函数名
        record_exception: 是否记录异常
        add_attributes: 是否添加函数参数作为属性
    
    Returns:
        装饰后的函数
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            tracer = trace.get_tracer(__name__)
            name = span_name or func.__name__
            
            with tracer.start_as_current_span(name) as span:
                # 添加函数元数据作为属性
                if add_attributes:
                    span.set_attribute("function.name", func.__name__)
                    span.set_attribute("function.module", func.__module__)
                    span.set_attribute("function.args_count", len(args))
                    span.set_attribute("function.kwargs_count", len(kwargs))
                
                try:
                    # 执行函数
                    result = func(*args, **kwargs)
                    
                    # 记录成功状态
                    span.set_status(Status(StatusCode.OK))
                    
                    # 添加返回值信息
                    if result is not None:
                        span.set_attribute("function.return_type", type(result).__name__)
                    
                    return result
                    
                except Exception as e:
                    # 记录异常
                    if record_exception:
                        span.record_exception(e)
                        span.set_status(
                            Status(
                                StatusCode.ERROR,
                                f"Function {func.__name__} failed: {str(e)}"
                            )
                        )
                    raise
        
        return wrapper
    return decorator


# 示例函数，使用装饰器进行追踪
@instrument_function(span_name="calculate_fibonacci")
def fibonacci(n: int) -> int:
    """计算斐波那契数列 - 用于演示装饰器追踪."""
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


@instrument_function(add_attributes=True)
def simulate_work(duration: float = 1.0) -> str:
    """模拟工作负载 - 用于演示装饰器追踪."""
    time.sleep(duration)
    return f"Work completed in {duration} seconds"


@instrument_function(record_exception=True)
def simulate_error() -> None:
    """模拟错误 - 用于演示异常追踪."""
    raise ValueError("This is a simulated error for tracing demonstration")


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
    
    print("示例三完成！")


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
