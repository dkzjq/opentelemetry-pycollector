"""Jaeger exporter instrumentation examples and utilities.

This module provides comprehensive examples of configuring and using
Jaeger exporter with OpenTelemetry for distributed tracing.
"""

import os
import threading
import random
from typing import Any, Callable, Optional, Dict, Tuple, Union
from functools import wraps

from opentelemetry import trace
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.trace import Status, StatusCode, SpanContext, TraceFlags, use_span
from opentelemetry.trace.span import TraceState, NonRecordingSpan

# 全局字典：存储 trace_id 到根 span context 的映射
# 使用线程锁确保线程安全
_trace_contexts: Dict[str, SpanContext] = {}
_trace_contexts_lock = threading.Lock()


def _normalize_trace_id(trace_id: Union[str, int]) -> Tuple[str, int]:
    """
    规范化 trace_id 字符串为 32 字符的 16 进制字符串，并转换为整数。
    
    Args:
        trace_id: trace_id 字符串或整数
        
    Returns:
        tuple: (规范化后的 trace_id 字符串, trace_id 整数)
        
    Raises:
        ValueError: 如果 trace_id 格式无效
        TypeError: 如果 trace_id 类型不支持
    """
    if isinstance(trace_id, str):
        # 确保 trace_id 是有效的16进制字符串
        if len(trace_id) > 32:
            trace_id_str = trace_id[:32]  # 截断到32个字符
        elif len(trace_id) < 32:
            trace_id_str = trace_id.zfill(32)  # 左侧补0到32个字符
        else:
            trace_id_str = trace_id
        trace_id_int = int(trace_id_str, 16)
    else:
        trace_id_int = int(trace_id)
        trace_id_str = format(trace_id_int, '032x')  # 转换为32字符16进制字符串
    
    return trace_id_str, trace_id_int


def _get_or_create_root_span_context(
    trace_id_str: str,
    trace_id_int: int,
    tracer: trace.Tracer,
) -> SpanContext:
    """
    获取或创建共享的根 span context。
    
    Args:
        trace_id_str: 规范化后的 trace_id 字符串
        trace_id_int: trace_id 整数
        tracer: Tracer 实例
        
    Returns:
        根 span 的 SpanContext
    """
    with _trace_contexts_lock:
        if trace_id_str not in _trace_contexts:
            # 第一次使用这个 trace_id，创建一个真正的 recording 根 span
            root_span_id = random.getrandbits(64)
            
            root_span_context = SpanContext(
                trace_id=trace_id_int,
                span_id=root_span_id,
                is_remote=False,
                trace_flags=TraceFlags(0x01),  # SAMPLED
                trace_state=TraceState(),
            )
            
            # 创建并记录根 span
            root_span_name = f"root-span-{trace_id_str[:8]}"
            temp_parent = NonRecordingSpan(root_span_context)
            temp_ctx = trace.set_span_in_context(temp_parent)
            root_span = tracer.start_span(root_span_name, context=temp_ctx)
            root_span.set_attribute("trace.shared_trace_id", trace_id_str)
            root_span.set_attribute("trace.is_root_span", True)
            
            # 验证根 span 的 trace_id
            root_actual_trace_id = format(root_span.get_span_context().trace_id, '032x')
            if root_actual_trace_id != trace_id_str:
                print(f"Warning: Root span Trace ID mismatch. Expected: {trace_id_str}, Got: {root_actual_trace_id}")
            
            # 获取根 span 实际的 span_id，创建新的 context
            root_actual_span_id = root_span.get_span_context().span_id
            root_span.end()  # 立即结束根 span，确保它被记录
            
            actual_root_span_context = SpanContext(
                trace_id=trace_id_int,
                span_id=root_actual_span_id,
                is_remote=False,
                trace_flags=TraceFlags(0x01),
                trace_state=TraceState(),
            )
            
            # 存储根 span context
            _trace_contexts[trace_id_str] = actual_root_span_context
            return actual_root_span_context
        else:
            # 返回已存在的根 span context
            return _trace_contexts[trace_id_str]


