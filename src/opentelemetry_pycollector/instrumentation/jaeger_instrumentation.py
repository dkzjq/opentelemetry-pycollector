"""Jaeger exporter instrumentation examples and utilities.

This module provides comprehensive examples of configuring and using
Jaeger exporter with OpenTelemetry for distributed tracing.
"""

import os
from typing import Optional

from opentelemetry import trace
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter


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

