"""OpenTelemetry configuration and initialization."""

import os
import atexit
from typing import Optional

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.instrumentation.requests import RequestsInstrumentor

# 全局 tracer provider 引用，用于 shutdown
_global_provider: Optional[TracerProvider] = None


def setup_telemetry(
    service_name: str = "opentelemetry-pycollector",
    jaeger_url: Optional[str] = None,
    jaeger_port: Optional[int] = None,
    enable_console_export: bool = False,
) -> trace.Tracer:
    """
    Set up OpenTelemetry with OTLP exporter (gRPC) for Jaeger.
    
    Args:
        service_name: Name of the service for tracing
        jaeger_url: Jaeger collector hostname (defaults to localhost)
        jaeger_port: Jaeger collector port (defaults to 4317 for OTLP gRPC)
        enable_console_export: Whether to also export spans to console for debugging
        
    Returns:
        Configured tracer instance
    """
    global _global_provider
    
    # Get configuration from environment or use defaults
    # OTLP gRPC 默认端口是 4317
    # 优先使用 OTEL 标准环境变量
    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    if not endpoint:
        jaeger_url = jaeger_url or os.getenv("JAEGER_URL", "localhost")
        jaeger_port = jaeger_port or int(os.getenv("OTEL_EXPORTER_OTLP_TRACES_PORT", os.getenv("JAEGER_PORT", "4317")))
        # OTLP gRPC endpoint 格式：http://host:port
        endpoint = f"http://{jaeger_url}:{jaeger_port}"
    else:
        # 如果已经设置了完整的 endpoint，直接使用
        pass
    
    # Create resource with service name
    resource = Resource.create({SERVICE_NAME: service_name})
    
    # Configure tracer provider
    provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(provider)
    _global_provider = provider
    
    # Create OTLP exporter using gRPC protocol
    otlp_exporter = OTLPSpanExporter(
        endpoint=endpoint,
        insecure=True,  # 对于本地开发，使用 insecure 连接
    )
    
    # Add batch span processor for efficient span export
    span_processor = BatchSpanProcessor(otlp_exporter)
    provider.add_span_processor(span_processor)
    
    # Optionally add console exporter for debugging
    if enable_console_export or os.getenv("OTEL_CONSOLE_EXPORT", "false").lower() == "true":
        console_exporter = ConsoleSpanExporter()
        console_processor = BatchSpanProcessor(console_exporter)
        provider.add_span_processor(console_processor)
    
    # Register shutdown handler to flush spans on exit
    atexit.register(shutdown_telemetry)
    
    # Instrument requests library
    RequestsInstrumentor().instrument()
    
    return trace.get_tracer(service_name)


def shutdown_telemetry() -> None:
    """
    Shutdown the tracer provider and flush all pending spans.
    
    This should be called when the application is shutting down
    to ensure all spans are exported to Jaeger.
    """
    global _global_provider
    if _global_provider:
        _global_provider.shutdown()
        _global_provider = None


def get_tracer(name: str) -> trace.Tracer:
    """Get a tracer instance with the given name."""
    return trace.get_tracer(name)