def _create_child_span_with_trace_id(
    name: str,
    trace_id_str: str,
    trace_id_int: int,
    tracer: trace.Tracer,
    root_span_context: SpanContext,
) -> trace.Span:
    """
    创建子 span，使用指定的 trace_id。
    
    Args:
        name: span 名称
        trace_id_str: trace_id 字符串
        trace_id_int: trace_id 整数
        tracer: Tracer 实例
        root_span_context: 根 span 的 context
        
    Returns:
        创建的 span
    """
    parent_span = NonRecordingSpan(root_span_context)
    parent_ctx = trace.set_span_in_context(parent_span)
    span = tracer.start_span(name, context=parent_ctx)
    
    # 验证 trace_id 是否正确设置
    actual_trace_id = format(span.get_span_context().trace_id, '032x')
    if actual_trace_id != trace_id_str:
        print(f"Warning: Trace ID mismatch. Expected: {trace_id_str}, Got: {actual_trace_id}")
    
    # 设置 trace_id 属性
    span.set_attribute("trace.shared_trace_id", trace_id_str)
    return span


class JaegerInstrumentation:
    """Jaeger exporter instrumentation configuration and utilities.
    
    This class provides methods to configure and set up Jaeger exporter
    for OpenTelemetry tracing with various options and best practices.
    """
    
    def __init__(
        self,
        service_name: str = "opentelemetry-service",
        jaeger_agent_host: Optional[str] = None,
        jaeger_agent_port: Optional[int] = None,
        enable_console_export: bool = False,
    ):
        """
        Initialize Jaeger instrumentation configuration.
        
        Args:
            service_name: Name of the service for tracing
            jaeger_agent_host: Jaeger agent hostname (defaults to localhost)
            jaeger_agent_port: Jaeger agent port (defaults to 6831 for Thrift UDP)
            enable_console_export: Whether to also export spans to console for debugging
        """
        self.service_name = service_name
        self.jaeger_agent_host = jaeger_agent_host or os.getenv(
            "JAEGER_AGENT_HOST", "localhost"
        )
        self.jaeger_agent_port = jaeger_agent_port or int(
            os.getenv("JAEGER_AGENT_PORT", "6831")
        )
        self.enable_console_export = enable_console_export
        self._tracer_provider: Optional[TracerProvider] = None
    
    def setup(self) -> trace.Tracer:
        """
        Set up OpenTelemetry with Jaeger exporter.
        
        This method configures the tracer provider with Jaeger exporter
        and returns a tracer instance ready for use.
        
        Returns:
            Configured tracer instance
        """
        # Create resource with service name and additional attributes
        resource = Resource.create({
            SERVICE_NAME: self.service_name,
            "service.version": os.getenv("SERVICE_VERSION", "1.0.0"),
            "deployment.environment": os.getenv("ENVIRONMENT", "development"),
        })
        
        # Configure tracer provider
        self._tracer_provider = TracerProvider(resource=resource)
        trace.set_tracer_provider(self._tracer_provider)
        
        # Create Jaeger exporter using Thrift protocol
        jaeger_exporter = JaegerExporter(
            agent_host_name=self.jaeger_agent_host,
            agent_port=self.jaeger_agent_port,
        )
        
        # Add batch span processor for efficient span export
        span_processor = BatchSpanProcessor(jaeger_exporter)
        self._tracer_provider.add_span_processor(span_processor)
        
        # Optionally add console exporter for debugging
        if self.enable_console_export:
            console_exporter = ConsoleSpanExporter()
            console_processor = BatchSpanProcessor(console_exporter)
            self._tracer_provider.add_span_processor(console_processor)
        
        return trace.get_tracer(self.service_name)
    
    def get_tracer(self, name: Optional[str] = None) -> trace.Tracer:
        """
        Get a tracer instance.
        
        Args:
            name: Optional tracer name (defaults to service name)
            
        Returns:
            Tracer instance
        """
        tracer_name = name or self.service_name
        return trace.get_tracer(tracer_name)
    
    def shutdown(self) -> None:
        """
        Shutdown the tracer provider and flush all pending spans.
        
        This should be called when the application is shutting down
        to ensure all spans are exported.
        """
        if self._tracer_provider:
            self._tracer_provider.shutdown()
    
    @classmethod
    def from_environment(cls) -> "JaegerInstrumentation":
        """
        Create JaegerInstrumentation instance from environment variables.
        
        Environment variables:
            - JAEGER_SERVICE_NAME: Service name for tracing
            - JAEGER_AGENT_HOST: Jaeger agent hostname
            - JAEGER_AGENT_PORT: Jaeger agent port
            - JAEGER_CONSOLE_EXPORT: Enable console export (true/false)
        
        Returns:
            Configured JaegerInstrumentation instance
        """
        return cls(
            service_name=os.getenv("JAEGER_SERVICE_NAME", "opentelemetry-service"),
            jaeger_agent_host=os.getenv("JAEGER_AGENT_HOST"),
            jaeger_agent_port=(
                int(os.getenv("JAEGER_AGENT_PORT"))
                if os.getenv("JAEGER_AGENT_PORT")
                else None
            ),
            enable_console_export=os.getenv("JAEGER_CONSOLE_EXPORT", "false").lower()
            == "true",
        )
    
    def __enter__(self):
        """Context manager entry."""
        self.setup()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.shutdown()


