"""OpenTelemetry instrumentation examples and utilities.

This package provides comprehensive examples of instrumenting various
Python libraries and frameworks with OpenTelemetry.
"""

from .database_instrumentation import DatabaseInstrumentation
from .http_instrumentation import HttpInstrumentation
from .redis_instrumentation import RedisInstrumentation
from .logging_instrumentation import LoggingInstrumentation
from .jaeger_instrumentation import JaegerInstrumentation, create_jaeger_instrumentation

__all__ = [
    "DatabaseInstrumentation",
    "HttpInstrumentation", 
    "RedisInstrumentation",
    "LoggingInstrumentation",
    "JaegerInstrumentation",
    "create_jaeger_instrumentation",
]