def create_jaeger_instrumentation(
    service_name: str = "opentelemetry-service",
    jaeger_agent_host: Optional[str] = None,
    jaeger_agent_port: Optional[int] = None,
    enable_console_export: bool = False,
) -> JaegerInstrumentation:
    """
    Factory function to create a JaegerInstrumentation instance.
    
    Args:
        service_name: Name of the service for tracing
        jaeger_agent_host: Jaeger agent hostname
        jaeger_agent_port: Jaeger agent port
        enable_console_export: Whether to also export spans to console
        
    Returns:
        JaegerInstrumentation instance
    """
    return JaegerInstrumentation(
        service_name=service_name,
        jaeger_agent_host=jaeger_agent_host,
        jaeger_agent_port=jaeger_agent_port,
        enable_console_export=enable_console_export,
    )


def _execute_function(
    span: trace.Span,
    func: Callable,
    args: tuple,
    kwargs: dict,
    add_attributes: bool,
    record_exception: bool,
) -> Any:
    """
    执行函数并记录追踪信息。
    
    Args:
        span: OpenTelemetry span 实例
        func: 要执行的函数
        args: 函数的位置参数
        kwargs: 函数的关键字参数
        add_attributes: 是否添加函数元数据作为属性
        record_exception: 是否记录异常
        
    Returns:
        函数的返回值
    """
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


def instrument_function(
    span_name: Optional[str] = None,
    record_exception: bool = True,
    add_attributes: bool = True,
    tracer_name: Optional[str] = None,
    trace_id: Optional[str] = None,
) -> Callable:
    """
    装饰器：为函数添加 OpenTelemetry 追踪功能.
    
    Args:
        span_name: 自定义 span 名称，默认为函数名
        record_exception: 是否记录异常
        add_attributes: 是否添加函数参数作为属性
        tracer_name: Tracer 名称，如果提供则使用指定的 tracer，否则使用 __name__
        trace_id: Trace ID（16 进制字符串，128位），如果提供则所有使用该 trace_id 的函数都在同一个 trace 下
    
    Returns:
        装饰后的函数
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            # 根据 tracer_name 参数决定使用哪个 tracer
            tracer = trace.get_tracer(tracer_name if tracer_name else func.__module__)
            name = span_name or func.__name__
            
            # 如果提供了 trace_id，需要设置 trace context
            if trace_id:
                try:
                    # 规范化 trace_id
                    trace_id_str, trace_id_int = _normalize_trace_id(trace_id)
                    
                    # 获取或创建根 span context
                    root_span_context = _get_or_create_root_span_context(
                        trace_id_str, trace_id_int, tracer
                    )
                    
                    # 创建子 span
                    span = _create_child_span_with_trace_id(
                        name, trace_id_str, trace_id_int, tracer, root_span_context
                    )
                    
                    with use_span(span, end_on_exit=True):
                        return _execute_function(
                            span, func, args, kwargs, add_attributes, record_exception
                        )
                except (ValueError, TypeError) as e:
                    # 如果 trace_id 格式错误，回退到默认行为
                    print(f"Warning: Invalid trace_id format '{trace_id}': {e}. Using default behavior.")
                    with tracer.start_as_current_span(name) as span:
                        return _execute_function(
                            span, func, args, kwargs, add_attributes, record_exception
                        )
            else:
                # 默认行为：不使用特定的 trace_id
                with tracer.start_as_current_span(name) as span:
                    return _execute_function(
                        span, func, args, kwargs, add_attributes, record_exception
                    )
        
        return wrapper
    return decorator

